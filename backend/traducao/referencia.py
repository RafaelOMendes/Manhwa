# -*- coding: utf-8 -*-
"""Exemplos da própria scan BR pro prompt: pega o último capítulo em português
que já está na pasta (veio do Telegram), o mesmo capítulo em inglês na Asura,
lê os dois com OCR e casa fala com fala pela posição na página.

Com esses pares no prompt o Claude copia os nomes, os termos e o tom que a scan
brasileira usava ("JIN TAEKYUNG", "MÉDICO DIVINO", "KUGH"...), e o capítulo
traduzido fica com cara de continuação da mesma scan. Roda uma vez por manhwa
(fica guardado em `.traducao_claude.json`)."""
import io
import re
import zipfile
from typing import List, Optional

import cv2
import numpy as np
from PIL import Image

from . import asura, deteccao, ocr

MAX_EXEMPLOS = 45


def _decodificar(b: bytes) -> np.ndarray:
    return cv2.cvtColor(np.array(Image.open(io.BytesIO(b)).convert("RGB")), cv2.COLOR_RGB2BGR)


def _falas(Q: np.ndarray) -> List[dict]:
    blocos = deteccao.detectar_blocos(Q)
    lidas = ocr.ler_blocos(Q, blocos)
    H = Q.shape[0]
    for f, b in zip(lidas, blocos):
        f["y"] = (b[1] + b[3]) / 2 / H
    return [f for f in lidas if f["en"] and not f["duvida"]]


def _tira_do_cbz(caminho: str, largura: int = 900) -> np.ndarray:
    with zipfile.ZipFile(caminho) as z:
        nomes = sorted(n for n in z.namelist() if n.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
        pags = [_decodificar(z.read(n)) for n in nomes]
    pags = [cv2.resize(p, (largura, max(1, int(p.shape[0] * largura / p.shape[1])))) for p in pags]
    return np.vstack(pags)


def _dp(ye, yp, a, b, gap=0.012):
    n, m = len(ye), len(yp)
    C = np.full((n + 1, m + 1), 1e9)
    C[0, :] = np.arange(m + 1) * gap
    C[:, 0] = np.arange(n + 1) * gap
    T = np.zeros((n + 1, m + 1), int)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d = abs(yp[j - 1] - (a * ye[i - 1] + b))
            op = (C[i - 1, j - 1] + d, C[i - 1, j] + gap, C[i, j - 1] + gap)
            k = int(np.argmin(op))
            C[i, j], T[i, j] = op[k], k
    i, j, pares = n, m, []
    while i > 0 and j > 0:
        k = T[i, j]
        if k == 0:
            if abs(yp[j - 1] - (a * ye[i - 1] + b)) < 0.006:
                pares.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif k == 1:
            i -= 1
        else:
            j -= 1
    return C[n, m], pares[::-1]


def alinhar(en: List[dict], pt: List[dict]) -> List[dict]:
    """Casa as falas pela altura na tira: acha o melhor y_pt = a*y_en + b (as duas
    versões podem ter páginas de crédito/cortes diferentes) e alinha em ordem."""
    ye, yp = [f["y"] for f in en], [f["y"] for f in pt]
    if not ye or not yp:
        return []
    melhor = None
    passo = 1 if max(len(ye), len(yp)) <= 60 else 2  # amostra pra busca grossa (DP é O(n·m))
    for a in np.arange(0.8, 1.21, 0.02):
        for b in np.arange(-0.15, 0.151, 0.01):
            c, _ = _dp(ye[::passo], yp[::passo], a, b)
            if melhor is None or c < melhor[0]:
                melhor = (c, a, b)
    _, a0, b0 = melhor
    melhor = (_dp(ye, yp, a0, b0)[0], a0, b0)
    for a in np.arange(a0 - 0.02, a0 + 0.021, 0.005):
        for b in np.arange(b0 - 0.01, b0 + 0.011, 0.0025):
            c, _ = _dp(ye, yp, a, b)
            if c < melhor[0]:
                melhor = (c, a, b)
    _, pares = _dp(ye, yp, melhor[1], melhor[2])
    return [{"en": en[i]["en"], "pt": pt[j]["en"]} for i, j in pares]


def par_limpo(p: dict) -> bool:
    """Descarta par com OCR ruim ou casado errado (tamanhos muito diferentes)."""
    en, pt = p["en"], p["pt"]
    if len(pt) < 6 or len(en) < 6:
        return False
    r = len(pt) / len(en)
    return 0.5 < r < 2.2 and len(re.findall(r"[A-ZÀ-Ú]{3,}", pt)) >= 2


def capitulos_br(locais: dict, do_claude: set, caps_asura: list, quantos: int = 2) -> List[float]:
    """Os capítulos em português mais recentes que não foram o Claude que traduziu e que a Asura tem."""
    asura_set = set(caps_asura)
    return [n for n in sorted(locais, reverse=True) if locais[n] not in do_claude and n in asura_set][:quantos]


def extrair(caminho_cbz: str, slug: str, n: float, revisar: bool = True, obra: str = "") -> List[dict]:
    """Pares {en, pt} limpos do capítulo `n` (cbz BR local × Asura). Com `revisar`, a IA descarta
    os pares casados errado e corrige os erros de leitura do OCR no texto da scan (traducao.revisao)."""
    urls = asura.paginas(slug, n)
    if not urls:
        return []
    Qe, _ = deteccao.montar_tira([_decodificar(asura.baixar_imagem(u)) for u in urls])
    en = _falas(Qe)
    del Qe
    pt = _falas(_tira_do_cbz(caminho_cbz))
    pares = [p for p in alinhar(en, pt) if par_limpo(p)]
    if revisar:
        from . import revisao
        pares = revisao.revisar_pares(pares, obra)
    return pares[:MAX_EXEMPLOS]
