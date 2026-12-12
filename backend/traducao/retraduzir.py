# -*- coding: utf-8 -*-
"""Botão "Retraduzir tudo" do painel: refaz TODOS os capítulos já traduzidos da Asura com o
sistema atual (detector novo, regras e aprovações da calibração, revisão e verificação).
Fila em arquivo (`calibracao/retraduzir.json`): sobrevive a reinício e continua de onde parou.
Capítulos que você aprovou na calibração ficam de fora (já estão do jeito que você quer)."""
import json
import os
import threading
import time
from datetime import datetime, timezone

from . import calibracao, pipeline

ARQ = os.path.join(calibracao.DIR, "retraduzir.json")
ESPERA_IA_MIN = 15
_thread = None
_parar = threading.Event()
ESTADO = {"rodando": False, "atual": None, "passo": None, "feitos": 0, "total": 0, "erros": [], "mensagem": None}


def _ler():
    try:
        with open(ARQ, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _gravar(d):
    os.makedirs(calibracao.DIR, exist_ok=True)
    with open(ARQ + ".tmp", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    os.replace(ARQ + ".tmp", ARQ)


def estado() -> dict:
    d = _ler() or {}
    return dict(ESTADO, faltam=len(d.get("fila") or []), obra=d.get("obra") or None)


def iniciar(obra: str = "") -> dict:
    """Monta a fila (todas as obras, ou só `obra`) e começa."""
    global _thread
    if _thread is not None and _thread.is_alive():
        raise RuntimeError("a retradução já está rodando")
    fila = []
    for o in calibracao.obras():
        if obra and o["obra"] != obra:
            continue
        for c in o["caps"]:
            if not c["aprovado"]:
                fila.append({"obra": o["obra"], "cap": c["cap"], "slug": c["slug"]})
    _gravar({"fila": fila, "obra": obra, "criado": datetime.now(timezone.utc).isoformat(), "rodando": True})
    ESTADO.update(feitos=0, total=len(fila), erros=[], mensagem=None)
    return _comecar()


def retomar() -> bool:
    d = _ler()
    if d and d.get("rodando") and d.get("fila"):
        ESTADO.update(total=len(d["fila"]), feitos=0)
        _comecar()
        return True
    return False


def parar():
    _parar.set()
    d = _ler()
    if d:
        d["rodando"] = False
        _gravar(d)


def _comecar() -> dict:
    global _thread
    _parar.clear()
    ESTADO["rodando"] = True
    _thread = threading.Thread(target=_rodar, daemon=True, name="retraduzir")
    _thread.start()
    return estado()


def _rodar():
    from ia_situacao import IaIndisponivel
    try:
        while not _parar.is_set():
            d = _ler()
            if not d or not d.get("fila"):
                ESTADO["mensagem"] = f"Retradução terminada: {ESTADO['feitos']} capítulos, {len(ESTADO['erros'])} erros."
                if d:
                    d["rodando"] = False
                    _gravar(d)
                return
            # pega os próximos da mesma obra juntos (o lote traduz em sequência, com contexto)
            obra, slug = d["fila"][0]["obra"], d["fila"][0]["slug"]
            caps = [x["cap"] for x in d["fila"] if x["obra"] == obra][:4]
            ESTADO["atual"] = f"{obra} — cap. {', '.join(f'{c:g}' for c in caps)}"
            pasta = os.path.join(calibracao.RAIZ, obra)

            def passo(t):
                ESTADO["passo"] = t

            def terminou(r):
                ESTADO["feitos"] += 1
                dd = _ler() or {"fila": []}
                dd["fila"] = [x for x in dd["fila"] if not (x["obra"] == obra and float(x["cap"]) == float(r["cap"]))]
                _gravar(dd)
            try:
                pipeline.traduzir_capitulos(obra, pasta, slug, caps, passo, terminou, lambda: not _parar.is_set())
            except IaIndisponivel as exc:
                ESTADO["passo"] = f"IA indisponível ({str(exc)[:100]}): tento de novo em {ESPERA_IA_MIN} min"
                if _parar.wait(ESPERA_IA_MIN * 60):
                    return
                continue
            except Exception as exc:
                ESTADO["erros"].append({"obra": obra, "caps": caps, "erro": str(exc)[:300]})
                dd = _ler() or {"fila": []}  # tira o primeiro pra não travar a fila nele
                dd["fila"] = [x for x in dd["fila"] if not (x["obra"] == obra and float(x["cap"]) == float(caps[0]))]
                _gravar(dd)
                time.sleep(5)
    finally:
        ESTADO.update(rodando=False, atual=None, passo=None)
