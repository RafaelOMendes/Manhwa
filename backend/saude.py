# -*- coding: utf-8 -*-
"""Verificação de fontes: o tópico ainda existe? Parou de postar? Está em hiato?

Roda em segundo plano (POST /api/saude/verificar) porque leva tempo: a checagem
do Telegram é ~1 requisição/s (≈30 min para ~1800 manhwas) e a IA leva ~30-90s
por manhwa. Três fases:

1. **Fonte** — para cada manhwa com link, `fontes.py` checa o tópico (1 requisição):
   `ok`, `parado` (último capítulo há mais de `DIAS_PARADO` dias), `morto`
   (tópico/canal apagado, link inválido, sem acesso), `vazio`. Erro temporário
   (rede, flood) não muda nada do que já se sabia.
2. **Rótulo automático** — tópico voltou a postar e o rótulo era `hiato` → volta
   para `andamento`. Sem IA.
3. **IA** — para os `parado` cujo rótulo ainda é `andamento`/`hiato`, pergunta à
   IA com busca na web (`ia_situacao.py`) e, com confiança média ou alta, troca o
   rótulo (`andamento` do manhwa) para hiato / finalizado / cancelado /
   andamento. Limite de `ia_max` por rodada; quem acompanho vem primeiro.

O que é "ponto de atenção" sai de `motivo_atencao()`, calculado na leitura —
não fica gravado. Um tópico `morto` ou `vazio` fica em atenção até o import do Telegram
achar um post novo do mesmo manhwa (ver `_persist_telegram_import` em main.py).
"""
import asyncio
import json
import os
import time
from datetime import datetime, timedelta, timezone
from typing import Callable, Optional

from sqlalchemy import select, update

import ia_situacao
from fontes import criar_fontes, detectar_tipo, escolher_fonte
from models import Manhwa as ManhwaModel, ManhwaSaude

DIAS_PARADO = int(os.environ.get("SAUDE_DIAS_PARADO", "14"))
# Veredito da IA vale por este tempo; depois, se continuar parado, pergunta de novo.
IA_VALIDADE_DIAS = int(os.environ.get("SAUDE_IA_VALIDADE_DIAS", "30"))
IA_PARALELO = int(os.environ.get("SAUDE_IA_PARALELO", "2"))
CHECAGEM_PARALELO = int(os.environ.get("REVIEW_PARALLELISM", "4"))
LOTE_GRAVACAO = 50

ROTULOS = ("andamento", "hiato", "finalizado", "cancelado")
ROTULOS_ENCERRADOS = ("finalizado", "cancelado")


def _utc(d: Optional[datetime]) -> Optional[datetime]:
    if d is None:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def classificar(checagem: dict, agora: datetime) -> Optional[str]:
    """Status da fonte a partir do resultado de `checar()`; None = erro temporário
    (mantém o que já se sabia)."""
    status = checagem.get("status")
    if status in ("morto", "vazio"):
        return status
    if status != "ok":
        return None
    ultimo = _utc(checagem.get("ultimo_post_at"))
    if ultimo and (agora - ultimo) > timedelta(days=DIAS_PARADO):
        return "parado"
    return "ok"


def precisa_ia(fonte_status: str, andamento: str, ia_checado_at: Optional[datetime], agora: datetime) -> bool:
    if fonte_status != "parado" or (andamento or "andamento") in ROTULOS_ENCERRADOS:
        return False
    ia_checado_at = _utc(ia_checado_at)
    return ia_checado_at is None or (agora - ia_checado_at) > timedelta(days=IA_VALIDADE_DIAS)


def rotulo_pela_ia(andamento: str, veredito: dict) -> Optional[str]:
    """Rótulo novo que o veredito justifica, ou None (fica como está)."""
    situacao = veredito.get("situacao")
    if situacao not in ROTULOS or veredito.get("confianca") not in ("alta", "media"):
        return None
    return situacao if situacao != (andamento or "andamento") else None


def motivo_atencao(saude: Optional[dict], andamento: Optional[str], notes: Optional[str]) -> Optional[str]:
    """Texto do ponto de atenção do manhwa no painel, ou None se está tudo certo."""
    if not (notes or "").strip():
        return "Sem fonte cadastrada"
    if not saude:
        return None
    st = saude.get("fonte_status")
    if st == "nao_suportada":
        return None
    if st == "morto":
        return "Tópico do Telegram não existe mais — aguardando um novo no import"
    if st == "vazio":
        return "Tópico sem nenhuma mensagem (apagado?) — aguardando um novo no import"
    if st != "parado" or (andamento or "andamento") in ROTULOS_ENCERRADOS:
        return None
    ultimo = _utc(datetime.fromisoformat(saude["ultimo_post_at"])) if saude.get("ultimo_post_at") else None
    dias = f" há {(datetime.now(timezone.utc) - ultimo).days} dias" if ultimo else ""
    situacao, confianca = saude.get("ia_situacao"), saude.get("ia_confianca")
    if not situacao:
        return f"Sem capítulo novo{dias} — falta verificar na internet"
    if situacao == "hiato" and confianca in ("alta", "media"):
        return None  # rótulo já diz "hiato"
    if situacao == "andamento" and confianca in ("alta", "media"):
        return f"Sem capítulo novo{dias}, mas a obra segue saindo — a tradução parou?"
    return f"Sem capítulo novo{dias} — a IA não teve certeza da situação"


# ---------------------------------------------------------------------------
# Job em segundo plano
# ---------------------------------------------------------------------------

def estado_vazio() -> dict:
    return {
        "rodando": False, "fase": None, "iniciado_em": None, "terminado_em": None,
        "checados": 0, "total": 0, "ia_feitos": 0, "ia_total": 0,
        "contagem": {}, "rotulos_alterados": [], "erros_ia": [], "mensagem": None,
        "parametros": None,
        "ia_ok": 0, "ia_falhas": 0,
        # IA fora do ar pra todo mundo (deslogado, limite): a rodada parou aqui
        "ia_bloqueio": None,
    }


ESTADO = estado_vazio()
_tarefa: Optional[asyncio.Task] = None


def iniciar(session_maker, get_scraper, usar_ia: bool = True, ia_max: int = 30,
            ids: Optional[list] = None, verificador_ia: Callable = None, so_ia: bool = False) -> bool:
    """Dispara a verificação em segundo plano. False se já tem uma rodando.

    `so_ia`: pula a checagem do Telegram e usa o status gravado na última
    verificação (útil depois de logar de novo no Claude Code)."""
    global _tarefa, ESTADO
    if _tarefa is not None and not _tarefa.done():
        return False
    ESTADO = estado_vazio()
    ESTADO.update(rodando=True, fase="preparando", iniciado_em=datetime.now(timezone.utc).isoformat(),
                  parametros={"usar_ia": usar_ia, "ia_max": ia_max, "ids": ids, "so_ia": so_ia})
    _tarefa = asyncio.create_task(
        executar(session_maker, get_scraper, usar_ia or so_ia, ia_max, ids,
                 verificador_ia or ia_situacao.verificar, so_ia))
    return True


async def esperar():
    """Só para testes: aguarda a tarefa em andamento."""
    if _tarefa is not None:
        await _tarefa


async def _gravar(session_maker, linhas: dict, rotulos: dict):
    """Upsert das linhas de saúde + troca de rótulo (`andamento`) numa sessão nova.
    Só a coluna `andamento` do manhwa muda — nada de PUT da linha inteira."""
    if not linhas and not rotulos:
        return
    for tentativa in (1, 2):
        async with session_maker() as s:
            try:
                existentes = {}
                if linhas:
                    res = await s.execute(select(ManhwaSaude).where(ManhwaSaude.manhwa_id.in_(list(linhas))))
                    existentes = {r.manhwa_id: r for r in res.scalars()}
                for mid, campos in linhas.items():
                    row = existentes.get(mid)
                    if row is None:
                        row = ManhwaSaude(manhwa_id=mid)
                        s.add(row)
                    for k, v in campos.items():
                        setattr(row, k, v)
                for mid, rotulo in rotulos.items():
                    await s.execute(update(ManhwaModel).where(ManhwaModel.id == mid).values(andamento=rotulo))
                await s.commit()
                return
            except Exception:
                await s.rollback()
                if tentativa == 2:
                    raise


async def executar(session_maker, get_scraper, usar_ia, ia_max, ids, verificador_ia, so_ia=False):
    inicio = time.time()
    try:
        await _executar(session_maker, get_scraper, usar_ia, ia_max, ids, verificador_ia, so_ia)
        c = ESTADO["contagem"]
        partes = []
        if not so_ia:
            partes.append(
                f"{ESTADO['checados']} fontes checadas em {round(time.time() - inicio)}s: "
                f"{c.get('ok', 0)} ok, {c.get('parado', 0)} paradas, {c.get('morto', 0)} mortas, "
                f"{c.get('vazio', 0)} vazias, {c.get('erro', 0)} com erro temporário.")
        if usar_ia:
            ia = f"IA: {ESTADO['ia_ok']} pesquisados"
            if ESTADO["ia_falhas"]:
                ia += f", {ESTADO['ia_falhas']} falharam"
            ia += f", {len([r for r in ESTADO['rotulos_alterados'] if r['por'].startswith('IA')])} rótulos trocados."
            if ESTADO["ia_bloqueio"]:
                ia += " A IA parou: " + ESTADO["ia_bloqueio"]
            partes.append(ia)
        ESTADO["mensagem"] = " ".join(partes)
    except Exception as exc:
        from error_logger import log_error
        log_error(exc, context="Verificação de fontes (saude.executar)")
        ESTADO["mensagem"] = f"Falhou: {exc}"
    finally:
        ESTADO.update(rodando=False, fase="concluido", terminado_em=datetime.now(timezone.utc).isoformat())


async def _executar(session_maker, get_scraper, usar_ia, ia_max, ids, verificador_ia, so_ia=False):
    agora = datetime.now(timezone.utc)
    async with session_maker() as s:
        q = select(ManhwaModel.id, ManhwaModel.title, ManhwaModel.notes, ManhwaModel.andamento,
                   ManhwaModel.status, ManhwaModel.download).order_by(ManhwaModel.id)
        if ids:
            q = q.where(ManhwaModel.id.in_(ids))
        manhwas = [dict(r._mapping) for r in (await s.execute(q)).all()]
        anteriores = {r.manhwa_id: r for r in (await s.execute(select(ManhwaSaude))).scalars()}
        anteriores = {k: {c: getattr(v, c) for c in ("fonte_status", "ultimo_post_at", "ia_checado_at",
                                                      "ia_situacao")} for k, v in anteriores.items()}

    fontes = criar_fontes(get_scraper)
    ESTADO.update(fase="checando fontes", total=len(manhwas))
    contagem = ESTADO["contagem"]
    sem = asyncio.Semaphore(CHECAGEM_PARALELO)
    pendentes, rotulos_pend = {}, {}
    resultado = {}  # id -> fonte_status final (pra fase da IA)
    lock = asyncio.Lock()

    async def checar_um(m):
        mid, link = m["id"], (m["notes"] or "").strip()
        ant = anteriores.get(mid) or {}
        campos = {"fonte_tipo": detectar_tipo(link), "checado_at": datetime.now(timezone.utc)}
        fonte = escolher_fonte(fontes, link)
        if not link:
            campos.update(fonte_status="sem_fonte", erro_tipo=None, erro_msg=None)
            st = "sem_fonte"
        elif fonte is None:
            campos.update(fonte_status="nao_suportada", erro_tipo=None, erro_msg=None)
            st = "nao_suportada"
        else:
            async with sem:
                chk = await fonte.checar(link)
            st = classificar(chk, agora)
            campos.update(erro_tipo=chk.get("error_type"), erro_msg=chk.get("error_message"),
                          total_mensagens=chk.get("total"))
            if st is None:  # erro temporário: mantém o status anterior
                st = ant.get("fonte_status") or "pendente"
                contagem["erro"] = contagem.get("erro", 0) + 1
            else:
                campos["fonte_status"] = st
                if chk.get("ultimo_post_at"):
                    campos["ultimo_post_at"] = _utc(chk["ultimo_post_at"])
        if st == "ok" and (m["andamento"] or "andamento") == "hiato":
            rotulos_pend[mid] = "andamento"  # voltou a postar
            ESTADO["rotulos_alterados"].append({"id": mid, "title": m["title"], "de": "hiato",
                                                "para": "andamento", "por": "voltou a postar"})
            m["andamento"] = "andamento"
        if st == "ok":  # veredito antigo não vale mais
            campos.update(ia_situacao=None, ia_confianca=None, ia_resumo=None, ia_fontes=None, ia_checado_at=None)
        contagem[st] = contagem.get(st, 0) + 1
        resultado[mid] = st
        async with lock:
            pendentes[mid] = campos
            ESTADO["checados"] += 1
            if len(pendentes) >= LOTE_GRAVACAO:
                lote, rot = dict(pendentes), dict(rotulos_pend)
                pendentes.clear()
                rotulos_pend.clear()
                await _gravar(session_maker, lote, rot)

    if so_ia:
        resultado = {mid: a.get("fonte_status") for mid, a in anteriores.items()}
    else:
        await asyncio.gather(*(checar_um(m) for m in manhwas))
        await _gravar(session_maker, dict(pendentes), dict(rotulos_pend))

    if not usar_ia or ia_max <= 0:
        return
    if verificador_ia is ia_situacao.verificar:
        # Checagem prévia barata: deslogado = nem tenta (antes, 30 falhas iguais).
        if not ia_situacao.cli_disponivel():
            ESTADO["ia_bloqueio"] = "Claude Code CLI não encontrado (defina CLAUDE_CLI_PATH)."
            return
        if await asyncio.to_thread(ia_situacao.esta_logado) is False:
            ESTADO["ia_bloqueio"] = ia_situacao.MSG_LOGIN
            return

    candidatos = [m for m in manhwas
                  if precisa_ia(resultado.get(m["id"]), m["andamento"],
                                (anteriores.get(m["id"]) or {}).get("ia_checado_at"), agora)]
    # Quem acompanho primeiro; depois os que pararam mais recentemente.
    ultimo_de = {}
    async with session_maker() as s:
        if candidatos:
            res = await s.execute(select(ManhwaSaude.manhwa_id, ManhwaSaude.ultimo_post_at)
                                  .where(ManhwaSaude.manhwa_id.in_([m["id"] for m in candidatos])))
            ultimo_de = {mid: _utc(d) for mid, d in res.all()}
    candidatos.sort(key=lambda m: (not (m["status"] == "reading" or m["download"]),
                                   -(ultimo_de.get(m["id"]) or datetime.min.replace(tzinfo=timezone.utc)).timestamp()))
    candidatos = candidatos[:ia_max]
    ESTADO.update(fase="verificando na internet (IA)", ia_total=len(candidatos))
    sem_ia = asyncio.Semaphore(IA_PARALELO)

    async def ia_um(m):
        async with sem_ia:
            if ESTADO["ia_bloqueio"]:  # alguém já viu que a IA está fora: não tenta mais
                return
            try:
                veredito = await asyncio.to_thread(verificador_ia, m["title"], ultimo_de.get(m["id"]), agora)
            except ia_situacao.IaIndisponivel as exc:
                ESTADO["ia_bloqueio"] = str(exc)
                return
            except Exception as exc:
                ESTADO["ia_falhas"] += 1
                ESTADO["erros_ia"].append({"id": m["id"], "title": m["title"], "erro": str(exc)[:300]})
                return
            finally:
                ESTADO["ia_feitos"] += 1
        ESTADO["ia_ok"] += 1
        await aplicar_veredito(session_maker, m["id"], m["title"], m["andamento"], veredito)

    await asyncio.gather(*(ia_um(m) for m in candidatos))


async def aplicar_veredito(session_maker, mid: int, title: str, andamento: str, veredito: dict) -> Optional[str]:
    """Grava o veredito da IA e troca o rótulo se ele justificar. Devolve o rótulo novo (ou None)."""
    novo = rotulo_pela_ia(andamento, veredito)
    campos = {
        "ia_situacao": veredito["situacao"], "ia_confianca": veredito["confianca"],
        "ia_resumo": veredito.get("resumo"), "ia_fontes": json.dumps(veredito.get("fontes") or []),
        "ia_checado_at": datetime.now(timezone.utc),
    }
    await _gravar(session_maker, {mid: campos}, {mid: novo} if novo else {})
    if novo:
        ESTADO["rotulos_alterados"].append({"id": mid, "title": title, "de": andamento or "andamento",
                                            "para": novo, "por": f"IA ({veredito['confianca']})"})
    return novo
