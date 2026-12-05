# -*- coding: utf-8 -*-
"""Apaga o texto em inglês dos balões e escreve o português, no padrão da scan
Verdinha (fontes Anime Ace 2.0 BB e Mangá Temple, com acentos completados).

Estilos por fala: "n" diálogo normal, "s" grito (Anime Ace Bold), "g" grito
enorme / fala gaguejada ou desesperada (Mangá Temple). Balão escuro (fundo
preto) é detectado sozinho e recebe letra branca."""
import os
import re
from typing import Dict, List, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

_F = os.path.join(os.path.dirname(__file__), "fontes")
FN = os.path.join(_F, "AnimeAce-Reg.ttf")
FB = os.path.join(_F, "AnimeAce-Bold.ttf")
FM = os.path.join(_F, "MangaTemple-Bold.ttf")


def _quebrar(palavras, fonte, maxw):
    linhas, cur = [], ""
    for w in palavras:
        t = (cur + " " + w).strip()
        if fonte.getlength(t) <= maxw or not cur:
            cur = t
        else:
            linhas.append(cur)
            cur = w
    if cur:
        linhas.append(cur)
    return linhas


def _layout(texto, fp, size, permitido, cx, cy, ls=1.24):
    fonte = ImageFont.truetype(fp, size)
    palavras = texto.split()
    if not palavras:
        return None
    tot = fonte.getlength(texto)
    melhor = None
    for n in range(1, 10):
        maxw = max(tot / n * 1.12, max(fonte.getlength(w) for w in palavras))
        linhas = _quebrar(palavras, fonte, maxw)
        lh = int(size * ls)
        bh = lh * len(linhas)
        y = int(cy - bh / 2)
        ok, caixas = True, []
        for ln in linhas:
            lw = fonte.getlength(ln)
            x0, x1 = int(cx - lw / 2) - 3, int(cx + lw / 2) + 3
            y0, y1 = y + int(size * 0.08), y + lh - int(size * 0.05)
            if (x0 < 0 or y0 < 0 or x1 >= permitido.shape[1] or y1 >= permitido.shape[0]
                    or not permitido[y0:y1, x0:x1].all()):
                ok = False
                break
            caixas.append((ln, cx - lw / 2, y))
            y += lh
        if ok:
            sc = abs(bh - maxw * 0.8)
            if melhor is None or sc < melhor[0]:
                melhor = (sc, caixas)
    return (fonte, melhor[1]) if melhor else None


def diagramar(Q: np.ndarray, blocos: List[list], itens: Dict[int, Tuple[str, str]]) -> List[str]:
    """Altera `Q` no lugar. `itens`: {id do bloco: (texto pt, estilo)}; estilo "x"
    ou id ausente = não mexe. Devolve um log curto por fala."""
    H, W = Q.shape[:2]
    log = []
    rects = {i: blocos[i][:4] for i, (t, st) in itens.items()
             if 0 <= i < len(blocos) and st != "x" and (t or "").strip()}
    trabalhos = []
    # fase 1: analisa e apaga tudo (antes de escrever, pra uma fala não apagar a outra)
    for i, (x0, y0, x1, y1) in rects.items():
        m = 90
        wx0, wy0, wx1, wy1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)
        win = Q[wy0:wy1, wx0:wx1]
        rx0, ry0, rx1, ry1 = x0 - wx0, y0 - wy0, x1 - wx0, y1 - wy0
        sub = win[ry0:ry1 + 1, rx0:rx1 + 1]
        escuro = (sub.max(axis=2) < 60).sum() > (sub.min(axis=2) > 200).sum()
        bg = (win.max(axis=2) < 70) if escuro else (win.min(axis=2) > 195)
        n, lab, _, _ = cv2.connectedComponentsWithStats(bg.astype(np.uint8), 8)
        ov = np.bincount(lab[ry0:ry1 + 1, rx0:rx1 + 1].ravel(), minlength=n)
        ov[0] = 0
        if ov.max() == 0:
            log.append(f"{i}: sem fundo")
            continue
        comp = (lab == ov.argmax()).astype(np.uint8)
        cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        interior = np.zeros_like(comp)
        cv2.drawContours(interior, cnts, -1, 1, -1)
        holes = (interior == 1) & (comp == 0)
        hn, hl, hs, _ = cv2.connectedComponentsWithStats(holes.astype(np.uint8), 8)
        glifo = np.zeros(holes.shape, bool)
        meus = []
        hh, ww = holes.shape
        for k in range(1, hn):
            gx, gy, gw, gh, _ = hs[k]
            if gh > 170 or gw > 0.8 * ww:
                continue
            if gx == 0 or gy == 0 or gx + gw >= ww or gy + gh >= hh:
                continue
            if gx + gw < rx0 - 30 or gx > rx1 + 30 or gy + gh < ry0 - 30 or gy > ry1 + 30:
                continue
            glifo |= hl == k
            gcx, gcy = wx0 + gx + gw / 2, wy0 + gy + gh / 2

            def dist(r):
                ax0, ay0, ax1, ay1 = r
                return max(ax0 - gcx, 0, gcx - ax1) + max(ay0 - gcy, 0, gcy - ay1)
            if min(rects, key=lambda j: dist(rects[j])) == i:
                meus.append((gx, gy, gx + gw, gy + gh))
        if not meus:
            log.append(f"{i}: sem glifos")
            continue
        cor_bg = np.median(win[comp == 1], axis=0).astype(np.uint8)
        em = cv2.dilate(glifo.astype(np.uint8), np.ones((5, 5), np.uint8)) & interior
        win[em == 1] = cor_bg
        gx0 = min(b[0] for b in meus); gy0 = min(b[1] for b in meus)
        gx1 = max(b[2] for b in meus); gy1 = max(b[3] for b in meus)
        alts = sorted(b[3] - b[1] for b in meus if (b[3] - b[1]) > 8)
        cap = alts[len(alts) // 2] if alts else 25
        trabalhos.append(dict(i=i, win=(wx0, wy0, wx1, wy1), interior=interior,
                              gb=(wx0 + gx0, wy0 + gy0, wx0 + gx1, wy0 + gy1), cap=cap, escuro=escuro))
    # fase 2: escreve
    caixas = {t["i"]: t["gb"] for t in trabalhos}
    for t in trabalhos:
        i = t["i"]
        texto, st = itens[i]
        texto = " ".join(texto.split())
        wx0, wy0, wx1, wy1 = t["win"]
        win = Q[wy0:wy1, wx0:wx1]
        gx0, gy0, gx1, gy1 = [v - o for v, o in zip(t["gb"], (wx0, wy0, wx0, wy0))]
        dist = cv2.distanceTransform(t["interior"], cv2.DIST_L2, 5)
        permitido = dist > (7 if t["escuro"] else 9)
        lim = np.zeros_like(permitido)
        ex = 45
        lim[max(0, gy0 - ex):gy1 + ex, max(0, gx0 - ex * 2):gx1 + ex * 2] = True
        permitido &= lim
        for k, bb in caixas.items():  # longe das outras falas do mesmo balão
            if k == i:
                continue
            a0, b0, a1, b1 = bb[0] - wx0, bb[1] - wy0, bb[2] - wx0, bb[3] - wy0
            permitido[max(0, b0 - 12):max(0, b1 + 12), max(0, a0 - 12):max(0, a1 + 12)] = False
        cx, cy = (gx0 + gx1) / 2, (gy0 + gy1) / 2
        if st == "n":
            fp, maxs = FN, 33
        elif st == "g" or re.match(r"^\W*(\w)-", texto):
            fp, maxs = FM, (90 if st == "g" else int(min(max(t["cap"] / 0.72, 36), 54)))
        else:
            fp, maxs = FB, int(min(max(t["cap"] / 0.72, 36), 54))
        if st == "g":
            maxs = int(min(max(t["cap"] / 0.6, 40), 95))
        res = None
        for size in range(maxs, 15, -1):
            res = _layout(texto, fp, size, permitido, cx, cy)
            if res:
                break
        if not res and permitido.any():
            ys, xs = np.nonzero(permitido)
            for size in range(maxs, 12, -1):
                res = _layout(texto, fp, size, permitido, xs.mean(), ys.mean())
                if res:
                    break
        if not res:
            log.append(f"{i}: NÃO COUBE")
            continue
        fonte, linhas = res
        pil = Image.fromarray(win[:, :, ::-1].copy())
        d = ImageDraw.Draw(pil)
        for ln, x, y in linhas:
            d.text((x, y), ln, font=fonte, fill=(255, 255, 255) if t["escuro"] else (0, 0, 0))
        win[:] = np.array(pil)[:, :, ::-1]
        log.append(f"{i}: {fonte.size}px {len(linhas)} linhas")
    return log
