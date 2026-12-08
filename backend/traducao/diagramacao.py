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


# altura da maiúscula / tamanho da fonte, pra copiar o tamanho da letra original
CAP = {FN: 0.86, FB: 0.94, FM: 0.97}
ITALICO = 0.21  # inclinação aplicada quando o original é itálico


def inclinacao(mask: np.ndarray) -> float:
    """Inclinação das letras (0 = reta; negativo = itálico pra direita), achada pelo
    cisalhamento que deixa as colunas da máscara mais "afiadas"."""
    h, w = mask.shape
    if h < 6 or w < 6 or mask.sum() < 30:
        return 0.0
    m = mask.astype(np.uint8)
    pad = int(h * 0.5) + 2
    m = np.pad(m, ((0, 0), (pad, pad)))
    melhor = None
    for k in np.arange(-0.5, 0.21, 0.025):
        M = np.float32([[1, -k, k * h / 2], [0, 1, 0]])
        prof = cv2.warpAffine(m, M, (m.shape[1], h)).sum(axis=0).astype(np.float64)
        sc = (prof ** 2).sum()
        if melhor is None or sc > melhor[0]:
            melhor = (sc, float(k))
    return melhor[1]


def _layout(texto, fp, size, permitido, cx, cy, ls=1.24, proporcao=None, inc=0.0):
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
            dx = inc * ((y + lh / 2) - cy)  # o cisalhamento do itálico empurra as linhas de cima pra direita
            sobra = int(abs(inc) * lh / 2)
            x0, x1 = int(cx + dx - lw / 2) - 3 - sobra, int(cx + dx + lw / 2) + 3 + sobra
            y0, y1 = y + int(size * 0.08), y + lh - int(size * 0.05)
            if (x0 < 0 or y0 < 0 or x1 >= permitido.shape[1] or y1 >= permitido.shape[0]
                    or not permitido[y0:y1, x0:x1].all()):
                ok = False
                break
            caixas.append((ln, cx - lw / 2, y))
            y += lh
        if ok:
            larg = max(fonte.getlength(ln) for ln, _, _ in caixas)
            if proporcao:  # mesma forma do texto original (largura/altura)
                sc = abs(np.log(larg / bh) - np.log(proporcao))
            else:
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
        mg = glifo[gy0:gy1 + 1, gx0:gx1 + 1]
        inc = inclinacao(mg)
        italico = inc <= -0.15 and (len(meus) >= 6 or inc <= -0.3)
        # letra que encosta no contorno do balão não vira "buraco": apaga o que
        # sobrou com cor de letra dentro do balão, perto do texto
        cor_txt = (win.min(axis=2) > 150) if escuro else (win.max(axis=2) < 120)
        dI = cv2.distanceTransform(interior, cv2.DIST_L2, 5)
        perto = np.zeros_like(interior, bool)
        perto[max(0, gy0 - 18):gy1 + 18, max(0, gx0 - 22):gx1 + 22] = True
        resto = cor_txt & (dI > 5) & perto
        if resto.any():
            win[cv2.dilate(resto.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (dI > 3)] = cor_bg
        alts = sorted(b[3] - b[1] for b in meus if (b[3] - b[1]) > 8)
        cap = alts[len(alts) // 2] if alts else 25
        trabalhos.append(dict(i=i, win=(wx0, wy0, wx1, wy1), interior=interior,
                              gb=(wx0 + gx0, wy0 + gy0, wx0 + gx1, wy0 + gy1), cap=cap, escuro=escuro,
                              italico=italico))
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
        cap = t["cap"]
        if st == "g" or (st == "s" and re.match(r"^\W*(\w)-", texto)):
            fp, lim_ = FM, ((30, 95) if st == "g" else (26, 56))
        elif st == "s":
            fp, lim_ = FB, (18, 56)
        else:
            fp, lim_ = FN, (16, 40)
        maxs = int(min(max(cap / CAP[fp] * 1.03, lim_[0]), lim_[1]))
        inc = -ITALICO if t["italico"] else 0.0
        prop = (gx1 - gx0 + 1) / max(1, gy1 - gy0 + 1)
        res = None
        for size in range(maxs, 13, -1):
            res = _layout(texto, fp, size, permitido, cx, cy, proporcao=prop, inc=inc)
            if res:
                break
        if not res and permitido.any():
            ys, xs = np.nonzero(permitido)
            for size in range(maxs, 12, -1):
                res = _layout(texto, fp, size, permitido, xs.mean(), ys.mean(), inc=inc)
                if res:
                    break
        if not res:
            log.append(f"{i}: NÃO COUBE")
            continue
        fonte, linhas = res
        cor = 255 if t["escuro"] else 0
        camada = Image.new("L", (win.shape[1], win.shape[0]), 0)
        d = ImageDraw.Draw(camada)
        for ln, x, y in linhas:
            d.text((x, y), ln, font=fonte, fill=255)
        alfa = np.array(camada)
        if inc:  # itálico: cisalha em volta do centro do texto
            ys = [y for _, _, y in linhas]
            yc = (min(ys) + max(ys) + fonte.size * 1.24) / 2
            M = np.float32([[1, inc, -inc * yc], [0, 1, 0]])
            alfa = cv2.warpAffine(alfa, M, (alfa.shape[1], alfa.shape[0]), flags=cv2.INTER_LINEAR)
        a = (alfa.astype(np.float32) / 255)[:, :, None]
        win[:] = (win * (1 - a) + cor * a).astype(np.uint8)
        log.append(f"{i}: {fonte.size}px {len(linhas)} linhas{' itálico' if inc else ''}")
    return log
