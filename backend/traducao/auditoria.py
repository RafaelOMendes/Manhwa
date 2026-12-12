# -*- coding: utf-8 -*-
"""Auditoria dos capítulos já traduzidos (os do registro `.traducao_claude.json` de cada pasta).

Pra cada capítulo: baixa de novo o inglês da Asura (mesma tira, mesmos balões), junta as páginas
do nosso .cbz e a IA olha as páginas prontas com a ficha da obra (história, personagens, glossário):
lê o português de cada balão, confere com o inglês e aponta erro de tradução e de diagramação. Se
achou erro, o capítulo é remontado com as correções (passando pela verificação final de novo) e o
.cbz é trocado. A nota e os problemas ficam no registro ("auditoria") e o texto em `.traducao_textos.json`.

Uso (na pasta backend):  venv/Scripts/python -m traducao.auditoria [--obra "parte do nome"] [--refazer]
Retoma de onde parou (pula o que já tem "auditoria"). No fim religa a fila de tradução."""
import argparse
import json
import os
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

import ia_situacao  # noqa: E402
from . import checagens, memoria, pipeline, verificacao  # noqa: E402

RAIZ = os.environ.get("DOWNLOAD_DIR", "D:/Manhwas")
LOG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs", "auditoria.log")


def _log(msg: str):
    linha = f"{datetime.now():%d/%m %H:%M:%S} {msg}"
    print(linha, flush=True)
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(linha + "\n")
    except OSError:
        pass


def _tira_do_cbz(caminho: str):
    with zipfile.ZipFile(caminho) as z:
        nomes = sorted(n for n in z.namelist() if n[:3].isdigit() and n.lower().endswith(".jpg"))
        pags = [cv2.imdecode(np.frombuffer(z.read(n), np.uint8), cv2.IMREAD_COLOR) for n in nomes]
    return np.vstack(pags) if pags else None


def auditar_capitulo(titulo: str, pasta: str, nome: str, reg_arq: dict, tmp: str) -> dict:
    slug, n = reg_arq["slug"], float(reg_arq["cap"])
    prep = pipeline.preparar(slug, n, tmp, titulo)
    try:
        Q0 = np.load(prep["tira"], mmap_mode="r")
        Q1 = _tira_do_cbz(os.path.join(pasta, nome))
        if Q1 is None or Q1.shape != Q0.shape:
            return {"erro": f"o .cbz não bate com a tira da Asura ({None if Q1 is None else Q1.shape} x {Q0.shape})"}
        del Q0
        reg = pipeline.ler_registro(pasta)
        ctx = memoria.contexto(reg, "\n".join(f["en"] for f in prep["falas"]), memoria.ultimas_falas(pasta, n))
        v = verificacao.verificar(titulo, prep["num"], Q1, prep["blocos"], prep["falas"], tmp,
                                  contexto=ctx, transcrever=True)
        del Q1
        if not v:
            raise ia_situacao.IaIndisponivel("a verificação não respondeu")
        lidos = {b["id"]: b for b in v["baloes"]}
        itens = {}
        for f in prep["falas"]:
            b = lidos.get(int(f["id"]))
            if b and b["lido"].strip() and b["estilo"] != "x":
                itens[int(f["id"])] = (" ".join(b["lido"].split()).upper(), b["estilo"] or "n")
            else:
                itens[int(f["id"])] = ("", "x")
        problemas = [b for b in v["baloes"] if not b["ok"]]
        alertas = checagens.checar(prep["falas"], itens, reg.get("glossario"))
        aud = {"data": datetime.now(timezone.utc).isoformat(), "nota_traducao": v["nota_traducao"],
               "nota_diagramacao": v["nota_diagramacao"],
               "problemas": [{"id": b["id"], "tipo": b["tipo"], "problema": b["problema"]} for b in problemas][:40],
               "alertas": alertas[:20]}
        novos, feitas = verificacao.aplicar(itens, v)
        # alerta automático sem correção da IA (ex.: inglês sobrando): pede a versão certa na remontagem
        if feitas or any(b["tipo"] == "diagramacao" for b in problemas):
            aud["corrigidas"] = feitas[:40]
            info = {k: reg_arq[k] for k in ("motor", "modelo") if reg_arq.get(k)}
            info["metodo"] = (reg_arq.get("metodo") or "ocr") + "+auditoria"
            info["auditoria"] = aud
            info["contexto"] = ctx
            r = pipeline.finalizar(titulo, pasta, slug, prep, novos, info)
            aud.update(remontado=True, nota_final=r.get("nota_traducao"), nota_diag_final=r.get("nota_diagramacao"))
            # finalizar regravou o registro com "auditoria"; atualiza com o resultado final
            with pipeline._trava_registro:
                reg = pipeline.ler_registro(pasta)
                if nome in reg["arquivos"]:
                    reg["arquivos"][nome]["auditoria"] = aud
                    pipeline.gravar_registro(pasta, reg)
            prep = None  # finalizar já apagou a tira
        else:
            memoria.gravar_textos(pasta, prep["num"], prep["falas"], itens,
                                  {"data": aud["data"], "motor": reg_arq.get("motor"), "auditoria": aud})
            with pipeline._trava_registro:
                reg = pipeline.ler_registro(pasta)
                if nome in reg["arquivos"]:
                    reg["arquivos"][nome]["auditoria"] = aud
                    pipeline.gravar_registro(pasta, reg)
        return aud
    finally:
        if prep:
            try:
                os.remove(prep["tira"])
            except OSError:
                pass


def capitulos(filtro: str = "", refazer: bool = False):
    for nome_pasta in sorted(os.listdir(RAIZ)):
        pasta = os.path.join(RAIZ, nome_pasta)
        if not os.path.isfile(os.path.join(pasta, pipeline.REGISTRO)):
            continue
        if filtro and filtro.lower() not in nome_pasta.lower():
            continue
        reg = pipeline.ler_registro(pasta)
        arqs = sorted(((nm, a) for nm, a in reg["arquivos"].items()
                       if isinstance(a, dict) and a.get("slug") and os.path.exists(os.path.join(pasta, nm))
                       and (refazer or not a.get("auditoria"))), key=lambda x: float(x[1].get("cap") or 0))
        if arqs:
            yield nome_pasta, pasta, arqs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--obra", default="")
    ap.add_argument("--refazer", action="store_true")
    ap.add_argument("--sem-fila", action="store_true", help="não religa a fila de tradução no fim")
    a = ap.parse_args()
    obras = list(capitulos(a.obra, a.refazer))
    total = sum(len(x[2]) for x in obras)
    _log(f"auditoria: {total} capítulo(s) em {len(obras)} obra(s)")
    feitos = 0
    for titulo, pasta, arqs in obras:
        reg = pipeline.ler_registro(pasta)
        with pipeline._trava_registro:
            exemplos = (reg.get("exemplos") or [])[:60]
            if memoria.criar_ficha(titulo, reg, exemplos):
                pipeline.gravar_registro(pasta, reg)
        for nome, arq in arqs:
            while True:
                try:
                    with tempfile.TemporaryDirectory(prefix="manhwa_aud_") as tmp:
                        t0 = time.time()
                        aud = auditar_capitulo(titulo, pasta, nome, arq, tmp)
                    feitos += 1
                    if aud.get("erro"):
                        _log(f"[{feitos}/{total}] {titulo} {nome}: ⚠️ {aud['erro']}")
                    else:
                        _log(f"[{feitos}/{total}] {titulo} {nome}: tradução {aud.get('nota_traducao')} "
                             f"diagramação {aud.get('nota_diagramacao')} | {len(aud.get('problemas', []))} problema(s)"
                             + (f" → remontado, corrigidas {len(aud.get('corrigidas', []))}, nota final "
                                f"{aud.get('nota_final')}" if aud.get("remontado") else "")
                             + f" ({time.time() - t0:.0f}s)")
                    break
                except ia_situacao.IaIndisponivel as exc:
                    _log(f"IA indisponível ({str(exc)[:120]}); espero 15 min e tento de novo {nome}")
                    time.sleep(900)
                except Exception as exc:
                    feitos += 1
                    _log(f"[{feitos}/{total}] {titulo} {nome}: ERRO {type(exc).__name__}: {str(exc)[:200]}")
                    break
    _log("auditoria terminou")
    if not a.sem_fila:
        try:
            import urllib.request
            req = urllib.request.Request("http://127.0.0.1:8000/api/traducao/iniciar", data=b"{}", method="POST",
                                         headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=60).read()
            _log("fila de tradução religada")
        except Exception as exc:
            _log(f"não religou a fila ({exc})")


if __name__ == "__main__":
    sys.exit(main())
