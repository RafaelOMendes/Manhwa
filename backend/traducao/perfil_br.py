# -*- coding: utf-8 -*-
"""Perfil de diagramação das scans BR: como a scan põe o texto no balão (quanto da largura
ocupa, altura da letra em relação ao balão, nº de linhas, espessura da letra, itálico).
Medido direto nas páginas dos capítulos BR do disco; usado pela nota de diagramação (compara
as nossas páginas com a scan) e pela diagramação (mira no mesmo preenchimento).

Gerar: `python -m traducao.perfil_br` → traducao/perfil_br.json"""
import json
import os
import zipfile
from typing import Dict, List, Optional

import cv2
import numpy as np

ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "perfil_br.json")
OBRAS = {"Nano Machine": "D:/Manhwas/Nano Machine",
         "Myst Might Mayhem": "D:/Manhwas/Deus do Caos Todo-Poderoso - Myst Might Mayhem",
         "Infinite Mage": "D:/Manhwas/Infinite Mage",
         "Damn Reincarnation": "D:/Manhwas/Damn Reincarnation",
         "Absolute Regression": "D:/Manhwas/Regressão Absoluta - Absolute Regression",
         "Return of the Mount Hua Sect": "D:/Manhwas/Return of The Mount Hua Sect",
         "Childhood Friend of the Zenith": "D:/Manhwas/Amigo de Infância da Zênite",
         "The Regressed Son of a Duke is an Assassin":
             "D:/Manhwas/The Regressed Son of a Duke is an Assassin - O Filho Regressado do Duque é um Assassino",
         "Star Embracing Swordmaster": "D:/Manhwas/Star Embracing Swordmaster - Mestre Espadachim Criado Pelas Estrelas",
         "Eleceed": "D:/Manhwas/Eleceed"}
CAMPOS = ("preench_l", "preench_a", "letra_rel", "linhas", "peso")
_perfil = None


def medir_texto(Q: np.ndarray, caixa, balao) -> Optional[dict]:
    """Medidas de um texto escuro num balão claro. `caixa` = (x0, y0, x1, y1) do texto,
    `balao` = (cx, cy, largura, altura) do balão. None se não dá pra medir."""
    x0, y0, x1, y1 = [int(v) for v in caixa]
    sub = Q[max(0, y0):y1 + 1, max(0, x0):x1 + 1]
    if sub.size == 0:
        return None
    tinta = (sub.max(axis=2) < 120).astype(np.uint8)
    n, _, st, _ = cv2.connectedComponentsWithStats(tinta, 8)
    alts = [st[k, 3] for k in range(1, n) if st[k, 3] > 5 and st[k, 4] > 12]
    if len(alts) < 4:
        return None
    med = float(np.median(alts))
    letras = [a for a in alts if 0.5 * med <= a <= 1.6 * med]
    letra = float(np.median(letras)) if letras else med
    dt = cv2.distanceTransform(tinta, cv2.DIST_L2, 3)
    traco = float(np.percentile(dt[tinta > 0], 90)) * 2 if tinta.any() else 0
    bw, bh = balao[2], balao[3]
    return {"preench_l": round((x1 - x0 + 1) / bw, 3), "preench_a": round((y1 - y0 + 1) / bh, 3),
            "letra_rel": round(letra / bw, 4), "linhas": round((y1 - y0 + 1) / (letra * 1.3), 2),
            "peso": round(traco / letra, 3)}


def medir_tira(Q: np.ndarray) -> List[dict]:
    from . import deteccao, diagramacao
    saida = []
    for b in deteccao.detectar_blocos(Q):
        x0, y0, x1, y1, escuro = b[:5]
        if escuro:
            continue
        c = diagramacao._centro_do_balao(Q, (x0, y0, x1, y1), False)
        if not c or c[2] < 120 or c[3] < 60:
            continue
        m = medir_texto(Q, (x0, y0, x1, y1), c)
        if m and 0.15 < m["preench_l"] <= 1.0 and 0.08 < m["preench_a"] <= 1.0:
            saida.append(m)
    return saida


def _resumo(medidas: List[dict]) -> dict:
    r = {"n": len(medidas)}
    for k in CAMPOS:
        v = np.array([m[k] for m in medidas])
        r[k] = {"p25": round(float(np.percentile(v, 25)), 3), "mediana": round(float(np.median(v)), 3),
                "p75": round(float(np.percentile(v, 75)), 3)}
    return r


def gerar(caps_por_obra: int = 6) -> dict:
    from . import pipeline, referencia
    perfil, todas = {}, []
    for obra, pasta in OBRAS.items():
        if not os.path.isdir(pasta):
            continue
        ia_feitos = set(pipeline.ler_registro(pasta)["arquivos"]) if os.path.exists(
            os.path.join(pasta, pipeline.REGISTRO)) else set()
        cbzs = sorted((f for f in os.listdir(pasta) if f.lower().endswith(".cbz") and f not in ia_feitos),
                      key=lambda f: pipeline.numero_capitulo(f) or 0)[-caps_por_obra:]
        medidas = []
        for f in cbzs:
            try:
                medidas += medir_tira(referencia._tira_do_cbz(os.path.join(pasta, f)))
            except (OSError, zipfile.BadZipFile, cv2.error) as exc:
                print("pulei", f, exc)
            print(f"{obra} / {f}: {len(medidas)} balões medidos", flush=True)
        if medidas:
            perfil[obra] = _resumo(medidas)
            todas += medidas
    perfil["geral"] = _resumo(todas)
    with open(ARQ, "w", encoding="utf-8") as fh:
        json.dump(perfil, fh, ensure_ascii=False, indent=1)
    return perfil


def perfil() -> Dict[str, dict]:
    global _perfil
    if _perfil is None:
        try:
            with open(ARQ, encoding="utf-8") as fh:
                _perfil = json.load(fh)
        except (OSError, ValueError):
            _perfil = {}
    return _perfil


def de(titulo: str = "") -> dict:
    """Perfil da obra (se a scan dela foi medida) ou o geral das scans BR."""
    p = perfil()
    t = (titulo or "").lower()
    for obra, v in p.items():
        if obra != "geral" and obra.lower() in t:
            return v
    return p.get("geral", {})


if __name__ == "__main__":  # noqa: E305
    print(json.dumps(gerar(), ensure_ascii=False, indent=1))
