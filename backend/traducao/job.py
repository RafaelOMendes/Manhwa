# -*- coding: utf-8 -*-
"""Job em segundo plano da tradução automática (roda depois do Sincronizar).

Quem entra: manhwa com download ativo e
- "forçar Asura" ligado, ou
- sem capítulo novo no Telegram há mais de `DIAS_SEM_CAP` dias (ou tópico morto/vazio).

Para cada um: acha a obra na Asura (busca + IA, guardado no banco), vê quais
capítulos a Asura tem além do último que está na pasta e traduz em ordem, até
`MAX_POR_RODADA` capítulos no total. O do Telegram tem preferência: se ele
postar depois, o Sincronizar troca (ver `pipeline.limpar_apos_telegram`)."""
import asyncio
import json
import os
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from typing import Callable, Optional

from sqlalchemy import select

import ia_situacao
from models import Manhwa as ManhwaModel, ManhwaSaude, ManhwaTraducao

from . import asura, ia, pipeline

DIAS_SEM_CAP = int(os.environ.get("TRADUCAO_DIAS_SEM_CAP", "30"))
MAX_POR_RODADA = int(os.environ.get("TRADUCAO_MAX_POR_RODADA", "60"))
MAX_POR_MANHWA = int(os.environ.get("TRADUCAO_MAX_POR_MANHWA", "15"))
# "Forçar Asura": a Asura é a única fonte, então anda mais rápido pra alcançar.
MAX_POR_MANHWA_FORCADO = int(os.environ.get("TRADUCAO_MAX_POR_MANHWA_FORCADO", "60"))
SLUG_REVALIDA_DIAS = 7
# Quantos manhwas traduzem ao mesmo tempo (cada um com o seu contexto da história).
PARALELO = int(os.environ.get("TRADUCAO_PARALELO", "2"))
# Limite de uso do Claude: de quantos em quantos minutos testa se liberou pra retomar.
RETOMA_MIN = float(os.environ.get("TRADUCAO_RETOMA_MIN", "15"))
# Pendência gravada em disco: sobrevive a reload do uvicorn / PC reiniciado.
ARQ_PENDENTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pendente.json")


def estado_vazio() -> dict:
    return {"rodando": False, "fase": None, "iniciado_em": None, "terminado_em": None,
            "manhwas": 0, "manhwa_atual": None, "capitulo_atual": None, "passo": None,
            "traduzidos": [], "erros": [], "pulados": [], "mensagem": None, "bloqueio": None,
            "retomar_em": None}


ESTADO = estado_vazio()
_tarefa: Optional[asyncio.Task] = None
_espera: Optional[asyncio.Task] = None


def _gravar_pendente(ids: Optional[list], motivo: str):
    try:
        with open(ARQ_PENDENTE, "w", encoding="utf-8") as f:
            json.dump({"ids": ids, "motivo": motivo, "em": datetime.now(timezone.utc).isoformat()}, f)
    except OSError:
        pass


def _ler_pendente() -> Optional[dict]:
    try:
        with open(ARQ_PENDENTE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _limpar_pendente():
    try:
        os.remove(ARQ_PENDENTE)
    except OSError:
        pass


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = s.replace("'", "").replace("’", "")
    return " ".join(re.findall(r"[a-z0-9]+", s))


def _utc(d):
    if d is None:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def elegivel(download: bool, forcar: bool, saude: Optional[dict], agora: datetime) -> bool:
    if not download:
        return False
    if forcar:
        return True
    if not saude:
        return False
    if saude.get("fonte_status") in ("morto", "vazio"):
        return True
    ultimo = _utc(saude.get("ultimo_post_at"))
    return bool(ultimo and (agora - ultimo) > timedelta(days=DIAS_SEM_CAP))


def limite_por_manhwa(forcar: bool) -> int:
    """Quantos capítulos de um manhwa traduzir por rodada."""
    return MAX_POR_MANHWA_FORCADO if forcar else MAX_POR_MANHWA


def resolver_slug(titulo: str) -> str:
    """Slug da obra na Asura ("" se não achou). Bloqueante."""
    partes = [titulo] + [p.strip() for p in titulo.split(" - ") if p.strip()]
    candidatos, vistos = [], set()
    for p in partes:
        try:
            res = asura.buscar(p)
        except Exception:
            res = []
        for c in res:
            if c["slug"] not in vistos:
                vistos.add(c["slug"])
                candidatos.append(c)
        for c in res:
            if _norm(c["nome"]) == _norm(p):
                return c["slug"]
    escolha = ia.escolher_slug(titulo, candidatos)
    if escolha["slug"] in vistos:
        return escolha["slug"]
    if escolha["nome_ingles"]:
        try:
            res = asura.buscar(escolha["nome_ingles"])
        except Exception:
            res = []
        for c in res:
            if _norm(c["nome"]) == _norm(escolha["nome_ingles"]):
                return c["slug"]
    return ""


def iniciar(session_maker, download_dir_de: Callable[[str], str], ids: Optional[list] = None) -> bool:
    global _tarefa, ESTADO
    if _tarefa is not None and not _tarefa.done():
        return False
    if _espera is not None and not _espera.done() and _espera is not asyncio.current_task():
        _espera.cancel()  # iniciado à mão enquanto esperava o limite
    _gravar_pendente(ids, "rodando")
    ESTADO = estado_vazio()
    ESTADO.update(rodando=True, fase="preparando", iniciado_em=datetime.now(timezone.utc).isoformat())
    _tarefa = asyncio.create_task(_executar(session_maker, download_dir_de, ids))
    return True


MSG_PARADO = "Parada à mão (POST /api/traducao/parar)."


def trocar_motor(m: str, session_maker, download_dir_de) -> str:
    """Painel: "claude" pra terminar mais rápido ou "auto" (Gemini grátis). Se a fila estava
    esperando o limite do Gemini, volta na hora com o Claude."""
    m = ia.escolher_motor(m)
    ESTADO["motor"] = m
    if m == "claude" and not (_tarefa is not None and not _tarefa.done()) and \
            (ESTADO.get("fase") == "aguardando_limite" or _ler_pendente()):
        iniciar(session_maker, download_dir_de)
    return m


def parar() -> bool:
    """Para a fila (termina o lote que já está no Claude e não pega outro) e desliga a
    retomada automática. Volta com /api/traducao/iniciar ou no próximo Sincronizar."""
    _limpar_pendente()
    esperando = _espera is not None and not _espera.done()
    if esperando:
        _espera.cancel()
        ESTADO.update(fase="concluido", retomar_em=None, mensagem=MSG_PARADO)
    if rodando():
        ESTADO["bloqueio"] = MSG_PARADO  # pode_seguir() vira False
        return True
    return esperando


def rodando() -> bool:
    return _tarefa is not None and not _tarefa.done()


async def esperar():
    if _tarefa is not None:
        await _tarefa


async def _gravar(session_maker, mid: int, **campos):
    async with session_maker() as s:
        row = await s.get(ManhwaTraducao, mid)
        if row is None:
            row = ManhwaTraducao(manhwa_id=mid, forcar_asura=False)
            s.add(row)
        for k, v in campos.items():
            setattr(row, k, v)
        row.atualizado_at = datetime.now(timezone.utc)
        await s.commit()


async def _executar(session_maker, download_dir_de, ids):
    try:
        await _rodar(session_maker, download_dir_de, ids)
        ESTADO["mensagem"] = (f"{len(ESTADO['traduzidos'])} capítulos traduzidos, "
                              f"{len(ESTADO['erros'])} erros, {len(ESTADO['pulados'])} sem fonte na Asura.")
        if ESTADO["bloqueio"]:
            ESTADO["mensagem"] += " Parou: " + ESTADO["bloqueio"]
    except Exception as exc:
        from error_logger import log_error
        log_error(exc, context="Tradução automática (traducao.job)")
        ESTADO["mensagem"] = f"Falhou: {exc}"
    finally:
        ESTADO.update(rodando=False, fase="concluido", manhwa_atual=None, capitulo_atual=None, passo=None,
                      terminado_em=datetime.now(timezone.utc).isoformat())
        if "limite" in (ESTADO["bloqueio"] or "").lower():  # Claude, Gemini ou GPT: retoma sozinha
            _gravar_pendente(ids, "limite")
            agendar_retomada(session_maker, download_dir_de, ids)
        else:
            _limpar_pendente()


def agendar_retomada(session_maker, download_dir_de, ids, primeira_espera_min: Optional[float] = None):
    """Espera o limite de uso do Claude liberar (testando a cada `RETOMA_MIN`) e
    reinicia a fila — ela continua de onde parou, porque só pega os capítulos que
    ainda não estão na pasta."""
    global _espera
    if _espera is not None and not _espera.done():
        return
    _espera = asyncio.create_task(_esperar_e_retomar(session_maker, download_dir_de, ids, primeira_espera_min))


async def _esperar_e_retomar(session_maker, download_dir_de, ids, primeira_espera_min):
    espera = RETOMA_MIN if primeira_espera_min is None else primeira_espera_min
    while True:
        ESTADO.update(fase="aguardando_limite",
                      retomar_em=(datetime.now(timezone.utc) + timedelta(minutes=espera)).isoformat())
        await asyncio.sleep(espera * 60)
        espera = RETOMA_MIN
        if rodando():
            return
        livre = await asyncio.to_thread(ia.sondar_limite)
        if livre:
            print("🈯 Limite do Claude liberou: retomando a tradução de onde parou.")
            ESTADO["retomar_em"] = None
            iniciar(session_maker, download_dir_de, ids)
            return


def retomar_pendente(session_maker, download_dir_de) -> bool:
    """No startup: se a tradução foi interrompida (reload/PC reiniciado) ou parou no
    limite de uso, volta sozinha (testando o limite antes)."""
    p = _ler_pendente()
    if not p:
        return False
    ESTADO.update(mensagem="Retomando a tradução interrompida.", bloqueio=None)
    agendar_retomada(session_maker, download_dir_de, p.get("ids"), primeira_espera_min=0.5)
    return True


async def _rodar(session_maker, download_dir_de, ids):
    agora = datetime.now(timezone.utc)
    async with session_maker() as s:
        q = select(ManhwaModel.id, ManhwaModel.title, ManhwaModel.download, ManhwaModel.status)
        if ids:
            q = q.where(ManhwaModel.id.in_(ids))
        manhwas = [dict(r._mapping) for r in (await s.execute(q)).all()]
        saude = {r.manhwa_id: {"fonte_status": r.fonte_status, "ultimo_post_at": r.ultimo_post_at}
                 for r in (await s.execute(select(ManhwaSaude))).scalars()}
        trad = {r.manhwa_id: r.to_dict() for r in (await s.execute(select(ManhwaTraducao))).scalars()}
    alvos = [m for m in manhwas
             if elegivel(m["download"], (trad.get(m["id"]) or {}).get("forcar_asura", False), saude.get(m["id"]), agora)]
    ESTADO.update(fase="traduzindo", manhwas=len(alvos))
    if not alvos:
        return
    if ia.motor() == "api":
        pass  # Gemini/GPT: chave conferida no primeiro pedido
    elif not ia_situacao.cli_disponivel():
        ESTADO["bloqueio"] = "Claude Code CLI não encontrado (defina CLAUDE_CLI_PATH)."
        return
    elif await asyncio.to_thread(ia_situacao.esta_logado) is False:
        ESTADO["bloqueio"] = ia_situacao.MSG_LOGIN
        return
    cota = {"total": 0}
    ativos = {}

    def mostrar():
        ESTADO["manhwa_atual"] = " | ".join(ativos) or None
        ESTADO["passo"] = " | ".join(f"{t[:25]}: {p}" for t, p in ativos.items()) or None

    def pode_seguir():
        return cota["total"] < MAX_POR_RODADA and not ESTADO["bloqueio"]

    sem = asyncio.Semaphore(PARALELO)

    async def um(m):
        async with sem:
            if not pode_seguir():
                return
            ativos[m["title"]] = "procurando na Asura"
            mostrar()
            try:
                await _um_manhwa(session_maker, download_dir_de, m, trad.get(m["id"]) or {}, agora, cota,
                                 pode_seguir, lambda t: (ativos.__setitem__(m["title"], t), mostrar()))
            finally:
                ativos.pop(m["title"], None)
                mostrar()

    await asyncio.gather(*(um(m) for m in alvos))


async def _um_manhwa(session_maker, download_dir_de, m, info, agora, cota, pode_seguir, passo):
    mid, titulo = m["id"], m["title"]
    slug = info.get("asura_slug")
    checado = info.get("slug_checado_at")
    checado = _utc(datetime.fromisoformat(checado)) if checado else None
    try:
        if slug is None or (slug == "" and (not checado or agora - checado > timedelta(days=SLUG_REVALIDA_DIAS))):
            try:
                slug = await asyncio.to_thread(resolver_slug, titulo)
            except RuntimeError as exc:
                geral = ia_situacao._erro_geral(str(exc))
                if geral:
                    raise geral
                raise
            await _gravar(session_maker, mid, asura_slug=slug, slug_checado_at=datetime.now(timezone.utc))
        if not slug:
            ESTADO["pulados"].append({"id": mid, "title": titulo, "motivo": "não está na Asura"})
            await _gravar(session_maker, mid, ultimo_status="sem_asura", ultimo_msg="Obra não encontrada na Asura")
            return
        caps_asura = await asyncio.to_thread(asura.capitulos, slug)
    except ia_situacao.IaIndisponivel as exc:
        ESTADO["bloqueio"] = str(exc)
        return
    except Exception as exc:
        ESTADO["erros"].append({"id": mid, "title": titulo, "erro": f"Asura: {exc}"[:300]})
        return
    pasta = download_dir_de(titulo)
    locais = pipeline.capitulos_locais(pasta)
    maior = max(locais) if locais else 0
    faltam = [c for c in caps_asura if c > maior and float(c).is_integer()]
    faltam = faltam[:min(limite_por_manhwa(bool(info.get("forcar_asura"))), max(0, MAX_POR_RODADA - cota["total"]))]
    feitos = []

    def terminou(r):
        cota["total"] += 1
        feitos.append(r)
        ESTADO["traduzidos"].append({"id": mid, "title": titulo, "cap": r["cap"], "arquivo": r["arquivo"],
                                     "falas": r["falas"], "nota_diagramacao": r.get("nota_diagramacao"),
                                     "graves": r.get("graves")})
    if faltam:
        try:
            await asyncio.to_thread(pipeline.traduzir_capitulos, titulo, pasta, slug, faltam, passo,
                                    terminou, pode_seguir)
        except ia_situacao.IaIndisponivel as exc:
            ESTADO["bloqueio"] = str(exc)
        except Exception as exc:
            geral = ia_situacao._erro_geral(str(exc))
            if geral:
                ESTADO["bloqueio"] = str(geral)
            else:  # não pula capítulo: tenta de novo na próxima rodada
                ESTADO["erros"].append({"id": mid, "title": titulo, "cap": faltam[len(feitos)] if len(feitos) < len(faltam) else None,
                                        "erro": str(exc)[:300]})
        msg = f"{len(feitos)} de {len(faltam)} capítulo(s) novo(s) traduzido(s) da Asura"
    else:
        msg = f"Em dia com a Asura (último lá: {int(max(caps_asura)) if caps_asura else '—'})"
    await _gravar(session_maker, mid, ultimo_status="ok" if len(feitos) == len(faltam) else "parcial",
                  ultimo_msg=msg)
