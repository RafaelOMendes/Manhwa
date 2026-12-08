# -*- coding: utf-8 -*-
"""Exemplos de estilo tirados da própria scan brasileira da obra.

Para capítulos anteriores que existem nas duas versões (inglês da Asura e .cbz
da scan BR baixado do Telegram), acha o mesmo balão nas duas tiras pela arte em
volta, lê o inglês e o português com o modelo de visão local e guarda os pares
em `.traducao_exemplos.json` na pasta do manhwa. A tradução local recebe esses
pares como exemplo de como a scan traduz (tom, gírias, nomes, termos).
"""
import io
import json
import os
import re
import zipfile
from typing import Dict, List, Optional

import cv2
import numpy as np
from PIL import Image

from . import asura, deteccao, ia_local

ARQUIVO = ".traducao_exemplos.json"

SCHEMA_PT = {
    "type": "object",
    "properties": {"texto": {"type": "string"}},
    "required": ["texto"],
}
PROMPT_PT = """Crop of a speech bubble from a Brazilian Portuguese webtoon translation.
Transcribe EXACTLY the Portuguese text you can see (keep accents, CAPS, "...", "?!"), joining lines with spaces.
If there is no readable text, answer texto "". Never invent text. Answer only the JSON."""


def _ler_registro(pasta: str) -> Dict[str, list]:
    try:
        with open(os.path.join(pasta, ARQUIVO), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _gravar_registro(pasta: str, reg: Dict[str, list]):
    with open(os.path.join(pasta, ARQUIVO), "w", encoding="utf-8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=1)


def _tira_cbz(caminho: str, largura: int) -> np.ndarray:
    pags = []
    with zipfile.ZipFile(caminho) as z:
        for n in sorted(z.namelist()):
            if n.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                im = cv2.cvtColor(np.array(Image.open(io.BytesIO(z.read(n))).convert("RGB")), cv2.COLOR_RGB2BGR)
                pags.append(cv2.resize(im, (largura, max(1, int(im.shape[0] * largura / im.shape[1]))),
                                       interpolation=cv2.INTER_AREA))
    return np.vstack(pags)


def _achar(Q: np.ndarray, S: np.ndarray, sg: np.ndarray, bloco: list, f: float = 0.25) -> Optional[int]:
    """Deslocamento vertical (S - Q) do trecho em volta do bloco, ou None."""
    x0, y0, x1, y1 = bloco[:4]
    a, b = max(0, y0 - 350), min(Q.shape[0], y1 + 350)
    q = cv2.cvtColor(cv2.resize(Q[a:b], None, fx=f, fy=f), cv2.COLOR_BGR2GRAY)
    if q.shape[0] >= sg.shape[0] or q.std() < 8:
        return None
    res = cv2.matchTemplate(sg, q, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(res)
    if mx < 0.6:
        return None
    return int(loc[1] / f) - a


def _ler_pt(S: np.ndarray, bloco: list, dy: int) -> str:
    x0, y0, x1, y1 = bloco[:4]
    H, W = S.shape[:2]
    m = 45
    c = S[max(0, y0 + dy - m):min(H, y1 + dy + m), max(0, x0 - m):min(W, x1 + m)]
    if c.size == 0:
        return ""
    if c.shape[1] < 260:
        s = 260 / c.shape[1]
        c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    png = cv2.imencode(".png", c)[1].tobytes()
    try:
        out = ia_local._json(ia_local._chat(ia_local.VISAO, PROMPT_PT, png, SCHEMA_PT, 0.0,
                                            timeout=400, max_tokens=1024))
    except Exception:
        return ""
    return " ".join(str(out.get("texto") or "").split())


def extrair_pares(slug: str, cap: float, scan_cbz: str, progresso=None) -> List[dict]:
    """[{en, pt}] dos balões do capítulo achados nas duas versões."""
    imgs = []
    for u in asura.paginas(slug, cap):
        im = Image.open(io.BytesIO(asura.baixar_imagem(u))).convert("RGB")
        imgs.append(cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR))
    Q, _ = deteccao.montar_tira(imgs)
    blocos = deteccao.detectar_blocos(Q)
    S = _tira_cbz(scan_cbz, Q.shape[1])
    sg = cv2.cvtColor(cv2.resize(S, None, fx=0.25, fy=0.25), cv2.COLOR_BGR2GRAY)
    falas = ia_local.ler_falas(Q, blocos, progresso=progresso)
    pares = []
    for i, b in enumerate(blocos):
        en = falas[i]["en"]
        if falas[i]["estilo"] == "x" or len(en) < 2:
            continue
        dy = _achar(Q, S, sg, b)
        if dy is None:
            continue
        pt = _ler_pt(S, b, dy)
        # mesmo texto = a scan não traduziu aquele balão (ou leu o inglês)
        if not re.search(r"[A-Za-zÀ-ú]", pt) or pt.upper() == en.upper():
            continue
        pares.append({"en": en, "pt": pt})
        if progresso and i % 10 == 0:
            progresso(f"pares {len(pares)} ({i + 1}/{len(blocos)})")
    return pares


def _num(nome: str) -> Optional[float]:
    m = re.search(r"(\d+(?:\.\d+)?)\s*\.cbz$", nome, re.I)
    return float(m.group(1)) if m else None


def preparar(pasta: str, slug: str, cap_atual: float, traduzidos_pela_ia=(), n_caps: int = 2,
             progresso=None) -> List[dict]:
    """Garante pares de até `n_caps` capítulos anteriores com scan BR e devolve todos."""
    reg = _ler_registro(pasta)
    ia = {os.path.basename(t) for t in traduzidos_pela_ia}
    candidatos = sorted(((n, a) for a in os.listdir(pasta)
                         if (n := _num(a)) is not None and n < cap_atual and a not in ia),
                        reverse=True)
    feitos = 0
    for n, arq in candidatos:
        if feitos >= n_caps:
            break
        chave = str(n)
        if chave not in reg:
            try:
                reg[chave] = extrair_pares(slug, n, os.path.join(pasta, arq), progresso)
            except Exception as exc:  # capítulo sem versão em inglês etc.
                if progresso:
                    progresso(f"exemplos do cap {n}: {exc}")
                continue
            _gravar_registro(pasta, reg)
        if reg[chave]:
            feitos += 1
    return [p for k in sorted(reg, key=float, reverse=True) if float(k) < cap_atual for p in reg[k]]


def para_prompt(pares: List[dict], maximo: int = 70) -> str:
    """Bloco de texto com os pares mais úteis (frases, não só gemidos)."""
    def ok(p):
        en, pt = p["en"], p["pt"]
        if len(en) < 8 or len(pt) < 6:
            return False
        if not 0.5 <= len(pt) / len(en) <= 2.5:  # balão desalinhado / leitura pela metade
            return False
        return pt.upper() == pt  # minúscula costuma ser leitura errada ou crédito
    bons = [p for p in pares if ok(p)][:maximo]
    if not bons:
        return ""
    linhas = "\n".join(f"{p['en']} → {p['pt']}" for p in bons)
    return ("Exemplos de como a scan brasileira DESTA obra traduziu capítulos anteriores "
            "(copie esse jeito de falar, os nomes e os termos; se divergir do glossário, vale a scan):\n" + linhas + "\n")
