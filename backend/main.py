# -*- coding: utf-8 -*-
import logging
import time
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import Response, FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
import os
import re
from contextlib import asynccontextmanager

from database import (
    get_db,
    create_tables,
    async_session_maker,
    is_connection_closed_error,
    is_transient_db_error,
    safe_rollback,
)
from models import Manhwa as ManhwaModel, ChapterProgress, ManhwaSaude, ManhwaTraducao
import saude
from traducao import job as traducao_job, pipeline as traducao_pipeline
from error_logger import log_error
from chapter_progress_dedup import remover_duplicatas_progress
from cbz_pages import listar_paginas, dimensoes_paginas
from title_utils import (
    normalize_title, derive_andamento, title_key, link_key, post_id_from_cover, DEFAULT_MIN_MESSAGE_ID,
    load_overrides, title_parts_keys, add_ignore, remove_ignore,
)

logger = logging.getLogger(__name__)

DOWNLOAD_DIR = os.environ.get("DOWNLOAD_DIR", r"D:\Manhwas")


def _env_int(nome: str, padrao: int, minimo: int, maximo: int) -> int:
    """Lê um int do ambiente, com limites — valor inválido cai no padrão."""
    try:
        valor = int(os.environ.get(nome, padrao))
    except (TypeError, ValueError):
        return padrao
    return max(minimo, min(maximo, valor))


# Quantas leituras de tópico do Telegram o /api/manhwas/review-all faz em paralelo.
# Ver AGENT_INSTRUCTIONS.md (Backend) para o critério do limite.
REVIEW_PARALLELISM = _env_int("REVIEW_PARALLELISM", 4, 1, 16)

# Token de acesso. Se vazio (ex.: dev local), a auth fica desligada.
# No VPS, defina API_TOKEN no ambiente para exigir o token em todas as rotas.
API_TOKEN = os.environ.get("API_TOKEN", "").strip()

# Rotas isentas de token. `/api/ping` existe só pra o cliente testar se o
# servidor está alcançável — precisa responder mesmo sem credenciais, senão
# um 401 seria indistinguível de "sem conexão".
PUBLIC_PATHS = {"/api/ping"}


async def verify_token(request: Request):
    """Exige o token quando API_TOKEN está definido.

    Aceita via header `Authorization: Bearer <token>` (usado pelos fetch)
    ou via query `?token=<token>` (usado pelas <img> das páginas, que não
    conseguem enviar headers).
    """
    if request.url.path in PUBLIC_PATHS:
        return
    if not API_TOKEN:
        return
    auth = request.headers.get("Authorization", "")
    token = auth[7:].strip() if auth[:7].lower() == "bearer " else ""
    if not token:
        token = request.query_params.get("token", "")
    if token != API_TOKEN:
        raise HTTPException(status_code=401, detail="Token inválido ou ausente")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação"""
    # Startup: criar tabelas
    await create_tables()
    # Limpa duplicatas antigas de chapter_progress (idempotente). Falha aqui não
    # derruba o servidor: as rotas já toleram duplicata e limpam o par que tocam.
    try:
        async with async_session_maker() as db:
            removidas = await remover_duplicatas_progress(db)
            await db.commit()
        if removidas:
            print(f"[startup] chapter_progress: {removidas} duplicata(s) removida(s)")
    except Exception as exc:
        log_error(exc, context="Limpeza de duplicatas de chapter_progress no startup")
    # Tradução interrompida (reload/PC reiniciado) ou parada no limite do Claude: volta sozinha.
    try:
        try:
            from traducao import retraduzir as _retraduzir
            if _retraduzir.retomar():
                print("🈯 Retradução de tudo retomada de onde parou.")
        except Exception as exc:
            print(f"⚠️ não deu pra retomar a retradução: {exc}")
        if traducao_job.retomar_pendente(async_session_maker, _pasta_para_traducao):
            print("🈯 Tradução pendente: retoma assim que o Claude responder.")
    except Exception as exc:
        log_error(exc, context="Retomar tradução pendente no startup")
    yield
    # Shutdown: limpeza (se necessário)


app = FastAPI(title="Manhwa Tracker API", lifespan=lifespan, dependencies=[Depends(verify_token)])

# Serve cover images from the frontend public folder
# This lets mobile clients load covers via http://<host>:8000/covers/<filename>
_covers_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "covers")
os.makedirs(_covers_dir, exist_ok=True)
app.mount("/covers", StaticFiles(directory=_covers_dir), name="covers")

# Configuração de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Garante corpo JSON consistente para qualquer exceção não tratada.

    Sem isso, uma exceção que escapa do endpoint (ex.: no commit automático do
    get_db() rodando DEPOIS que o endpoint já retornou um dict de sucesso) vira
    o texto puro "Internal Server Error" do Starlette — não é JSON, então
    `response.json()` no frontend quebra e cai no catch genérico ("Erro de
    conexão com o servidor"), mesmo quando os dados já tinham sido salvos
    corretamente no banco. Não intercepta HTTPException (tratada à parte pelo
    FastAPI), só o que sobrar.
    """
    if is_transient_db_error(exc):
        # Banco inacessível (Neon suspenso, rede caiu, conexão derrubada no meio da
        # query): erro externo, não bug do código. A conexão já foi retentada em
        # database.py. Vira aviso + 503 (cliente pode tentar de novo), sem poluir
        # backend/logs com um arquivo por ocorrência.
        logger.warning("Banco indisponível em %s: %s: %s", request.url.path, type(exc).__name__, exc)
        return JSONResponse(
            status_code=503,
            content={
                "success": False,
                "message": "Banco de dados temporariamente indisponível. Tente novamente em instantes.",
            },
        )
    print(f"❌ ERRO NÃO TRATADO em {request.url.path}: {exc}")
    log_error(exc, context=f"ERRO NÃO TRATADO em {request.url.path}")
    return JSONResponse(
        status_code=500,
        content={"success": False, "message": f"Erro interno do servidor: {str(exc)}"},
    )

# Modelos Pydantic
class ManhwaBase(BaseModel):
    title: str
    cover_url: Optional[str] = None
    status: str = "plan_to_read"  # reading, completed, plan_to_read
    andamento: Optional[str] = "andamento"
    current_chapter: Optional[int] = 0
    total_chapters: Optional[int] = None
    rating: Optional[int] = None
    notes: Optional[str] = None
    download: Optional[bool] = False
    medium_reaction: Optional[int] = None

class ManhwaCreate(ManhwaBase):
    pass

class ManhwaUpdate(ManhwaBase):
    pass

class Manhwa(ManhwaBase):
    id: int
    download: bool
    medium_reaction: Optional[int] = None
    created_at: str
    updated_at: str
    # MAX(ChapterProgress.updated_at) do manhwa; só preenchido na listagem
    # (GET /api/manhwas). None = nunca lido. Ver `get_manhwas`.
    last_read_at: Optional[str] = None

class TelegramImportRequest(BaseModel):
    channel_link: str
    auto_status: str = "plan_to_read"
    # Só posts com id maior que este. 0 = o tópico inteiro, desde a 1ª mensagem.
    from_message_id: int = DEFAULT_MIN_MESSAGE_ID
    # true = só simula: não baixa capa, não lê tópico de capítulos, não grava nada.
    dry_run: bool = False


class SyncResponse(BaseModel):
    """Formato de resposta único do /api/manhwas/download-all — sucesso, falha
    parcial (revertida) e falha crítica sempre retornam este mesmo shape, para
    o frontend nunca cair no `{ detail: ... }` padrão do FastAPI."""
    success: bool
    message: str
    results: List[dict] = []
    total_downloaded: int = 0
    total_skipped: int = 0
    total_errors: int = 0
    manhwas_processed: int = 0
    # mudanças reading ↔ completed no fim do sync (ver _reconciliar_status)
    status_alterados: List[dict] = []
    # obras só da Asura que ganharam capítulo novo (ver _novos_caps_asura)
    asura_novos: List[dict] = []


import asyncio

_shared_scraper = None
_scraper_lock = asyncio.Lock()

async def get_telegram_scraper():
    """Retorna uma instância única e conectada do scraper do Telegram para evitar erro de banco travado."""
    global _shared_scraper
    from telegram_scraper import TelegramManhwaScraper
    
    async with _scraper_lock:
        if _shared_scraper is None:
            try:
                _shared_scraper = TelegramManhwaScraper()
            except Exception as e:
                if "database is locked" in str(e).lower():
                    raise ValueError("O banco de dados do Telegram está travado por um processo zumbi. Cancele o backend (Ctrl+C) e inicie novamente.")
                raise e
            
        if not _shared_scraper.client.is_connected():
            try:
                await _shared_scraper.connect()
            except Exception as e:
                if "database is locked" in str(e).lower():
                    raise ValueError("O banco de dados do Telegram está travado por um processo zumbi. Cancele o backend (Ctrl+C) e inicie novamente.")
                raise e
                
        return _shared_scraper

# Rotas da API
@app.get("/")
def root():
    return {"message": "Manhwa Tracker API"}

@app.get("/api/ping")
async def ping():
    """Teste de conectividade: responde na hora, sem banco e sem token.

    Usado pelo mobile (`src/lib/connectivity.ts`) pra decidir se entra em modo
    offline. Mantenha esta rota trivial — qualquer I/O aqui atrasa a decisão.
    """
    return {"status": "ok"}

@app.get("/api/manhwas", response_model=List[Manhwa])
async def get_manhwas(status: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    """Retorna todos os manhwas, opcionalmente filtrados por status.

    Ordem: último lido primeiro (`last_read_at` = MAX(ChapterProgress.updated_at)
    do manhwa, calculado na consulta — sem coluna nova). Quem nunca teve
    progresso vai pro fim; desempate por id decrescente. Usar `Manhwa.updated_at`
    aqui seria errado: ele muda com sync de capítulos/total_chapters, não só
    com leitura. Web e mobile seguem a mesma regra (o mobile ainda sobrepõe a
    leitura local, pra funcionar offline).
    """
    last_read = (
        select(
            ChapterProgress.manhwa_id.label("manhwa_id"),
            func.max(ChapterProgress.updated_at).label("last_read_at"),
        )
        .group_by(ChapterProgress.manhwa_id)
        .subquery()
    )
    query = select(ManhwaModel, last_read.c.last_read_at).outerjoin(
        last_read, last_read.c.manhwa_id == ManhwaModel.id
    )
    if status:
        query = query.where(ManhwaModel.status == status)

    result = await db.execute(query)
    rows = result.all()

    # Ordena em Python (e não com NULLS LAST) pra não depender do dialeto do banco.
    def _ordem(row):
        lido_em = _to_utc(row[1])
        return (lido_em.timestamp() if lido_em else float("-inf"), row[0].id)

    rows.sort(key=_ordem, reverse=True)

    return [
        {**manhwa.to_dict(), "last_read_at": _iso_utc(last_read_at)}
        for manhwa, last_read_at in rows
    ]

@app.get("/api/manhwas/{manhwa_id}", response_model=Manhwa)
async def get_manhwa(manhwa_id: int, db: AsyncSession = Depends(get_db)):
    """Retorna um manhwa específico"""
    result = await db.execute(select(ManhwaModel).where(ManhwaModel.id == manhwa_id))
    manhwa = result.scalar_one_or_none()
    
    if not manhwa:
        raise HTTPException(status_code=404, detail="Manhwa não encontrado")
    
    return manhwa.to_dict()

@app.post("/api/manhwas", response_model=Manhwa, status_code=201)
async def create_manhwa(manhwa: ManhwaCreate, db: AsyncSession = Depends(get_db)):
    """Cria um novo manhwa"""
    new_manhwa = ManhwaModel(**manhwa.model_dump())
    
    db.add(new_manhwa)
    await db.commit()
    await db.refresh(new_manhwa)
    
    return new_manhwa.to_dict()

@app.put("/api/manhwas/{manhwa_id}", response_model=Manhwa)
async def update_manhwa(manhwa_id: int, manhwa: ManhwaUpdate, db: AsyncSession = Depends(get_db)):
    """Atualiza um manhwa existente"""
    result = await db.execute(select(ManhwaModel).where(ManhwaModel.id == manhwa_id))
    db_manhwa = result.scalar_one_or_none()
    
    if not db_manhwa:
        raise HTTPException(status_code=404, detail="Manhwa não encontrado")

    # A pasta dos .cbz sai do título: renomear o manhwa sem renomear a pasta fazia
    # os capítulos "sumirem" e o download-all baixar tudo de novo numa pasta nova.
    manhwa.title = (manhwa.title or "").strip() or db_manhwa.title
    pasta_renomeada = await asyncio.to_thread(
        _renomear_pasta_download, db_manhwa.title, manhwa.title
    )

    # Fonte trocada: a saúde da fonte antiga (morto, parado, veredito da IA) não vale
    # mais — some, e a próxima verificação checa o link novo.
    if link_key(manhwa.notes) != link_key(db_manhwa.notes):
        saude_antiga = await db.get(ManhwaSaude, manhwa_id)
        if saude_antiga is not None:
            await db.delete(saude_antiga)

    # Atualizar campos
    for key, value in manhwa.model_dump().items():
        # `total_chapters` é a contagem de .cbz do acervo (sync/review/files), não
        # algo que o usuário edita: um PUT sem ele (ou com 0) não apaga o valor
        # que já existe. Um total novo e positivo continua sendo aceito.
        if key == "total_chapters" and not value and db_manhwa.total_chapters:
            continue
        setattr(db_manhwa, key, value)

    try:
        await db.commit()
    except Exception:
        if pasta_renomeada:  # banco não mudou → pasta volta pro nome antigo
            await asyncio.to_thread(os.rename, pasta_renomeada[1], pasta_renomeada[0])
        raise
    await db.refresh(db_manhwa)

    return db_manhwa.to_dict()

@app.delete("/api/manhwas/{manhwa_id}", status_code=204)
async def delete_manhwa(manhwa_id: int, ignorar_no_import: bool = True, db: AsyncSession = Depends(get_db)):
    """Deleta um manhwa.

    Se ele veio do índice do Telegram (id do post no nome da capa), o post vai
    pro "ignore" do telegram_overrides.json — senão o próximo import traria o
    manhwa de volta. `?ignorar_no_import=false` apaga e deixa reimportar."""
    result = await db.execute(select(ManhwaModel).where(ManhwaModel.id == manhwa_id))
    manhwa = result.scalar_one_or_none()

    if not manhwa:
        raise HTTPException(status_code=404, detail="Manhwa não encontrado")

    post_id = post_id_from_cover(manhwa.cover_url) if ignorar_no_import else None
    ignorado_agora = False
    if post_id is not None:
        motivo = f"apagado: {manhwa.title} (banco {manhwa.id}, {datetime.now().strftime('%Y-%m-%d')})"
        ignorado_agora = await asyncio.to_thread(add_ignore, post_id, motivo)

    try:
        saude_row = await db.get(ManhwaSaude, manhwa_id)
        if saude_row is not None:
            await db.delete(saude_row)
        await db.delete(manhwa)
        await db.commit()
    except Exception:
        if ignorado_agora:  # banco não mudou → o post volta a ser importável
            await asyncio.to_thread(remove_ignore, post_id)
        raise

    return None

def _manhwa_download_dir(title: str) -> str:
    """Diretório dos .cbz de um manhwa — mesmo saneamento de nome usado pelo scraper."""
    safe_name = "".join(c for c in title if c.isalnum() or c in " _-().").strip()
    return os.path.join(DOWNLOAD_DIR, safe_name or "Manhwa_Desconhecido")


def _pasta_existente(title: str) -> Optional[str]:
    """Pasta que JÁ existe em disco pros .cbz desse título, ou None.

    Primeiro a pasta exata. Se ela não existe, procura uma cujo nome normalizado
    (`title_key`) seja o mesmo: o título pode ter sido limpo/renomeado no banco
    ("Beginning After The End (em" → "Beginning After The End") sem a pasta ter
    acompanhado. Só aceita se houver UMA candidata — nunca chuta.
    """
    exata = _manhwa_download_dir(title)
    if os.path.isdir(exata):
        return exata
    chave = title_key(os.path.basename(exata))
    try:
        nomes = os.listdir(DOWNLOAD_DIR)
    except OSError:
        return None
    candidatas = [
        os.path.join(DOWNLOAD_DIR, n) for n in nomes
        if title_key(n) == chave and os.path.isdir(os.path.join(DOWNLOAD_DIR, n))
    ]
    return candidatas[0] if len(candidatas) == 1 else None


def _pasta_do_manhwa(title: str) -> str:
    """Pasta pra LER os .cbz (a existente, se houver; senão a canônica)."""
    return _pasta_existente(title) or _manhwa_download_dir(title)


def _curar_pasta_download(title: str) -> None:
    """Antes do download-all: se a pasta existente tem outro nome (título mudou
    direto no banco), renomeia pra canônica. Senão o scraper baixaria tudo de novo
    numa pasta nova vazia. Falha de SO só loga — o download segue na canônica."""
    canonica = _manhwa_download_dir(title)
    existente = _pasta_existente(title)
    if not existente or existente == canonica:
        return
    try:
        os.rename(existente, canonica)
        print(f"   📁 Pasta acompanhou o título: {os.path.basename(existente)} -> {os.path.basename(canonica)}")
    except OSError as exc:
        print(f"   ⚠️  Não deu pra renomear {existente} -> {canonica}: {exc}")


def _renomear_pasta_download(titulo_antigo: str, titulo_novo: str):
    """Renomeia a pasta dos .cbz quando o título muda. Retorna `(antiga, nova)` se
    renomeou, `None` se não havia o que fazer (sem pasta, ou mesmo nome de pasta).

    Pasta destino já existente ou falha do SO (arquivo aberto) → HTTP 409, e o
    título não muda: melhor recusar do que separar o manhwa dos capítulos.
    """
    antiga = _pasta_existente(titulo_antigo)
    nova = _manhwa_download_dir(titulo_novo)
    if not antiga or antiga == nova:
        return None
    # No Windows "Eleceed" e "eleceed" são a MESMA pasta: aí é só trocar a caixa.
    mesma_pasta = os.path.normcase(antiga) == os.path.normcase(nova)
    if not mesma_pasta and os.path.exists(nova):
        raise HTTPException(
            status_code=409,
            detail=f"Já existe a pasta '{os.path.basename(nova)}' em {DOWNLOAD_DIR}. "
                   f"Junte/apague uma das pastas antes de renomear.",
        )
    try:
        os.rename(antiga, nova)
    except OSError as exc:
        raise HTTPException(
            status_code=409,
            detail=f"Não deu pra renomear a pasta dos capítulos ({exc}). "
                   f"Tem algum capítulo aberto/baixando? Tente de novo depois.",
        )
    print(f"📁 Pasta renomeada: {antiga} -> {nova}")
    return antiga, nova


def _cbz_path(title: str, filename: str) -> str:
    """Caminho de um `.cbz` DENTRO da pasta do manhwa. 404 pra qualquer outro nome.

    `filename` vem da URL. O conversor de rota do Starlette (`[^/]+`) só barra a
    barra normal: `..\\..\\algo` e `C:\\Windows\\win.ini` passam como UM segmento, e
    no Windows o `os.path.join` trata `\\` como separador e deixa um caminho
    absoluto substituir a base. Sem esta checagem, as rotas `/read/...` (em
    especial a `/download`, que devolve o arquivo cru) liam qualquer arquivo do
    PC. Só aceita um nome simples, terminado em `.cbz`, que resolva pra dentro da
    pasta do manhwa (o `realpath` também cobre link simbólico apontando pra fora).
    """
    nao_encontrado = HTTPException(status_code=404, detail="Arquivo não encontrado")
    if (
        not filename
        or "\x00" in filename
        or "/" in filename
        or "\\" in filename
        or os.path.basename(filename) != filename
        or not filename.lower().endswith(".cbz")
    ):
        raise nao_encontrado
    base = os.path.realpath(_pasta_do_manhwa(title))
    caminho = os.path.realpath(os.path.join(base, filename))
    if os.path.dirname(caminho) != base:
        raise nao_encontrado
    return caminho


def _extract_chapter_number(filename: str) -> float:
    """Extrai o número do capítulo do nome do arquivo para ordenação."""
    # Tenta padrões como "Cap 01", "Chapter 123", "Cap. 05", "- 10 -", etc.
    m = re.search(r'(?:cap(?:[ií]tulo)?\.?\s*|chapter\s*|ch\.?\s*|ep\.?\s*|#)(\d+(?:\.\d+)?)', filename, re.IGNORECASE)
    if m:
        return float(m.group(1))
    # Fallback: pega qualquer número no nome
    nums = re.findall(r'(\d+(?:\.\d+)?)', filename)
    if nums:
        return float(nums[-1])
    return 0


# Abaixo disso um .cbz é considerado quebrado/incompleto (download interrompido
# no meio, disco cheio etc.) — capítulo real com páginas de manhwa nunca fica
# tão pequeno. Excluído da listagem em vez de marcado, pra manter o contrato
# da resposta simples (sem campo `broken` pro mobile ter que filtrar).
MIN_CBZ_SIZE_BYTES = 100 * 1024


def _scan_cbz_files(download_dir: str) -> List[dict]:
    """Lista os .cbz de um diretório já ordenados pelo número do capítulo.

    Bloqueante por natureza (syscalls de disco): não chame direto de uma rota
    async — use `_list_cbz_files_async`, que joga isso numa thread.

    Usa `os.scandir` em vez de `listdir` + `getsize` por arquivo: o DirEntry já
    vem com os metadados da própria listagem (no Windows, sempre; no Linux, o
    stat é feito uma vez só), então some um syscall por arquivo.
    """
    raw_files = []
    try:
        with os.scandir(download_dir) as entradas:
            for entrada in entradas:
                if not entrada.name.lower().endswith('.cbz'):
                    continue
                try:
                    tamanho = entrada.stat().st_size
                except OSError:
                    # Arquivo sumiu no meio da varredura (download em andamento,
                    # por exemplo). Ignorar é melhor que derrubar a listagem toda.
                    continue
                if tamanho < MIN_CBZ_SIZE_BYTES:
                    # Quebrado/incompleto — não entra na listagem.
                    continue
                raw_files.append({
                    "name": entrada.name,
                    "size_mb": round(tamanho / (1024 * 1024), 1),
                    "chapter_number": _extract_chapter_number(entrada.name),
                })
    except (FileNotFoundError, NotADirectoryError, PermissionError):
        # Diretório inexistente (manhwa sem nada baixado ainda) ou inacessível.
        return []

    raw_files.sort(key=lambda x: x["chapter_number"])
    return raw_files


async def _list_cbz_files_async(download_dir: str) -> List[dict]:
    """Versão não-bloqueante de `_scan_cbz_files`.

    O ganho aqui não é paralelizar `getsize` arquivo a arquivo — despachar uma
    thread por arquivo custa mais que o syscall que ela faria. É tirar a
    varredura inteira do event loop: assim as chamadas simultâneas de
    `/files` (o mobile pede 4 manhwas em paralelo) de fato se sobrepõem em vez
    de enfileirar atrás de uma listagem síncrona.
    """
    return await asyncio.to_thread(_scan_cbz_files, download_dir)


def _preencher_lidos(files: List[dict], com_progresso: set, current_chapter: int) -> None:
    """Grava `read` (bool) em cada arquivo da listagem — a regra de "lido" dos clients.

    Lido = posição (1-based, na ordem da listagem) <= `current_chapter`, que é a
    convenção que web e mobile usam ao mandar o PATCH, OU existir ChapterProgress
    pro arquivo — é assim que os capítulos marcados por
    `_mark_previous_chapters_read` continuam lidos depois de uma regressão.

    Exceção: o ChapterProgress mais adiantado ACIMA do `current_chapter` é o
    capítulo em andamento. A linha nasce no primeiro PUT de scroll, bem antes de
    o usuário terminar; sem essa exceção, abrir o próximo capítulo e ler metade
    já o mostraria como lido (e o mobile deixaria de baixá-lo).
    """
    acima = [
        pos for pos, f in enumerate(files, start=1)
        if pos > current_chapter and f["name"] in com_progresso
    ]
    em_andamento = max(acima, default=None)
    for pos, f in enumerate(files, start=1):
        f["read"] = pos <= current_chapter or (f["name"] in com_progresso and pos != em_andamento)


@app.get("/api/manhwas/{manhwa_id}/files")
async def list_manhwa_files(manhwa_id: int, db: AsyncSession = Depends(get_db)):
    """Lista os arquivos .cbz baixados de um manhwa em D:\\Manhwas\\{titulo}\\"""
    result = await db.execute(select(ManhwaModel).where(ManhwaModel.id == manhwa_id))
    manhwa = result.scalar_one_or_none()

    if not manhwa:
        raise HTTPException(status_code=404, detail="Manhwa não encontrado")

    download_dir = await asyncio.to_thread(_pasta_do_manhwa, manhwa.title)

    # Diretório inexistente já cai em [] dentro do scan — sem checagem extra
    # aqui, a resposta tem sempre o mesmo formato (inclusive `current_chapter`).
    files = await _list_cbz_files_async(download_dir)
    current_chapter = manhwa.current_chapter or 0

    # Campo aditivo `read` em cada arquivo: o servidor decide o que está lido
    # (ver _preencher_lidos) e os clients só refletem.
    if files:
        result = await db.execute(
            select(ChapterProgress.filename).where(ChapterProgress.manhwa_id == manhwa.id)
        )
        _preencher_lidos(files, set(result.scalars().all()), current_chapter)

    # `total_chapters` = quantos .cbz válidos existem em disco AGORA (mesma
    # semântica do campo no banco, que o review-all recalcula). Vai na resposta
    # pra o cliente poder ressincronizar o valor do banco quando ele estiver
    # `null` — ver mobile/src/components/ManhwaCard.tsx.
    # Autocorreção: banco sem total (null/0) mas com capítulos em disco → grava a
    # contagem real aqui mesmo (o `get_db()` commita), sem depender do PUT do app.
    if files and not manhwa.total_chapters:
        print(f"🩹 total_chapters de #{manhwa.id} estava {manhwa.total_chapters!r} → {len(files)}")
        manhwa.total_chapters = len(files)

    return {
        "files": files,
        "path": download_dir,
        "current_chapter": current_chapter,
        "total_chapters": len(files),
    }

# ============================================================
# Comparação de timestamps (sincronização app offline ↔ banco)
# ============================================================
# O app mobile enfileira escritas feitas offline (ver mobile/src/lib/sync-queue.ts)
# e as drena quando volta a ter rede. Nesse meio-tempo o banco pode ter sido
# alterado por outro cliente (a web), então uma escrita da fila pode chegar já
# velha. A regra é last-write-wins pelo `updated_at`: quem gerou o dado por
# último ganha. O `updated_at` do banco é a fonte de verdade.
#
# `updated_at` é OPCIONAL no corpo: sem ele (a web, builds antigas do app) a
# escrita é aplicada direto, exatamente como antes — a mudança é retrocompatível.


def _parse_client_ts(valor: Optional[str]) -> Optional[datetime]:
    """Converte o `updated_at` mandado pelo cliente (ISO-8601) em datetime aware.

    Devolve None quando vem vazio ou malformado; nesse caso o chamador cai no
    comportamento antigo (aplica sem comparar), em vez de rejeitar a escrita —
    um timestamp que não dá pra interpretar não pode custar o dado do usuário.
    """
    if not valor:
        return None
    texto = valor.strip()
    # `new Date().toISOString()` do JS termina em "Z", que o fromisoformat só
    # aceita a partir do Python 3.11.
    if texto.endswith(("Z", "z")):
        texto = texto[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(texto)
    except ValueError:
        return None
    return _to_utc(dt)


def _to_utc(dt: Optional[datetime]) -> Optional[datetime]:
    """Normaliza pra UTC aware. Datetime naive é assumido como UTC."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _iso_utc(dt: Optional[datetime]) -> Optional[str]:
    """Serializa um datetime do banco como ISO-8601 com timezone (UTC)."""
    normalizado = _to_utc(dt)
    return normalizado.isoformat() if normalizado else None


def _cliente_esta_velho(server_dt: Optional[datetime], client_ts: Optional[datetime]) -> bool:
    """True quando o banco foi tocado DEPOIS do dado que o cliente está mandando.

    Empate conta como banco mais recente (o dado do cliente não acrescenta nada).
    Sem timestamp de um dos lados não há comparação possível → False (aplica).
    """
    server_ts = _to_utc(server_dt)
    if client_ts is None or server_ts is None:
        return False
    return server_ts >= client_ts


class UpdateCurrentChapter(BaseModel):
    current_chapter: int
    # ISO-8601 de quando o CLIENTE gerou esse dado (ex.: a leitura offline).
    # Opcional: ver bloco acima.
    updated_at: Optional[str] = None


async def _remover_duplicatas_progress(db: AsyncSession, manhwa_id: int, filename: str | List[str]) -> int:
    """Garante no máximo um ChapterProgress por (manhwa_id, filename).

    Chamado depois de inserir: se já havia linha pro mesmo capítulo (corrida
    entre requisições ou dado antigo), fica só a mais recente — maior
    `updated_at`, desempate por `id` — e as outras são apagadas. Só toca os
    arquivos informados; o resto do histórico do manhwa fica intacto. Não faz
    commit. Devolve quantas linhas apagou.
    """
    filenames = [filename] if isinstance(filename, str) else filename
    return await remover_duplicatas_progress(db, manhwa_id=manhwa_id, filenames=filenames)


async def _buscar_progress(db: AsyncSession, manhwa_id: int, filename: str) -> List[ChapterProgress]:
    """Linhas de ChapterProgress do capítulo, a mais recente primeiro.

    Normalmente vem 0 ou 1; mais que isso é duplicata, e a primeira é a mesma
    que _remover_duplicatas_progress manteria.
    """
    result = await db.execute(
        select(ChapterProgress)
        .where((ChapterProgress.manhwa_id == manhwa_id) & (ChapterProgress.filename == filename))
        .order_by(ChapterProgress.updated_at.desc(), ChapterProgress.id.desc())
    )
    return list(result.scalars().all())


async def _mark_previous_chapters_read(db: AsyncSession, manhwa: ManhwaModel, current_chapter: int) -> int:
    """Registra como lidos todos os capítulos anteriores ao capítulo atual.

    Um capítulo conta como lido quando existe um ChapterProgress pro arquivo
    dele. Aqui só criamos os que faltam, com scroll_position=0 — registros
    existentes não são tocados, pra não apagar posição de scroll real. Nada é
    deletado: regredir o current_chapter mantém o histórico de leitura.

    Devolve quantos registros novos foram adicionados à sessão (o commit fica
    a cargo de quem chamou).
    """
    if current_chapter <= 1:
        return 0

    arquivos = await _list_cbz_files_async(await asyncio.to_thread(_pasta_do_manhwa, manhwa.title))
    if not arquivos:
        return 0

    # chapter_number == 0 é o fallback de "não achei número no nome do arquivo";
    # marcar esses como lidos seria chute, então ficam de fora.
    anteriores = [f["name"] for f in arquivos if 0 < f["chapter_number"] < current_chapter]
    if not anteriores:
        return 0

    result = await db.execute(
        select(ChapterProgress.filename).where(ChapterProgress.manhwa_id == manhwa.id)
    )
    ja_registrados = set(result.scalars().all())

    novos = []
    for filename in anteriores:
        if filename in ja_registrados:
            continue
        db.add(ChapterProgress(manhwa_id=manhwa.id, filename=filename, scroll_position=0))
        novos.append(filename)

    # Outra requisição pode ter criado algum desses entre o select e aqui.
    await _remover_duplicatas_progress(db, manhwa.id, novos)

    return len(novos)


@app.patch("/api/manhwas/{manhwa_id}/current-chapter")
async def update_current_chapter(manhwa_id: int, body: UpdateCurrentChapter, db: AsyncSession = Depends(get_db)):
    """Atualiza o current_chapter de um manhwa (chamado ao terminar de ler um capítulo).

    Também marca automaticamente como lidos todos os capítulos anteriores ao
    informado — quem pula direto pro 50 não fica com 1..49 aparecendo como não lidos.

    Se o corpo trouxer `updated_at`, ele é comparado com o `updated_at` da linha
    no banco: o dado só entra se for mais novo que o que já está lá. Ver o bloco
    "Comparação de timestamps" acima.
    """
    result = await db.execute(select(ManhwaModel).where(ManhwaModel.id == manhwa_id))
    manhwa = result.scalar_one_or_none()
    if not manhwa:
        raise HTTPException(status_code=404, detail="Manhwa não encontrado")

    # Rejeita dado velho — mas só quando ele de fato mudaria algo; se o capítulo
    # já é o mesmo, não há disputa e seguimos o fluxo normal (que ainda pode
    # marcar anteriores como lidos).
    if (
        _cliente_esta_velho(manhwa.updated_at, _parse_client_ts(body.updated_at))
        and manhwa.current_chapter != body.current_chapter
    ):
        # 200 (e não 409) de propósito: clientes antigos olham só o `res.ok` e
        # um erro HTTP faria a operação voltar pra fila offline pra sempre.
        return {
            "success": False,
            "reason": "stale",
            "current_chapter": manhwa.current_chapter or 0,
            "status": manhwa.status,
            "chapters_marked_read": 0,
            "updated_at": _iso_utc(manhwa.updated_at),
        }

    updated = False
    # Atualiza o capítulo atual para o capítulo que acabou de ser lido (permite regressão)
    if manhwa.current_chapter != body.current_chapter:
        manhwa.current_chapter = body.current_chapter
        updated = True

    # Muda automaticamente para "reading" se não estiver lendo ou completo
    if manhwa.status not in ("reading", "completed"):
        manhwa.status = "reading"
        updated = True

    marcados = await _mark_previous_chapters_read(db, manhwa, body.current_chapter)

    if updated or marcados:
        await db.commit()
        await db.refresh(manhwa)

    return {
        "success": True,
        "current_chapter": manhwa.current_chapter,
        "status": manhwa.status,
        "chapters_marked_read": marcados,
        "updated_at": _iso_utc(manhwa.updated_at),
    }

class ScrollUpdate(BaseModel):
    scroll_position: int
    # ISO-8601 de quando o cliente gerou a posição. Opcional — ver o bloco
    # "Comparação de timestamps".
    updated_at: Optional[str] = None

@app.put("/api/manhwas/{manhwa_id}/read/{filename}/scroll")
async def update_scroll(manhwa_id: int, filename: str, body: ScrollUpdate, db: AsyncSession = Depends(get_db)):
    """Salva a posição de rolagem de um capítulo específico.

    Com `updated_at` no corpo, compara com o `updated_at` da linha e só grava se
    o cliente for mais recente; senão devolve `success: false` + a posição que
    está no banco, pra o cliente adotar ela.
    """
    linhas = await _buscar_progress(db, manhwa_id, filename)
    progress = linhas[0] if linhas else None
    if len(linhas) > 1:
        # Duplicata que escapou de uma corrida: fica só a mais recente (`progress`).
        await _remover_duplicatas_progress(db, manhwa_id, filename)

    if progress:
        # `scroll_position == 0` é indistinguível de "sem progresso nenhum" — o
        # GET devolve 0 nos dois casos, e na prática essas linhas nascem do
        # _mark_previous_chapters_read (que grava 0 com data de agora), não de
        # leitura real. Deixar uma linha dessas vencer por timestamp descartaria
        # a posição real que o usuário leu offline em troca de nada.
        if (
            progress.scroll_position != 0
            and _cliente_esta_velho(progress.updated_at, _parse_client_ts(body.updated_at))
            and progress.scroll_position != body.scroll_position
        ):
            return {
                "success": False,
                "reason": "stale",
                "scroll_position": progress.scroll_position,
                "updated_at": _iso_utc(progress.updated_at),
            }
        progress.scroll_position = body.scroll_position
    else:
        # Linha nova: não há o que comparar, o dado do cliente é o único que existe.
        progress = ChapterProgress(manhwa_id=manhwa_id, filename=filename, scroll_position=body.scroll_position)
        db.add(progress)
        # Outra requisição pode ter criado o mesmo capítulo entre o select e
        # aqui; se a nossa linha não for a que sobrou, devolve a que sobrou.
        if await _remover_duplicatas_progress(db, manhwa_id, filename):
            progress = (await _buscar_progress(db, manhwa_id, filename))[0]

    await db.commit()
    # `updated_at` vem de server_default/onupdate — só existe no objeto depois
    # de reler do banco.
    await db.refresh(progress)
    return {
        "success": True,
        "scroll_position": progress.scroll_position,
        "updated_at": _iso_utc(progress.updated_at),
    }

@app.get("/api/manhwas/{manhwa_id}/read/{filename}/scroll")
async def get_scroll(manhwa_id: int, filename: str, db: AsyncSession = Depends(get_db)):
    """Retorna a posição de rolagem salva de um capítulo específico.

    Devolve junto o `updated_at` da linha (None se nunca houve progresso), pra o
    cliente saber quando o banco recebeu esse valor.
    """
    linhas = await _buscar_progress(db, manhwa_id, filename)
    progress = linhas[0] if linhas else None

    return {
        "scroll_position": progress.scroll_position if progress else 0,
        "updated_at": _iso_utc(progress.updated_at) if progress else None,
    }

@app.get("/api/manhwas/{manhwa_id}/read/{filename}")
async def get_cbz_info(manhwa_id: int, filename: str, db: AsyncSession = Depends(get_db)):
    """Informações do CBZ: número de páginas e as dimensões de cada uma.

    `page_sizes[i]` é `[largura, altura]` da página `i` (mesma ordem da rota
    `/page/{i}`), ou `null` se não deu pra medir. O app usa pra montar o leitor já
    com a altura de todas as páginas (ver `cbz_pages.py`).
    """
    result = await db.execute(select(ManhwaModel).where(ManhwaModel.id == manhwa_id))
    manhwa = result.scalar_one_or_none()
    if not manhwa:
        raise HTTPException(status_code=404, detail="Manhwa não encontrado")

    cbz_path = _cbz_path(manhwa.title, filename)

    if not os.path.exists(cbz_path):
        raise HTTPException(status_code=404, detail="Arquivo não encontrado")

    # Lê o cabeçalho de cada página: I/O de disco, fora do event loop.
    sizes = await asyncio.to_thread(dimensoes_paginas, cbz_path)

    return {
        "filename": filename,
        "total_pages": len(sizes),
        "pages": list(range(len(sizes))),
        "page_sizes": [list(s) if s else None for s in sizes],
    }

@app.get("/api/manhwas/{manhwa_id}/read/{filename}/download")
async def download_cbz_file(manhwa_id: int, filename: str, db: AsyncSession = Depends(get_db)):
    """Serve o .cbz inteiro pra download (usado pelo cache local do mobile)."""
    result = await db.execute(select(ManhwaModel).where(ManhwaModel.id == manhwa_id))
    manhwa = result.scalar_one_or_none()
    if not manhwa:
        print(f"📵 [APP-DOWNLOAD] 404 — manhwa_id={manhwa_id} não existe")
        raise HTTPException(status_code=404, detail="Manhwa não encontrado")

    cbz_path = _cbz_path(manhwa.title, filename)

    if not os.path.exists(cbz_path):
        print(f"📵 [APP-DOWNLOAD] 404 — {manhwa.title} / {filename} (não está em disco)")
        raise HTTPException(status_code=404, detail="Arquivo não encontrado")

    size_mb = os.path.getsize(cbz_path) / (1024 * 1024)
    print(f"📤 [APP-DOWNLOAD] {manhwa.title} / {filename} → enviando {size_mb:.1f}MB pro celular")

    return FileResponse(
        cbz_path,
        media_type="application/zip",
        filename=filename,
        headers={"Cache-Control": "public, max-age=86400"},
    )

@app.get("/api/manhwas/{manhwa_id}/read/{filename}/page/{page_num}")
async def get_cbz_page(manhwa_id: int, filename: str, page_num: int, db: AsyncSession = Depends(get_db)):
    """Serve uma página individual do CBZ como imagem"""
    import zipfile

    result = await db.execute(select(ManhwaModel).where(ManhwaModel.id == manhwa_id))
    manhwa = result.scalar_one_or_none()
    if not manhwa:
        raise HTTPException(status_code=404, detail="Manhwa não encontrado")

    cbz_path = _cbz_path(manhwa.title, filename)

    if not os.path.exists(cbz_path):
        raise HTTPException(status_code=404, detail="Arquivo não encontrado")

    with zipfile.ZipFile(cbz_path, 'r') as zf:
        # Mesma ordem do `page_sizes` da rota de info (o app mede e baixa por índice).
        pages = listar_paginas(zf)

        if page_num < 0 or page_num >= len(pages):
            raise HTTPException(status_code=404, detail="Página não encontrada")

        page_name = pages[page_num]
        ext = os.path.splitext(page_name.lower())[1]
        content_types = {
            '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
            '.png': 'image/png', '.webp': 'image/webp',
            '.gif': 'image/gif', '.bmp': 'image/bmp',
        }

        image_data = zf.read(page_name)
        return Response(
            content=image_data,
            media_type=content_types.get(ext, 'image/jpeg'),
            headers={"Cache-Control": "public, max-age=86400"}
        )

async def _persist_sync_updates(pending_updates: dict) -> int:
    """Persiste as alterações da sincronização numa sessão/conexão NOVA.

    Motivo: a sessão do request (`db`) fica ociosa durante todo o download do
    Telegram, que pode levar vários minutos. Nesse meio tempo o Postgres/rede
    derruba a conexão, e qualquer escrita nela falha com
    `InterfaceError: connection is closed` — mesmo que a escrita seja feita
    imediatamente após o `asyncio.gather()`, porque a conexão já está morta há
    minutos. Por isso as alterações são acumuladas como dados simples durante os
    downloads e só aqui, no fim, aplicadas numa conexão nova e saudável.

    Tudo vai numa única transação: ou todas as alterações entram, ou nenhuma.
    Retorna a quantidade de manhwas atualizados.
    """
    if not pending_updates:
        print("💾 Nenhuma alteração para persistir (nada mudou nesta sincronização).")
        return 0

    print(f"\n💾 Commitando alterações no banco... ({len(pending_updates)} manhwa(s) com mudanças)")

    # Uma tentativa extra cobre o caso raro da conexão nova nascer inutilizável.
    ultima_excecao = None
    for tentativa in (1, 2):
        async with async_session_maker() as write_session:
            try:
                for manhwa_id, changes in pending_updates.items():
                    await write_session.execute(
                        update(ManhwaModel)
                        .where(ManhwaModel.id == manhwa_id)
                        .values(**changes)
                    )
                await write_session.commit()
                print(f"   ✅ Alterações commitadas com sucesso ({len(pending_updates)} manhwa(s)).")
                return len(pending_updates)
            except Exception as exc:
                ultima_excecao = exc
                try:
                    await write_session.rollback()
                except Exception:
                    pass
                if tentativa == 1 and is_connection_closed_error(exc):
                    print(f"   ⚠️  Conexão morta na tentativa 1 ({exc}). Repetindo numa conexão nova...")
                    continue
                print(f"   ❌ Falha ao commitar alterações: {exc}")
                raise

    raise ultima_excecao


# Rótulos de `andamento` em que a obra pode ficar como "completed": não sai
# capítulo novo tão cedo. Em "andamento" (ou vazio) o manhwa ainda vai receber
# capítulo, então não faz sentido estar na aba Completos.
ANDAMENTOS_COMPLETAVEIS = ("finalizado", "cancelado", "hiato")


async def _capitulos_nao_lidos(session: AsyncSession, manhwa: ManhwaModel) -> Optional[int]:
    """Quantos .cbz em disco ainda não foram lidos (regra de `read` da GET /files).
    None quando não há nenhum .cbz em disco (nada a concluir)."""
    download_dir = await asyncio.to_thread(_pasta_do_manhwa, manhwa.title)
    files = await _list_cbz_files_async(download_dir)
    if not files:
        return None
    r = await session.execute(
        select(ChapterProgress.filename).where(ChapterProgress.manhwa_id == manhwa.id)
    )
    _preencher_lidos(files, set(r.scalars().all()), manhwa.current_chapter or 0)
    return sum(1 for f in files if not f["read"])


async def _reconciliar_status(session: AsyncSession) -> List[dict]:
    """Ajusta reading ↔ completed no fim do Sincronizar (disco já atualizado).

    - "completed" → "reading" quando o `andamento` não é finalizado/cancelado/
      hiato (obra ainda em curso) ou sobrou capítulo em disco sem ler.
    - "reading" → "completed" quando o `andamento` é "finalizado" e todos os
      capítulos em disco foram lidos.
    "plan_to_read" não é tocado. Só altera, não commita; devolve
    [{id, title, de, para, motivo}].
    """
    result = await session.execute(
        select(ManhwaModel).where(ManhwaModel.status.in_(("completed", "reading")))
    )
    mudancas = []
    for manhwa in result.scalars().all():
        andamento = manhwa.andamento or "andamento"
        novo, motivo = None, None
        if manhwa.status == "completed":
            if andamento not in ANDAMENTOS_COMPLETAVEIS:
                novo, motivo = "reading", f"andamento '{andamento}'"
            else:
                nao_lidos = await _capitulos_nao_lidos(session, manhwa)
                if nao_lidos:
                    novo, motivo = "reading", f"{nao_lidos} capítulo(s) não lido(s)"
        elif andamento == "finalizado":
            if await _capitulos_nao_lidos(session, manhwa) == 0:
                novo, motivo = "completed", "finalizado e todos os capítulos lidos"
        if novo:
            print(f"   📖 {manhwa.title}: {manhwa.status} → {novo} ({motivo})")
            mudancas.append({"id": manhwa.id, "title": manhwa.title,
                             "de": manhwa.status, "para": novo, "motivo": motivo})
            manhwa.status = novo
    return mudancas


async def _reconciliar_status_pos_sync() -> List[dict]:
    """`_reconciliar_status` numa sessão nova (a do request está ociosa/morta
    depois dos downloads — ver `_persist_sync_updates`). Falha aqui não derruba
    a sincronização: só loga."""
    try:
        async with async_session_maker() as s:
            mudancas = await _reconciliar_status(s)
            if mudancas:
                await s.commit()
            print(f"📖 Status: {len(mudancas)} manhwa(s) mudaram entre Lendo e Completos.")
            return mudancas
    except Exception as exc:
        print(f"⚠️  Falha ao reconciliar status: {exc}")
        return []


def _resumo_status(mudancas: List[dict]) -> str:
    """Trecho da mensagem do sync: ' 2 voltaram pra Lendo, 1 foi pra Completos.'"""
    lendo = sum(1 for m in mudancas if m["para"] == "reading")
    completos = sum(1 for m in mudancas if m["para"] == "completed")
    partes = []
    if lendo:
        partes.append(f"{lendo} voltaram pra Lendo")
    if completos:
        partes.append(f"{completos} foram pra Completos")
    return f" {', '.join(partes)}." if partes else ""


@app.post("/api/manhwas/download-all", response_model=SyncResponse, status_code=200)
async def download_all_manhwas(db: AsyncSession = Depends(get_db)):
    """
    Sincroniza todos os manhwas em paralelo: baixa os .cbz de todos que possuem link do Telegram
    para D:\\Manhwas\\{titulo}\\ usando uma única conexão com downloads concorrentes.
    """
    import asyncio

    sync_start = time.time()
    print("\n" + "=" * 60)
    print("📥 SINCRONIZAÇÃO DE DOWNLOADS INICIADA")
    print(f"⏰ Horário: {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 60)

    # Buscar todos os manhwas com link do Telegram
    print("\n🔍 Buscando manhwas no banco de dados...")
    result = await db.execute(select(ManhwaModel))
    all_manhwas = result.scalars().all()
    print(f"   Total de manhwas no banco: {len(all_manhwas)}")

    forcados = set((await db.execute(
        select(ManhwaTraducao.manhwa_id).where(ManhwaTraducao.forcar_asura == True)  # noqa: E712
    )).scalars().all())
    manhwas_to_download = [
        m for m in all_manhwas
        if m.notes and 't.me' in m.notes and m.download and m.id not in forcados
    ]
    if forcados:
        print(f"   Só tradução da Asura (fora do Telegram): {len(forcados)}")

    print(f"   Com link Telegram + download ativo: {len(manhwas_to_download)}")
    
    if not manhwas_to_download:
        print("⚠️  Nenhum manhwa elegível para sincronização.")
        print("=" * 60 + "\n")
        await safe_rollback(db)
        mudancas_status = await _reconciliar_status_pos_sync()
        asura_novos = await _novos_caps_asura()
        resposta = {
            "success": True,
            "status_alterados": mudancas_status,
            "asura_novos": asura_novos,
            "message": "Nenhum manhwa com link do Telegram encontrado."
                       + _resumo_status(mudancas_status) + _resumo_asura(asura_novos),
            "results": [],
            "total_downloaded": 0,
            "total_skipped": 0,
            "total_errors": 0,
            "manhwas_processed": 0,
        }
        print(f"✅ Retornando resposta de sucesso ao frontend: {resposta['message']}")
        _iniciar_traducao_pos_sync()
        resposta["traducao_iniciada"] = traducao_job.rodando()
        return resposta

    # Listar os manhwas que serão processados
    print("\n📋 Fila de sincronização:")
    for i, m in enumerate(manhwas_to_download, 1):
        print(f"   {i}. {m.title}")

    try:
        print("\n🔌 Conectando ao Telegram...")
        scraper = await get_telegram_scraper()
        print("   ✅ Conexão com Telegram estabelecida.")
        results_list = []

        # Semáforo para limitar manhwas simultâneos (1 por vez para evitar Flood 429 do Telegram)
        manhwa_sem = asyncio.Semaphore(1)
        processed_count = 0

        # Alterações acumuladas como dados simples ({id: {campo: valor}}), NÃO
        # aplicadas na sessão `db` — a conexão dela morre durante os downloads
        # longos. São persistidas no fim, numa conexão nova (_persist_sync_updates).
        pending_updates: dict = {}

        async def download_one_manhwa(manhwa):
            nonlocal processed_count
            async with manhwa_sem:
                processed_count += 1
                manhwa_start = time.time()
                print(f"\n{'─' * 50}")
                print(f"📦 [{processed_count}/{len(manhwas_to_download)}] Processando: {manhwa.title}")
                print(f"   Link: {manhwa.notes}")
                try:
                    await asyncio.to_thread(_curar_pasta_download, manhwa.title)
                    dl_result = await scraper.download_cbz_from_topic(manhwa.notes, manhwa.title)
                    dl_result["manhwa_title"] = manhwa.title
                    try:
                        trocados = await asyncio.to_thread(
                            traducao_pipeline.limpar_apos_telegram, _manhwa_download_dir(manhwa.title))
                        if trocados:
                            print(f"   🔁 Tradução do Claude trocada pela do Telegram: {', '.join(trocados)}")
                    except OSError as exc:
                        print(f"   ⚠️  Não deu pra limpar as traduções do Claude: {exc}")
                    
                    elapsed = time.time() - manhwa_start
                    dl = dl_result.get('downloaded', 0)
                    sk = dl_result.get('skipped', 0)
                    rp = dl_result.get('replaced', 0)
                    er = dl_result.get('errors', 0)
                    
                    print(f"   📊 Resultado: {dl} baixados | {sk} já existiam | {rp} substituídos | {er} erros")
                    print(f"   ⏱️  Tempo: {elapsed:.1f}s")
                    
                    # Acumular alterações (aplicadas no banco só no fim, numa
                    # conexão nova — ver _persist_sync_updates).
                    changes = {}

                    # Atualizar total de capítulos no banco de dados
                    if dl_result.get("success") and "total" in dl_result:
                        total_found = dl_result["total"]
                        # Tópico lido sem nenhum .cbz (vazio, mensagens apagadas,
                        # leitura parcial) NÃO zera um total válido — mesma regra do
                        # review-all (EMPTY_TOPIC). Era isso que deixava o card do app
                        # e da web com "Cap: 39" sem o "/ 55": cada "Sincronizar"
                        # regravava 0 por cima do total real.
                        if total_found <= 0 and (manhwa.total_chapters or 0) > 0:
                            print(f"   📭 Tópico sem .cbz — total mantido em {manhwa.total_chapters}")
                        elif manhwa.total_chapters != total_found:
                            print(f"   🔄 Atualizando total de capítulos: {manhwa.total_chapters} → {total_found}")
                            changes["total_chapters"] = total_found

                    # Atualizar reação média (recalculada no mesmo loop do download)
                    if dl_result.get("success") and "medium_reaction" in dl_result:
                        new_reaction = dl_result["medium_reaction"]
                        if manhwa.medium_reaction != new_reaction:
                            print(f"   ❤️ Atualizando reação média: {manhwa.medium_reaction} → {new_reaction}")
                            changes["medium_reaction"] = new_reaction

                    if changes:
                        pending_updates[manhwa.id] = changes

                    return dl_result
                except Exception as e:
                    elapsed = time.time() - manhwa_start
                    print(f"   ❌ ERRO após {elapsed:.1f}s: {str(e)}")
                    return {
                        "manhwa_title": manhwa.title,
                        "success": False,
                        "message": str(e),
                        "downloaded": 0,
                        "skipped": 0,
                        "errors": 1,
                    }

        # Disparar todos os downloads em paralelo (limitado pelo semáforo)
        tasks = [download_one_manhwa(m) for m in manhwas_to_download]
        results_list = await asyncio.gather(*tasks)

        # Agregar totais
        total_downloaded = sum(r.get("downloaded", 0) for r in results_list)
        total_skipped = sum(r.get("skipped", 0) for r in results_list)
        total_errors = sum(r.get("errors", 0) for r in results_list)

        failed_manhwas = [r.get("manhwa_title", "?") for r in results_list if not r.get("success")]

        if failed_manhwas:
            # Atomicidade: se QUALQUER manhwa falhou, descarta TODAS as alterações
            # desta sincronização (total_chapters/medium_reaction de quem teve sucesso
            # inclusos) para não deixar o banco em estado intermediário que só se
            # resolve numa segunda tentativa. Como nada foi escrito ainda (as mudanças
            # só existem em `pending_updates`, na memória), basta descartá-las — não há
            # transação suja pra reverter, então isso nunca toca na conexão morta.
            print(f"\n🔄 ROLLBACK: {len(failed_manhwas)} manhwa(s) falharam — descartando TODAS as alterações desta sincronização.")
            print(f"   Manhwas com falha: {', '.join(failed_manhwas)}")
            print(f"   Alterações descartadas: {len(pending_updates)} manhwa(s) que haviam tido sucesso.")
            pending_updates.clear()
            # Descarta a sessão do request antes de responder: ela ficou ociosa
            # durante os downloads e a conexão provavelmente já morreu. Sem isso,
            # o get_db() ainda tentaria commitar nela depois da resposta.
            await safe_rollback(db)
            print("   ↩️  Rollback concluído — nenhuma alteração foi salva no banco.")

            total_elapsed = time.time() - sync_start
            print(f"\n{'=' * 60}")
            print(f"❌ SINCRONIZAÇÃO FALHOU (revertida)")
            print(f"   Manhwas processados: {len(manhwas_to_download)}")
            print(f"   Manhwas com erro:    {len(failed_manhwas)}")
            print(f"   Tempo total:        {total_elapsed:.1f}s")
            print(f"{'=' * 60}\n")

            resposta = {
                "success": False,
                "message": f"Sincronização falhou em {len(failed_manhwas)} manhwa(s) ({', '.join(failed_manhwas)}). Nenhuma alteração foi salva — tente novamente.",
                "results": results_list,
                "total_downloaded": total_downloaded,
                "total_skipped": total_skipped,
                "total_errors": total_errors,
                "manhwas_processed": len(manhwas_to_download),
            }
            print(f"❌ Retornando resposta de falha (revertida) ao frontend: {resposta['message']}")
            _iniciar_traducao_pos_sync()
            resposta["traducao_iniciada"] = traducao_job.rodando()
            return resposta

        # Todos os manhwas tiveram sucesso: persistir agora, numa conexão nova,
        # ANTES de montar a resposta. Se isso falhar, cai no except abaixo e o
        # frontend recebe falha — em vez de "sucesso" seguido de um 500 solto.
        await _persist_sync_updates(pending_updates)

        # Tudo já está persistido na conexão nova. A sessão `db` do request não
        # tem nenhuma alteração em memória (as mudanças só existiram em
        # `pending_updates`), então damos rollback explícito nela: descarta
        # qualquer estado intermediário e evita que o get_db() tente commitar
        # numa conexão que ficou minutos ociosa e já está morta.
        await safe_rollback(db)

        # Com o disco já atualizado: ajusta Lendo ↔ Completos (ver _reconciliar_status).
        mudancas_status = await _reconciliar_status_pos_sync()

        total_elapsed = time.time() - sync_start
        print(f"\n{'=' * 60}")
        print(f"✅ SINCRONIZAÇÃO CONCLUÍDA")
        print(f"   Manhwas processados: {len(manhwas_to_download)}")
        print(f"   Capítulos baixados:  {total_downloaded}")
        print(f"   Já existiam:        {total_skipped}")
        print(f"   Erros:              {total_errors}")
        print(f"   Tempo total:        {total_elapsed:.1f}s")
        print(f"{'=' * 60}\n")

        asura_novos = await _novos_caps_asura()
        resposta = {
            "success": True,
            "message": f"Sincronização concluída! {total_downloaded} baixados, {total_skipped} já existiam, {total_errors} erros."
                       + _resumo_status(mudancas_status) + _resumo_asura(asura_novos),
            "asura_novos": asura_novos,
            "status_alterados": mudancas_status,
            "results": results_list,
            "total_downloaded": total_downloaded,
            "total_skipped": total_skipped,
            "total_errors": total_errors,
            "manhwas_processed": len(manhwas_to_download),
        }
        print(f"✅ Retornando resposta de sucesso ao frontend: {resposta['message']}")
        _iniciar_traducao_pos_sync()
        resposta["traducao_iniciada"] = traducao_job.rodando()
        return resposta

    except ImportError:
        # Falha crítica antes/durante a conexão com o Telegram — nenhuma alteração
        # chegou a ser feita no banco (ainda não houve nenhum db.add). Retornamos
        # JSONResponse diretamente (em vez de HTTPException) para que o corpo
        # continue no mesmo formato { success, message, ... } que o frontend espera,
        # ao invés do { detail: ... } padrão do FastAPI para HTTPException.
        print("❌ ERRO CRÍTICO: Módulo telegram_scraper não encontrado.")
        return JSONResponse(status_code=500, content={
            "success": False,
            "message": "Módulo telegram_scraper não encontrado.",
            "results": [],
            "total_downloaded": 0,
            "total_skipped": 0,
            "total_errors": 0,
            "manhwas_processed": 0,
        })
    except Exception as e:
        print(f"❌ ERRO CRÍTICO na sincronização: {str(e)}")
        log_error(e, context="ERRO CRÍTICO na sincronização (/api/manhwas/download-all)")
        return JSONResponse(status_code=500, content={
            "success": False,
            "message": f"Erro na sincronização: {str(e)}",
            "results": [],
            "total_downloaded": 0,
            "total_skipped": 0,
            "total_errors": 0,
            "manhwas_processed": 0,
        })

def _pasta_para_traducao(title: str) -> str:
    return _pasta_existente(title) or _manhwa_download_dir(title)


async def _novos_caps_asura() -> List[dict]:
    """No Sincronizar, as obras só da Asura ("forçar Asura" + Sincronizar ligado) não
    passam pelo Telegram: confere a lista de capítulos da Asura e atualiza o total.
    A tradução dos novos é feita em seguida pelo job (`_iniciar_traducao_pos_sync`)."""
    from traducao import asura
    novos = []
    try:
        async with async_session_maker() as db:
            rows = (await db.execute(
                select(ManhwaModel, ManhwaTraducao.asura_slug)
                .join(ManhwaTraducao, ManhwaTraducao.manhwa_id == ManhwaModel.id)
                .where(ManhwaTraducao.forcar_asura == True, ManhwaModel.download == True)  # noqa: E712
            )).all()
            for m, slug in rows:
                if not slug:
                    continue
                try:
                    caps = await asyncio.to_thread(asura.capitulos, slug)
                except Exception as e:
                    log_error(e, context=f"Sincronizar: lista de capítulos da Asura ({m.title})")
                    continue
                total = int(max(caps)) if caps else 0
                if total > (m.total_chapters or 0):
                    print(f"   🆕 Asura: {m.title} — {m.total_chapters or 0} → {total}")
                    novos.append({"id": m.id, "title": m.title, "antes": m.total_chapters or 0, "total": total})
                    m.total_chapters = total
            await db.commit()
    except Exception as e:
        log_error(e, context="Sincronizar: checagem da Asura")
    return novos


def _resumo_asura(novos: List[dict]) -> str:
    if not novos:
        return ""
    return " Asura: " + ", ".join(f"{n['title'].split(' - ')[0]} ({n['antes']} → {n['total']})" for n in novos) + "."


def _iniciar_traducao_pos_sync():
    """Depois do Sincronizar: traduz da Asura quem está parado há mais de 30 dias
    (ou com "forçar Asura"). Em segundo plano — acompanhe em /api/traducao/status."""
    if os.environ.get("TRADUCAO_AUTO", "1") == "0":
        return
    if traducao_job.iniciar(async_session_maker, _pasta_para_traducao):
        print("🈯 Tradução automática (Asura → PT-BR) iniciada em segundo plano.")


class TraducaoConfig(BaseModel):
    forcar_asura: Optional[bool] = None
    asura_slug: Optional[str] = None


class TraducaoIniciar(BaseModel):
    ids: Optional[List[int]] = None


@app.get("/api/traducao/status")
def traducao_status():
    return traducao_job.ESTADO


@app.post("/api/traducao/iniciar", status_code=202)
async def traducao_iniciar(req: TraducaoIniciar):
    if not traducao_job.iniciar(async_session_maker, _pasta_para_traducao, ids=req.ids):
        return JSONResponse(status_code=409, content={"success": False, "message": "Já tem uma tradução rodando.",
                                                      "estado": traducao_job.ESTADO})
    return {"success": True, "message": "Tradução iniciada.", "estado": traducao_job.ESTADO}


class TraducaoMotor(BaseModel):
    motor: str  # "claude" | "auto"


@app.get("/api/traducao/motor")
def traducao_motor():
    from traducao import ia as _ia
    return {"motor": _ia.motor_escolhido(), "usando": _ia.motor()}


@app.post("/api/traducao/motor")
def traducao_motor_trocar(req: TraducaoMotor):
    m = traducao_job.trocar_motor(req.motor, async_session_maker, _pasta_para_traducao)
    return {"success": True, "motor": m, "estado": traducao_job.ESTADO}


@app.post("/api/traducao/parar")
def traducao_parar():
    parou = traducao_job.parar()
    return {"success": True, "message": "Parando: termina o lote atual e não pega outro." if parou
            else "Nada rodando.", "estado": traducao_job.ESTADO}


# ---------------------------------------------------------------- calibração manual da tradução

class CalibIniciar(BaseModel):
    obra: str
    cap: float
    etapas: Optional[List[str]] = None  # "ocr", "traducao", "montar"
    refazer: bool = False


class CalibOcr(BaseModel):
    falas: List[dict]


class CalibTraducao(BaseModel):
    itens: dict = {}
    aprovadas: List[int] = []


class CalibBalao(BaseModel):
    id: int
    categorias: List[str] = []
    comentario: str = ""


class CalibNota(BaseModel):
    nota: int
    comentario: str = ""
    aprovado: bool = False


class CalibRegra(BaseModel):
    etapa: str
    texto: str = ""
    obra: str = ""
    indice: Optional[int] = None


class CalibAjuste(BaseModel):
    obra: str = ""
    escala_fonte: Optional[float] = None
    centralizar: Optional[bool] = None


class Retraduzir(BaseModel):
    obra: str = ""


def _calib_erro(exc):
    return JSONResponse(status_code=400, content={"success": False, "message": str(exc)})


@app.get("/api/calibracao/obras")
def calib_obras():
    from traducao import calibracao
    return {"obras": calibracao.obras(), "resumo": calibracao.resumo_avaliacoes(), "regras": calibracao.ler_regras()}


@app.post("/api/calibracao/iniciar")
def calib_iniciar(req: CalibIniciar):
    from traducao import calibracao
    try:
        return calibracao.iniciar(req.obra, req.cap, req.etapas, req.refazer)
    except (ValueError, RuntimeError) as exc:
        return _calib_erro(exc)


@app.get("/api/calibracao/sessao/{chave}")
def calib_sessao(chave: str):
    from traducao import calibracao
    s = calibracao.ler_sessao(chave)
    if s is None:
        raise HTTPException(status_code=404, detail="Sessão não existe")
    return s


@app.get("/api/calibracao/sessao/{chave}/img/{arquivo}")
def calib_img(chave: str, arquivo: str):
    from traducao import calibracao
    if "/" in arquivo or "\\" in arquivo or ".." in arquivo or not arquivo.endswith(".jpg"):
        raise HTTPException(status_code=400, detail="arquivo inválido")
    caminho = os.path.join(calibracao._dir(os.path.basename(chave)), arquivo)
    if not os.path.isfile(caminho):
        raise HTTPException(status_code=404, detail="imagem não existe")
    return FileResponse(caminho, media_type="image/jpeg", headers={"Cache-Control": "no-cache"})


@app.post("/api/calibracao/sessao/{chave}/ocr")
def calib_ocr(chave: str, req: CalibOcr):
    from traducao import calibracao
    try:
        return calibracao.salvar_ocr(chave, req.falas)
    except ValueError as exc:
        return _calib_erro(exc)


@app.post("/api/calibracao/sessao/{chave}/traducao")
def calib_traducao(chave: str, req: CalibTraducao):
    from traducao import calibracao
    try:
        return calibracao.salvar_traducao(chave, req.itens, req.aprovadas)
    except ValueError as exc:
        return _calib_erro(exc)


@app.post("/api/calibracao/sessao/{chave}/balao")
def calib_balao(chave: str, req: CalibBalao):
    from traducao import calibracao
    try:
        return calibracao.avaliar_balao(chave, req.id, req.categorias, req.comentario)
    except ValueError as exc:
        return _calib_erro(exc)


@app.post("/api/calibracao/sessao/{chave}/nota")
def calib_nota(chave: str, req: CalibNota):
    from traducao import calibracao
    try:
        return calibracao.nota_geral(chave, req.nota, req.comentario, req.aprovado)
    except ValueError as exc:
        return _calib_erro(exc)


@app.post("/api/calibracao/sessao/{chave}/aplicar")
def calib_aplicar(chave: str):
    from traducao import calibracao
    try:
        return {"success": True, "arquivo": calibracao.aplicar(chave)}
    except ValueError as exc:
        return _calib_erro(exc)


@app.post("/api/calibracao/regras")
def calib_regra(req: CalibRegra):
    from traducao import calibracao
    try:
        if req.indice is not None:
            return calibracao.remover_regra(req.etapa, req.indice, req.obra)
        return calibracao.adicionar_regra(req.etapa, req.texto, req.obra)
    except ValueError as exc:
        return _calib_erro(exc)


@app.post("/api/calibracao/ajustes")
def calib_ajuste(req: CalibAjuste):
    from traducao import calibracao
    return calibracao.ajustar(req.obra, escala_fonte=req.escala_fonte, centralizar=req.centralizar)


@app.post("/api/calibracao/sugerir")
def calib_sugerir(req: Retraduzir):
    """Começa a gerar as regras em segundo plano (um pedido por vez); acompanhe no GET."""
    from traducao import calibracao
    return calibracao.iniciar_sugestao(req.obra)


@app.get("/api/calibracao/sugerir")
def calib_sugerir_status():
    from traducao import calibracao
    return calibracao.SUGESTAO


@app.get("/api/traducao/retraduzir")
def retraduzir_status():
    from traducao import retraduzir
    return retraduzir.estado()


@app.post("/api/traducao/retraduzir")
def retraduzir_iniciar(req: Retraduzir):
    from traducao import retraduzir
    if traducao_job.rodando():
        return JSONResponse(status_code=409, content={"success": False,
                                                      "message": "A fila de tradução está rodando: pare ela antes."})
    try:
        return retraduzir.iniciar(req.obra)
    except RuntimeError as exc:
        return JSONResponse(status_code=409, content={"success": False, "message": str(exc)})


@app.post("/api/traducao/retraduzir/parar")
def retraduzir_parar():
    from traducao import retraduzir
    retraduzir.parar()
    return retraduzir.estado()


@app.get("/api/traducao")
async def traducao_listar(db: AsyncSession = Depends(get_db)):
    """Config/estado da tradução automática de cada manhwa que tem linha."""
    linhas = [r.to_dict() for r in (await db.execute(select(ManhwaTraducao))).scalars()]
    return linhas


@app.put("/api/traducao/{manhwa_id}")
async def traducao_configurar(manhwa_id: int, req: TraducaoConfig, db: AsyncSession = Depends(get_db)):
    """Liga/desliga "só tradução da Asura" e/ou corrige o slug da obra na Asura."""
    m = await db.get(ManhwaModel, manhwa_id)
    if m is None:
        raise HTTPException(status_code=404, detail="Manhwa não encontrado")
    row = await db.get(ManhwaTraducao, manhwa_id)
    if row is None:
        row = ManhwaTraducao(manhwa_id=manhwa_id, forcar_asura=False)
        db.add(row)
    if req.forcar_asura is not None:
        row.forcar_asura = req.forcar_asura
    if req.asura_slug is not None:
        slug = req.asura_slug.strip()
        mm = re.search(r"/comics/([a-z0-9-]+)", slug)
        row.asura_slug = mm.group(1) if mm else slug
        row.slug_checado_at = datetime.now(timezone.utc)
    row.atualizado_at = datetime.now(timezone.utc)
    await db.commit()
    return row.to_dict()


@app.post("/api/manhwas/review-all")
async def review_all_manhwas(limit: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    """
    Revisita todos os manhwas com link do Telegram e recalcula os metadados do tópico:
    `total_chapters` (quantidade de .cbz) e `medium_reaction` (média de reações por capítulo).

    Diferente do `/api/manhwas/download-all`, nada é baixado — só a leitura das estatísticas
    do tópico. Manhwas sem link do Telegram nas `notes` são pulados silenciosamente.

    `limit` (opcional) revisa só os N primeiros manhwas. Uma revisão completa leva
    dezenas de minutos (ver a nota de performance em AGENT_INSTRUCTIONS.md), então o
    limite serve para validar a rota de ponta a ponta sem esperar o lote inteiro.

    Política: **partial success**. Uma falha de leitura no Telegram (link morto, tópico
    privado, timeout) afeta apenas o manhwa em questão — os demais são persistidos
    normalmente. A atomicidade "tudo ou nada" vale só para a escrita no banco: se o
    commit falhar, nenhuma alteração entra. Ver AGENT_INSTRUCTIONS.md (Backend).
    """
    review_start = time.time()
    print("\n" + "=" * 60)
    print("🔎 REVISÃO DE MANHWAS INICIADA")
    print(f"⏰ Horário: {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 60)

    print("\n🔍 Buscando manhwas no banco de dados...")
    # ORDER BY explícito: sem ele o Postgres devolve as linhas em ordem arbitrária,
    # que muda depois de cada UPDATE (linhas atualizadas migram no heap). Isso tornava
    # o `limit` não-determinístico — cada execução revisava um subconjunto diferente.
    result = await db.execute(select(ManhwaModel).order_by(ManhwaModel.id))
    all_manhwas = result.scalars().all()
    print(f"   Total de manhwas no banco: {len(all_manhwas)}")

    manhwas_to_review = [m for m in all_manhwas if m.notes and 't.me' in m.notes]
    skipped_count = len(all_manhwas) - len(manhwas_to_review)

    print(f"   Com link do Telegram: {len(manhwas_to_review)}")
    print(f"   Sem link (pulados):   {skipped_count}")

    if limit is not None and limit > 0:
        manhwas_to_review = manhwas_to_review[:limit]
        print(f"   ✂️  limit={limit} — revisando só os {len(manhwas_to_review)} primeiros.")

    if not manhwas_to_review:
        print("⚠️  Nenhum manhwa elegível para revisão.")
        print("=" * 60 + "\n")
        return {
            "success": True,
            "message": "Nenhum manhwa com link do Telegram encontrado.",
            "total_processed": 0,
            "total_updated": 0,
            "total_errors": 0,
            "results": [],
        }

    print("\n📋 Fila de revisão:")
    for i, m in enumerate(manhwas_to_review, 1):
        print(f"   {i}. {m.title}")

    try:
        # Import tardio (igual ao get_telegram_scraper()): mantém o telethon opcional
        # e faz o `except ImportError` abaixo continuar valendo.
        from telegram_scraper import (
            DEFINITIVE_ERROR_TYPES,
            EMPTY_TOPIC,
            TEMPORARY_ERROR_TYPES,
        )

        print("\n🔌 Conectando ao Telegram...")
        scraper = await get_telegram_scraper()
        print("   ✅ Conexão com Telegram estabelecida.")

        # Leituras de tópico são I/O puro (espera de resposta do Telegram), então
        # rodar em paralelo derruba o tempo total. O teto é a tolerância de flood
        # do Telegram: acima de ~4 leituras simultâneas o risco de FloodWait 429
        # sobe sem ganho real de throughput. Ajustável por REVIEW_PARALLELISM.
        # Se aparecer flood wait, o scraper freia TODAS as leituras juntas
        # (`_wait_flood_gate`), então subir esse número degrada suave em vez de quebrar.
        manhwa_sem = asyncio.Semaphore(REVIEW_PARALLELISM)
        processed_count = 0
        RETRY_DELAY_SECONDS = 5
        print(f"   ⚡ Paralelismo: {REVIEW_PARALLELISM} leitura(s) simultânea(s) de tópico.")

        # Mesmo padrão do download-all: a leitura das stats de todos os tópicos leva
        # minutos e a conexão da sessão `db` morre nesse meio tempo. As alterações
        # ficam como dados simples aqui e são aplicadas no fim, numa conexão nova.
        pending_updates: dict = {}

        # Soma dos tempos individuais de leitura. Comparada com o tempo de parede no
        # fim, dá o speedup REAL medido do paralelismo (sem chutar baseline).
        serial_seconds = 0.0

        async def read_stats_with_retry(manhwa, log):
            """Lê as stats do tópico, repetindo UMA vez em caso de erro temporário.

            Erro definitivo (link morto, tópico privado) não é repetido: o resultado
            seria o mesmo e só atrasaria a revisão inteira. Em flood wait, respeita o
            tempo que o próprio Telegram pediu — o scraper já segurou as outras
            leituras paralelas no mesmo instante.
            """
            stats = await scraper._get_topic_stats(manhwa.notes)
            if stats.get("error_type") in TEMPORARY_ERROR_TYPES:
                espera = stats.get("retry_after") or RETRY_DELAY_SECONDS
                log.append(
                    f"   ⏳ Erro temporário ({stats.get('error_type')}) — "
                    f"tentando de novo em {espera}s..."
                )
                await asyncio.sleep(espera)
                stats = await scraper._get_topic_stats(manhwa.notes)
            return stats

        async def review_one_manhwa(manhwa):
            nonlocal processed_count, serial_seconds
            async with manhwa_sem:
                manhwa_start = time.time()

                # Com leituras concorrentes, prints soltos de corrotinas diferentes se
                # embaralham. Cada manhwa acumula suas linhas e solta um bloco só.
                log = [f"   Link: {manhwa.notes}"]

                old_chapters = manhwa.total_chapters
                old_reaction = manhwa.medium_reaction

                base_result = {
                    "manhwa_id": manhwa.id,
                    "manhwa_title": manhwa.title,
                    "old_total_chapters": old_chapters,
                    "old_medium_reaction": old_reaction,
                }

                def flush(elapsed):
                    """Imprime o bloco deste manhwa de uma vez só."""
                    nonlocal processed_count
                    processed_count += 1
                    cabecalho = (
                        f"\n{'─' * 50}\n"
                        f"🔎 [{processed_count}/{len(manhwas_to_review)}] {manhwa.title} "
                        f"({elapsed:.1f}s)"
                    )
                    print("\n".join([cabecalho] + log))

                try:
                    stats = await read_stats_with_retry(manhwa, log)
                except Exception as e:
                    # Rede/telethon explodindo fora do tratamento do scraper. Continua
                    # sendo falha só DESTE manhwa — os outros seguem normalmente.
                    elapsed = time.time() - manhwa_start
                    serial_seconds += elapsed
                    log.append(f"   ❌ ERRO inesperado: {e}")
                    flush(elapsed)
                    return {
                        **base_result,
                        "success": False,
                        "updated": False,
                        "error_type": "unknown",
                        "error_message": f"{type(e).__name__}: {e}",
                        "message": f"Erro inesperado ao ler o tópico: {e}",
                        "elapsed": round(elapsed, 1),
                    }

                cbz_count = stats.get("cbz_count", 0)
                avg_reactions = stats.get("avg_reactions", 0)
                error_type = stats.get("error_type")
                error_message = stats.get("error_message")
                elapsed = time.time() - manhwa_start
                serial_seconds += elapsed

                # Tópico existe e foi lido, só não tem CBZ. Não é erro — mas também não
                # gravamos 0 por cima de um valor válido, então conta como "sem mudança".
                if error_type == EMPTY_TOPIC:
                    log.append("   📭 Tópico vazio (0 CBZs) — nada a alterar.")
                    flush(elapsed)
                    return {
                        **base_result,
                        "success": True,
                        "updated": False,
                        "error_type": EMPTY_TOPIC,
                        "error_message": error_message,
                        "message": "Tópico sem nenhum .cbz — banco mantido como está.",
                        "total_chapters": old_chapters,
                        "medium_reaction": old_reaction,
                        "elapsed": round(elapsed, 1),
                    }

                # Falha de leitura: registra o motivo e segue. NÃO reverte os outros —
                # antes, um único tópico morto descartava centenas de updates corretos.
                if error_type:
                    definitivo = error_type in DEFINITIVE_ERROR_TYPES
                    rotulo = "definitivo" if definitivo else "temporário"
                    log.append(f"   ❌ Falha [{error_type}/{rotulo}]: {error_message}")
                    flush(elapsed)
                    return {
                        **base_result,
                        "success": False,
                        "updated": False,
                        "error_type": error_type,
                        "error_message": error_message,
                        "definitive": definitivo,
                        "message": f"Falha ao ler o tópico ({error_type}): {error_message}",
                        "elapsed": round(elapsed, 1),
                    }

                log.append(f"   📊 Resultado: {cbz_count} CBZs | reação média: {avg_reactions}")

                changes = {}
                if manhwa.total_chapters != cbz_count:
                    log.append(f"   🔄 Total de capítulos: {old_chapters} → {cbz_count}")
                    changes["total_chapters"] = cbz_count
                if manhwa.medium_reaction != avg_reactions:
                    log.append(f"   ❤️  Reação média: {old_reaction} → {avg_reactions}")
                    changes["medium_reaction"] = avg_reactions

                updated = bool(changes)
                if updated:
                    pending_updates[manhwa.id] = changes
                else:
                    log.append("   ✔️  Já estava atualizado — nada a alterar.")
                flush(elapsed)

                return {
                    **base_result,
                    "success": True,
                    "updated": updated,
                    "error_type": None,
                    "error_message": None,
                    "total_chapters": cbz_count,
                    "medium_reaction": avg_reactions,
                    "elapsed": round(elapsed, 1),
                }

        tasks = [review_one_manhwa(m) for m in manhwas_to_review]
        results_list = await asyncio.gather(*tasks)

        total_updated = sum(1 for r in results_list if r.get("updated"))
        failed_results = [r for r in results_list if not r.get("success")]
        failed_manhwas = [r.get("manhwa_title", "?") for r in failed_results]
        total_errors = len(failed_results)
        total_empty = sum(1 for r in results_list if r.get("error_type") == EMPTY_TOPIC)

        # Resumo por tipo de erro: ajuda a saber se é link podre (definitivo) ou se
        # vale rodar a revisão de novo mais tarde (temporário).
        errors_by_type: dict = {}
        for r in failed_results:
            tipo = r.get("error_type") or "unknown"
            errors_by_type[tipo] = errors_by_type.get(tipo, 0) + 1

        if failed_results:
            print(f"\n⚠️  {total_errors} manhwa(s) falharam na leitura do Telegram:")
            for r in failed_results:
                print(f"   • {r.get('manhwa_title')} [{r.get('error_type')}]: {r.get('error_message')}")
            print(f"   Resumo por tipo: {errors_by_type}")
            print(
                f"   ➡️  Partial success: as {len(pending_updates)} alteração(ões) bem-sucedida(s) "
                "serão persistidas mesmo assim."
            )

        # Persistir os sucessos numa conexão nova, independentemente das falhas de
        # leitura acima. Atomicidade agora vale só para a ESCRITA: ou todas as
        # alterações válidas entram, ou nenhuma entra.
        try:
            await _persist_sync_updates(pending_updates)
        except Exception as persist_exc:
            # Falha de PERSISTÊNCIA (constraint, permissão no banco, conexão morta):
            # aqui sim nada foi salvo. `_persist_sync_updates()` já desfez a própria
            # transação; o rollback abaixo só descarta a sessão do request.
            await safe_rollback(db)
            total_elapsed = time.time() - review_start
            print(f"\n{'=' * 60}")
            print("❌ REVISÃO FALHOU AO PERSISTIR — nenhuma alteração foi salva.")
            print(f"   Motivo: {persist_exc}")
            print(f"   Tempo total: {total_elapsed:.1f}s")
            print(f"{'=' * 60}\n")
            return JSONResponse(status_code=500, content={
                "success": False,
                "message": f"Erro ao salvar as alterações no banco: {persist_exc}. Nenhuma alteração foi salva — tente novamente.",
                "total_processed": len(manhwas_to_review),
                "total_updated": 0,
                "total_errors": total_errors,
                "total_empty": total_empty,
                "errors_by_type": errors_by_type,
                "persisted": False,
                "results": results_list,
            })

        # Alterações já persistidas; a sessão `db` não tem nada em memória. Rollback
        # explícito para o get_db() não tentar commitar na conexão morta. Só aqui, no
        # fim do endpoint — no meio do partial success ele quebraria a sessão à toa.
        await safe_rollback(db)

        total_elapsed = time.time() - review_start

        # Performance: `serial_seconds` é quanto essas mesmas leituras teriam custado
        # uma atrás da outra (semáforo=1). Comparado ao tempo de parede, dá o ganho
        # medido — não uma estimativa chutada.
        throughput = len(manhwas_to_review) / total_elapsed if total_elapsed > 0 else 0
        speedup = serial_seconds / total_elapsed if total_elapsed > 0 else 1.0
        economia_pct = (1 - 1 / speedup) * 100 if speedup > 1 else 0.0
        minutos, segundos = divmod(int(total_elapsed), 60)

        print(f"\n{'=' * 60}")
        print("✅ REVISÃO CONCLUÍDA" + (" (com falhas parciais)" if total_errors else ""))
        print(f"   Manhwas processados: {len(manhwas_to_review)}")
        print(f"   Manhwas atualizados: {total_updated}")
        print(f"   Tópicos vazios:      {total_empty}")
        print(f"   Sem link (pulados):  {skipped_count}")
        print(f"   Erros:               {total_errors}")
        print(f"   Tempo total:         {minutos}m{segundos:02d}s")
        print(
            f"   ⏱️  {minutos}m{segundos:02d}s | {len(manhwas_to_review)} tópicos | "
            f"{throughput:.1f} tópicos/s ({REVIEW_PARALLELISM} paralelos) | "
            f"{speedup:.1f}x vs. sequencial (~{economia_pct:.0f}% mais rápido)"
        )
        print(f"   (soma dos tempos individuais: {serial_seconds:.0f}s)")
        print(f"{'=' * 60}\n")

        mensagem = (
            f"Revisão concluída! {len(manhwas_to_review)} processados, "
            f"{total_updated} atualizados, {total_errors} erros."
        )
        if total_errors:
            mensagem += (
                f" As alterações dos {len(manhwas_to_review) - total_errors} manhwa(s) que deram certo"
                f" foram salvas. Falharam: {', '.join(failed_manhwas)}."
            )

        return {
            "success": True,
            "message": mensagem,
            "total_processed": len(manhwas_to_review),
            "total_updated": total_updated,
            "total_errors": total_errors,
            "total_empty": total_empty,
            "errors_by_type": errors_by_type,
            "persisted": True,
            "performance": {
                "elapsed_seconds": round(total_elapsed, 1),
                "topics_per_second": round(throughput, 2),
                "parallelism": REVIEW_PARALLELISM,
                "serial_seconds": round(serial_seconds, 1),
                "speedup_vs_sequential": round(speedup, 2),
            },
            "results": results_list,
        }

    except ImportError:
        print("❌ ERRO CRÍTICO: Módulo telegram_scraper não encontrado.")
        raise HTTPException(status_code=500, detail="Módulo telegram_scraper não encontrado.")
    except Exception as e:
        print(f"❌ ERRO CRÍTICO na revisão: {str(e)}")
        log_error(e, context="ERRO CRÍTICO na revisão (/api/manhwas/review-all)")
        raise HTTPException(status_code=500, detail=f"Erro na revisão: {str(e)}")

async def _ler_existentes(session) -> tuple:
    """`(chaves de título, links de tópico, ids de post)` do que já está no banco.

    O id do post do índice (no nome da capa) e o link do tópico de capítulos
    (`notes`) identificam o manhwa de verdade: o canal edita legendas (põe
    "(Cancelado)", uma hashtag "#Comic" na 1ª linha...) e os nomes são corrigidos
    no banco — comparar só o título fazia o import criar uma cópia a cada edição.

    Manhwa com tópico `morto` (verificação de fontes) fica DE FORA: assim o
    scraper lê o post dele por inteiro e o persist pode re-vincular o manhwa ao
    tópico novo (ver `_ler_mortos` / `_motivo_morto`).
    """
    mortos = set(await _ids_mortos(session))
    result = await session.execute(select(ManhwaModel.id, ManhwaModel.title, ManhwaModel.notes, ManhwaModel.cover_url))
    titulos, links, posts = set(), set(), set()
    for mid, title, notes, cover_url in result.all():
        if mid in mortos:
            continue
        if title:
            titulos.add(title_key(title))
        if notes and notes.strip():
            links.add(link_key(notes))
        post_id = post_id_from_cover(cover_url)
        if post_id is not None:
            posts.add(post_id)
    return titulos, links, posts


async def _ids_mortos(session) -> list:
    """Ids dos manhwas cujo tópico a verificação de fontes marcou como `morto` ou
    `vazio` (tópico sem mensagem nenhuma — na prática, apagado)."""
    res = await session.execute(select(ManhwaSaude.manhwa_id)
                                .where(ManhwaSaude.fonte_status.in_(("morto", "vazio"))))
    return [r[0] for r in res.all()]


async def _ler_mortos(session) -> dict:
    """`{id: {"title", "notes", "post_id", "title_key"}}` dos manhwas com tópico morto."""
    ids = await _ids_mortos(session)
    if not ids:
        return {}
    res = await session.execute(select(ManhwaModel.id, ManhwaModel.title, ManhwaModel.notes, ManhwaModel.cover_url)
                                .where(ManhwaModel.id.in_(ids)))
    return {mid: {"title": t, "notes": n, "post_id": post_id_from_cover(c), "title_key": title_key(t or "")}
            for mid, t, n, c in res.all()}


def _motivo_morto(m_data: dict, mortos: dict):
    """`(id, troca)` se esse post do índice é um manhwa de tópico morto, senão `(None, False)`.

    Casa pelo link (o mesmo tópico morto), pelo post ou pelo nome. `troca` é True
    só quando o post aponta para um tópico DIFERENTE do morto (re-vincular); com o
    mesmo link morto o item conta como "já existe" — os mortos ficam fora dos
    conjuntos de `_ler_existentes`, então sem isso o import criaria uma cópia."""
    if not mortos:
        return None, False
    link_novo = link_key(m_data.get('notes'))
    raw_title = str(m_data.get('raw_title') or m_data.get('title') or '')
    chave = title_key(normalize_title(raw_title) or str(m_data.get('title') or ''))
    for mid, d in mortos.items():
        mesmo_link = bool(link_novo) and link_key(d["notes"]) == link_novo
        mesmo_post = m_data.get('post_id') is not None and m_data.get('post_id') == d["post_id"]
        if not (mesmo_link or mesmo_post or chave == d["title_key"]):
            continue
        troca = bool(link_novo) and 't.me/' in link_novo and not mesmo_link
        return mid, troca
    return None, False


def _motivo_existente(m_data: dict, titulos: set, links: set, posts: set):
    """Por que esse item do scraper já está no banco (`post`/`link`/`titulo`), ou None.

    Mesma ordem do scraper: o post (id na capa) é o sinal mais forte, depois o
    tópico de capítulos, por último o nome normalizado."""
    post_id = m_data.get('post_id')
    if post_id is not None and post_id in posts:
        return "post"
    link = link_key(m_data.get('notes'))
    if link and link in links:
        return "link"
    raw_title = str(m_data.get('raw_title') or m_data.get('title') or '')
    if title_key(normalize_title(raw_title) or str(m_data.get('title') or '')) in titulos:
        return "titulo"
    return None


def _titulo_final(m_data: dict, overrides: dict) -> str:
    """Nome que vai pro banco: a correção do telegram_overrides.json, se houver,
    senão a legenda limpa."""
    post_id = m_data.get('post_id')
    if post_id is not None and post_id in overrides["titles"]:
        return overrides["titles"][post_id]
    raw_title = str(m_data.get('raw_title') or m_data.get('title') or '')
    return normalize_title(raw_title) or str(m_data.get('title') or '').strip()


def _marcar_como_existente(m_data: dict, titulos: set, links: set, posts: set) -> None:
    """Registra o item nos conjuntos, pra uma 2ª ocorrência no mesmo tópico ser pulada."""
    raw_title = str(m_data.get('raw_title') or m_data.get('title') or '')
    titulos.add(title_key(normalize_title(raw_title) or str(m_data.get('title') or '')))
    link = link_key(m_data.get('notes'))
    if link:
        links.add(link)
    if m_data.get('post_id') is not None:
        posts.add(m_data['post_id'])


async def _buscar_titulos_existentes() -> tuple:
    """Lê títulos/links do banco numa sessão curta, fechada ANTES do scraping.

    Se a leitura usasse a sessão do request, a conexão ficaria presa (e ociosa)
    durante todo o scraping do Telegram — e o Neon derruba conexão ociosa.
    """
    ultima_excecao = None
    for tentativa in (1, 2):
        async with async_session_maker() as read_session:
            try:
                return await _ler_existentes(read_session)
            except Exception as exc:
                ultima_excecao = exc
                await safe_rollback(read_session)
                if tentativa == 1 and is_connection_closed_error(exc):
                    print(f"   ⚠️  Conexão morta ao ler os títulos ({exc}). Repetindo numa conexão nova...")
                    continue
                raise
    raise ultima_excecao


async def _persist_telegram_import(manhwa_data_list: list, auto_status: str, overrides: dict = None,
                                   relatorio: dict = None) -> tuple:
    """Grava os manhwas encontrados pelo scraper numa sessão/conexão NOVA.

    Mesmo motivo de `_persist_sync_updates`: o scraping (capas + stats de cada
    tópico) leva minutos, e a conexão aberta antes dele já morreu quando ele
    termina — antes isso estourava `connection is closed` e nada era importado.
    A checagem de duplicados também é refeita aqui, na conexão nova e numa única
    consulta, em vez de uma consulta por manhwa.

    Tudo numa transação: ou entram todos, ou nenhum. Retorna `(importados, ignorados)`.

    Manhwa com tópico morto que reaparece no índice (mesmo post ou mesmo nome,
    tópico novo) é RE-VINCULADO: `notes` (e a capa) passam para o post novo e a
    saúde volta para "pendente". Os re-vinculados vão em `relatorio["revinculados"]`.
    """
    overrides = overrides or load_overrides()
    ultima_excecao = None
    for tentativa in (1, 2):
        imported = 0
        skipped = 0
        revinculados = []
        async with async_session_maker() as write_session:
            try:
                existentes, links_existentes, posts_existentes = await _ler_existentes(write_session)
                mortos = await _ler_mortos(write_session)

                print("\n📝 Processando manhwas encontrados:")
                for i, m_data in enumerate(manhwa_data_list, 1):
                    title_display = m_data.get('title', 'Sem título')

                    if m_data.get('skipped_because_exists'):
                        skipped += 1
                        print(f"   {i}. ⏭️  {title_display} — já existe (pulado no scraper)")
                        continue

                    raw_title = str(m_data.get('raw_title') or m_data['title'])
                    clean_title = _titulo_final(m_data, overrides)

                    if m_data.get('post_id') in overrides["ignore"]:
                        skipped += 1
                        motivo_ignorado = overrides["ignore"][m_data['post_id']]
                        print(f"   {i}. 🚫 {title_display} — ignorado ({motivo_ignorado})")
                        continue
                    morto_id, troca = _motivo_morto(m_data, mortos)
                    if morto_id is not None and not troca:
                        skipped += 1
                        print(f"   {i}. ⏭️  {title_display} — já existe (tópico continua morto)")
                        continue
                    if morto_id is not None:
                        antigo = mortos.pop(morto_id)
                        valores = {"notes": m_data.get('notes')}
                        if m_data.get('cover_url'):
                            valores["cover_url"] = m_data['cover_url']
                        await write_session.execute(
                            update(ManhwaModel).where(ManhwaModel.id == morto_id).values(**valores))
                        saude_row = await write_session.get(ManhwaSaude, morto_id)
                        if saude_row is not None:
                            await write_session.delete(saude_row)
                        _marcar_como_existente(m_data, existentes, links_existentes, posts_existentes)
                        revinculados.append({"id": morto_id, "title": antigo["title"],
                                             "de": antigo["notes"], "para": m_data.get('notes')})
                        skipped += 1
                        print(f"   {i}. 🔗 {antigo['title']} — tópico morto trocado por {m_data.get('notes')}")
                        continue
                    if _motivo_existente(m_data, existentes, links_existentes, posts_existentes):
                        skipped += 1
                        print(f"   {i}. ⏭️  {title_display} — já existe no banco (pulado)")
                        continue

                    # Andamento vem do título original (antes de limpar).
                    derived_andamento = derive_andamento(raw_title)

                    write_session.add(ManhwaModel(
                        title=clean_title,
                        cover_url=m_data.get('cover_url'),
                        status=auto_status,
                        andamento=derived_andamento,
                        current_chapter=0,
                        total_chapters=m_data.get('total_chapters') or None,
                        medium_reaction=m_data.get('medium_reaction') or None,
                        rating=None,
                        notes=m_data.get('notes', ''),
                    ))
                    # Evita duplicar se o mesmo manhwa aparecer duas vezes no tópico.
                    _marcar_como_existente(m_data, existentes, links_existentes, posts_existentes)
                    imported += 1
                    chaps = m_data.get('total_chapters', '?')
                    react = m_data.get('medium_reaction', '?')
                    print(f"   {i}. ✅ {clean_title} — andamento: {derived_andamento} | caps: {chaps} | reações: {react}")

                print("\n💾 Salvando no banco de dados...")
                await write_session.commit()
                print("   ✅ Banco atualizado.")
                if relatorio is not None:
                    relatorio["revinculados"] = revinculados
                return imported, skipped
            except Exception as exc:
                ultima_excecao = exc
                await safe_rollback(write_session)
                if tentativa == 1 and is_connection_closed_error(exc):
                    print(f"   ⚠️  Conexão morta ao salvar ({exc}). Repetindo numa conexão nova...")
                    continue
                print(f"   ❌ Falha ao salvar a importação: {exc}")
                raise
    raise ultima_excecao


def _resumo_simulacao(manhwa_data_list: list, titulos: set, links: set, posts: set,
                      overrides: dict = None, banco: list = None, mortos: dict = None) -> dict:
    """Resposta do `dry_run`: o que entraria e por que o resto foi pulado.

    Usa as mesmas regras de `_persist_telegram_import` — contra o banco e dentro
    do próprio lote (mesmo manhwa postado duas vezes no tópico só entra uma vez)."""
    overrides = overrides or {"titles": {}, "ignore": {}}
    pulados = {"post": 0, "link": 0, "titulo": 0, "repetido_no_topico": 0, "ignorado": 0}
    titulos, links, posts = set(titulos), set(links), set(posts)
    do_banco = (set(titulos), set(links), set(posts))
    novos, revincularia = [], []
    mortos = dict(mortos or {})
    for m in manhwa_data_list:
        if m.get('post_id') in overrides["ignore"]:
            pulados["ignorado"] += 1
            continue
        morto_id, troca = (None, False) if m.get('skipped_because_exists') else _motivo_morto(m, mortos)
        if morto_id is not None and not troca:
            pulados["morto_mesmo_link"] = pulados.get("morto_mesmo_link", 0) + 1
            continue
        if morto_id is not None:
            antigo = mortos.pop(morto_id)
            revincularia.append({"id": morto_id, "title": antigo["title"], "de": antigo["notes"],
                                 "para": m.get('notes')})
            _marcar_como_existente(m, titulos, links, posts)
            continue
        if m.get('skipped_because_exists'):
            pulados[m.get('skip_reason') or 'titulo'] += 1
            continue
        motivo = _motivo_existente(m, *do_banco)
        if motivo:
            pulados[motivo] += 1
            continue
        if _motivo_existente(m, titulos, links, posts):
            pulados["repetido_no_topico"] += 1
            continue
        _marcar_como_existente(m, titulos, links, posts)
        novos.append({
            "post_id": m.get('post_id'), "title": _titulo_final(m, overrides),
            "raw_title": m.get('raw_title'), "notes": m.get('notes'),
            "corrected": m.get('post_id') in overrides["titles"],
        })

    # Suspeitas de repostagem: alguma parte do nome (PT ou EN) igual à de um
    # manhwa do banco ou de outro post novo. Não bloqueia nada — é pra revisar
    # e, se for o caso, pôr o post em "ignore" no telegram_overrides.json.
    partes_banco = {}
    for mid, titulo, _post in (banco or []):
        for k in title_parts_keys(titulo):
            partes_banco.setdefault(k, (mid, titulo))
    suspeitas, partes_novos = [], {}
    for n in novos:
        for k in title_parts_keys(n["title"]):
            if k in partes_banco:
                mid, titulo = partes_banco[k]
                suspeitas.append({"post_id": n["post_id"], "title": n["title"],
                                  "banco_id": mid, "banco_title": titulo})
                break
            if k in partes_novos and partes_novos[k]["post_id"] != n["post_id"]:
                outro = partes_novos[k]
                suspeitas.append({"post_id": n["post_id"], "title": n["title"],
                                  "outro_post_id": outro["post_id"], "outro_title": outro["title"]})
                break
        for k in title_parts_keys(n["title"]):
            partes_novos.setdefault(k, n)

    # Manhwas do banco cujo post não apareceu no tópico (post apagado/repostado).
    vistos = {m.get('post_id') for m in manhwa_data_list}
    sumiram = [{"id": mid, "title": titulo, "post_id": post}
               for mid, titulo, post in (banco or []) if post is not None and post not in vistos]

    print(f"   🧪 Simulação: {len(novos)} entrariam, pulados {pulados}, "
          f"{len(suspeitas)} suspeitas de repostagem, {len(sumiram)} posts sumiram do tópico")
    return {
        "success": True, "dry_run": True,
        "would_import": novos, "would_import_count": len(novos),
        "skipped": pulados, "total_found": len(manhwa_data_list),
        "possible_duplicates": suspeitas, "missing_from_topic": sumiram,
        "would_relink": revincularia,
    }


async def _ler_banco_para_simulacao() -> list:
    """`[(id, título, post_id)]` numa sessão curta (só usado no dry_run)."""
    async with async_session_maker() as s:
        result = await s.execute(select(ManhwaModel.id, ManhwaModel.title, ManhwaModel.cover_url))
        return [(mid, titulo, post_id_from_cover(capa)) for mid, titulo, capa in result.all()]


@app.post("/api/telegram/import")
async def import_from_telegram(request: TelegramImportRequest):
    """
    Importa manhwas de um canal do Telegram

    Requer configuração prévia das credenciais do Telegram no .env:
    - TELEGRAM_API_ID
    - TELEGRAM_API_HASH
    - TELEGRAM_PHONE

    Não usa a sessão do request (`get_db`): o banco é lido antes e gravado depois
    do scraping, cada um na sua conexão curta (ver `_persist_telegram_import`).
    """
    import_start = time.time()
    print("\n" + "=" * 60)
    print("📡 IMPORTAÇÃO DO TELEGRAM INICIADA")
    print(f"⏰ Horário: {datetime.now().strftime('%H:%M:%S')}")
    print(f"🔗 Link: {request.channel_link}")
    print(f"📌 Status padrão: {request.auto_status}")
    print(f"📨 A partir da mensagem: {request.from_message_id or 'início do tópico'}")
    if request.dry_run:
        print("🧪 SIMULAÇÃO — nada será gravado")
    print("=" * 60)

    try:
        print("\n🔌 Conectando ao Telegram...")
        scraper = await get_telegram_scraper()
        print("   ✅ Conexão estabelecida.")

        # Buscar títulos já existentes para ignorar no scraper e ganhar performance
        print("\n🔍 Buscando títulos já existentes no banco...")
        existing_titles, existing_links, existing_posts = await _buscar_titulos_existentes()
        print(f"   Títulos existentes: {len(existing_titles)}")
        overrides = load_overrides()
        print(f"   Correções por post: {len(overrides['titles'])} nomes, {len(overrides['ignore'])} ignorados")

        # Conectar e buscar um ou múltiplos manhwas a partir do tópico
        print("\n📥 Fazendo scraping do tópico do Telegram...")
        scrape_start = time.time()
        manhwa_data_list = await scraper.scrape_manhwa_topic(
            request.channel_link, existing_titles=existing_titles, existing_links=existing_links,
            # Posts ignorados entram como "já existe" pro scraper nem baixar capa/stats.
            existing_post_ids=existing_posts | set(overrides["ignore"]),
            min_id=request.from_message_id, dry_run=request.dry_run,
        )
        scrape_elapsed = time.time() - scrape_start
        print(f"   ⏱️  Scraping concluído em {scrape_elapsed:.1f}s")

        if not manhwa_data_list:
            print("⚠️  Nenhum dado encontrado no tópico.")
            print("=" * 60 + "\n")
            return {"success": False, "message": "Nenhum dado encontrado no tópico.", "imported": 0}

        # Transformar para lista se ele resolver retornar 1 item só (compatibilidade)
        if isinstance(manhwa_data_list, dict):
            manhwa_data_list = [manhwa_data_list]

        print(f"   📋 Manhwas encontrados no tópico: {len(manhwa_data_list)}")

        if request.dry_run:
            banco = await _ler_banco_para_simulacao()
            async with async_session_maker() as s:
                mortos = await _ler_mortos(s)
            return _resumo_simulacao(manhwa_data_list, existing_titles, existing_links, existing_posts, mortos=mortos,
                                     overrides=overrides, banco=banco)

        relatorio = {}
        imported, skipped = await _persist_telegram_import(manhwa_data_list, request.auto_status, overrides,
                                                           relatorio=relatorio)
        revinculados = relatorio.get("revinculados", [])

        total_elapsed = time.time() - import_start
        print(f"\n{'=' * 60}")
        print(f"✅ IMPORTAÇÃO CONCLUÍDA")
        print(f"   Encontrados: {len(manhwa_data_list)}")
        print(f"   Importados:  {imported}")
        print(f"   Ignorados:   {skipped}")
        print(f"   Tempo total: {total_elapsed:.1f}s")
        print(f"{'=' * 60}\n")

        return {
            "success": True,
            "imported": imported,
            "skipped": skipped,
            "total_found": len(manhwa_data_list),
            "relinked": revinculados,
            "message": f"Sincronização concluída! {imported} importados, {skipped} ignorados"
                       + (f", {len(revinculados)} com tópico novo (eram mortos)." if revinculados else ".")
        }

    except ImportError as e:
        print("❌ ERRO: Módulo telegram_scraper não encontrado.")
        log_error(e, context="ImportError na importação do Telegram (/api/telegram/import)")
        raise HTTPException(
            status_code=500,
            detail="Módulo telegram_scraper não encontrado. Instale as dependências: pip install telethon cryptg"
        )
    except ValueError as e:
        print(f"❌ ERRO de configuração: {str(e)}")
        log_error(e, context=f"Erro na importação do Telegram (/api/telegram/import) — link: {request.channel_link}")
        raise HTTPException(
            status_code=400,
            detail=f"Erro de configuração: {str(e)}"
        )
    except Exception as e:
        print(f"❌ ERRO na importação: {str(e)}")
        log_error(e, context=f"Erro na importação do Telegram (/api/telegram/import) — link: {request.channel_link}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao importar do Telegram: {str(e)}"
        )


@app.get("/api/telegram/topic-info")
async def telegram_topic_info(link: str, sample: int = 5):
    """Resumo só de leitura de um tópico de capítulos (contagem, datas, nomes e
    tamanhos dos .cbz). Serve pra comparar duas fontes do mesmo manhwa antes de
    trocar o `notes` — não baixa nem grava nada."""
    try:
        scraper = await get_telegram_scraper()
        return await scraper.topic_overview(link, sample=sample)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/telegram/ignorados")
def listar_ignorados():
    """Posts do índice que o import pula (`ignore` do telegram_overrides.json):
    repostagens e manhwas apagados. Usado pelo painel de controle."""
    ignore = load_overrides()["ignore"]
    return [{"post_id": pid, "motivo": motivo} for pid, motivo in sorted(ignore.items(), reverse=True)]


@app.delete("/api/telegram/ignorados/{post_id}")
async def restaurar_ignorado(post_id: int):
    """Tira o post do `ignore`: o próximo import volta a trazer o manhwa."""
    if not await asyncio.to_thread(remove_ignore, post_id):
        raise HTTPException(status_code=404, detail="Post não está na lista de ignorados")
    return {"success": True, "post_id": post_id}


# ---------------------------------------------------------------------------
# Saúde das fontes (ver saude.py): tópico morto, parado, hiato — para o painel
# ---------------------------------------------------------------------------

class SaudeVerificarRequest(BaseModel):
    usar_ia: bool = True
    ia_max: int = 30          # máximo de manhwas que a IA pesquisa nesta rodada
    ids: Optional[List[int]] = None  # None = todos os manhwas
    so_ia: bool = False       # pula o Telegram e usa o status da última verificação


@app.post("/api/saude/verificar", status_code=202)
async def saude_verificar(req: SaudeVerificarRequest):
    """Dispara a verificação de fontes em segundo plano. Acompanhe por GET /api/saude/status."""
    ia_max = max(0, min(req.ia_max, 500))
    if not saude.iniciar(async_session_maker, get_telegram_scraper, usar_ia=req.usar_ia, ia_max=ia_max, ids=req.ids,
                         so_ia=req.so_ia):
        return JSONResponse(status_code=409, content={"success": False, "message": "Já tem uma verificação rodando.",
                                                      "estado": saude.ESTADO})
    return {"success": True, "message": "Verificação iniciada.", "estado": saude.ESTADO}


@app.get("/api/saude/status")
def saude_status():
    return saude.ESTADO


@app.get("/api/saude")
async def saude_listar(db: AsyncSession = Depends(get_db)):
    """Saúde de cada manhwa + o motivo de atenção (None = tudo certo)."""
    linhas = {r.manhwa_id: r.to_dict() for r in (await db.execute(select(ManhwaSaude))).scalars()}
    trad = {r.manhwa_id: r.to_dict() for r in (await db.execute(select(ManhwaTraducao))).scalars()}
    res = await db.execute(select(ManhwaModel.id, ManhwaModel.andamento, ManhwaModel.notes))
    saida = []
    for mid, andamento, notes in res.all():
        info = linhas.get(mid) or {"manhwa_id": mid, "fonte_status": None}
        info["atencao"] = saude.motivo_atencao(linhas.get(mid), andamento, notes)
        t = trad.get(mid)
        if t:
            info["traducao"] = t
            # A tradução automática da Asura está cobrindo o buraco do Telegram: não é mais alerta.
            if info["atencao"] and t.get("asura_slug") and t.get("ultimo_status") in ("ok", "parcial"):
                info["atencao"] = None
        saida.append(info)
    return saida


@app.post("/api/saude/{manhwa_id}/ia")
async def saude_ia_um(manhwa_id: int):
    """Pesquisa na internet AGORA a situação de um manhwa (~30-90s) e aplica o rótulo."""
    import ia_situacao
    async with async_session_maker() as s:
        m = await s.get(ManhwaModel, manhwa_id)
        if m is None:
            raise HTTPException(status_code=404, detail="Manhwa não encontrado")
        row = await s.get(ManhwaSaude, manhwa_id)
        titulo, andamento = m.title, m.andamento
        ultimo = row.ultimo_post_at if row else None
    try:
        veredito = await asyncio.to_thread(ia_situacao.verificar, titulo, saude._utc(ultimo),
                                           datetime.now(timezone.utc))
    except ia_situacao.IaIndisponivel as e:
        return JSONResponse(status_code=503, content={"success": False, "message": str(e)})
    except RuntimeError as e:
        return JSONResponse(status_code=502, content={"success": False, "message": str(e)})
    novo = await saude.aplicar_veredito(async_session_maker, manhwa_id, titulo, andamento, veredito)
    return {"success": True, "veredito": veredito, "rotulo_novo": novo}


@app.get("/api/telegram/test")
def test_telegram_config():
    """Testa se as configurações do Telegram estão corretas"""
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        api_id = os.getenv('TELEGRAM_API_ID')
        api_hash = os.getenv('TELEGRAM_API_HASH')
        phone = os.getenv('TELEGRAM_PHONE')
        
        config_status = {
            "api_id": "✓ Configurado" if api_id else "✗ Não configurado",
            "api_hash": "✓ Configurado" if api_hash else "✗ Não configurado",
            "phone": "✓ Configurado" if phone else "✗ Não configurado",
        }
        
        all_configured = all([api_id, api_hash, phone])
        
        return {
            "configured": all_configured,
            "config": config_status,
            "message": "Todas as configurações OK!" if all_configured else "Configure as credenciais no arquivo .env"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
