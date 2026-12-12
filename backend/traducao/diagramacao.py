# -*- coding: utf-8 -*-
"""Apaga o texto em inglês dos balões e escreve o português, no padrão da scan
Verdinha (fontes Anime Ace 2.0 BB e Mangá Temple, com acentos completados).

Estilos por fala: "n" diálogo normal, "s" grito (Anime Ace Bold), "g" grito
enorme / fala gaguejada ou desesperada (Mangá Temple). Balão escuro (fundo
preto) é detectado sozinho e recebe letra branca."""
import os
import re
from typing import Optional, Dict, List, Tuple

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


def _layout(texto, fp, size, permitido, cx, cy, ls=1.24, proporcao=None, inc=0.0, alvo=None):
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
            if alvo:  # o mais parecido com a scan BR (quanto do balão ocupa, tamanho, nº de linhas)
                sc = alvo(larg, size, len(caixas))
            elif proporcao:  # mesma forma do texto original (largura/altura)
                sc = abs(np.log(larg / bh) - np.log(proporcao))
            else:
                sc = abs(bh - maxw * 0.8)
            if melhor is None or sc < melhor[0]:
                melhor = (sc, caixas)
    if melhor and alvo:
        return fonte, melhor[1], melhor[0]
    return (fonte, melhor[1]) if melhor else None


def _distancia_br(perfil: dict, bw: float, cap_fonte: float):
    """Quão longe um layout fica do padrão da scan BR (0 = igual à mediana; 1 ≈ um intervalo p25–p75)."""
    def d(chave, v):
        q = perfil.get(chave) or {}
        if not q.get("mediana"):
            return 0.0
        iqr = max(q["p75"] - q["p25"], 1e-3)
        return abs(v - q["mediana"]) / iqr

    def alvo(larg, size, linhas):
        return (1.0 * d("preench_l", larg / bw) + 1.6 * d("letra_rel", size * cap_fonte / bw)
                + 0.3 * d("linhas", linhas))
    return alvo


FINO = 9  # "fundo" mais fino que isso (px de raio) é contorno de letra, não balão


def _altura_letra(m: np.ndarray) -> int:
    """Altura típica de letra num componente de contorno/letra: mediana da altura dos buracos
    (letras dentro do contorno) ou das partes, ignorando ruído."""
    cnts, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    inter = np.zeros(m.shape, np.uint8)
    cv2.drawContours(inter, cnts, -1, 1, -1)
    buracos = (inter == 1) & ~m
    n, _, st, _ = cv2.connectedComponentsWithStats(buracos.astype(np.uint8), 8)
    alts = sorted(st[k, 3] for k in range(1, n) if st[k, 3] > 6 and st[k, 4] > 15)
    return int(alts[len(alts) // 2]) if len(alts) >= 3 else 0


def _parece_letra(st_k, alt_ref: float) -> bool:
    """Componente com tamanho de letra/palavra (não faixa de velocidade nem fundo)."""
    w, h, area = st_k[2], st_k[3], st_k[4]
    return area >= 20 and 0.35 * alt_ref <= h <= 8 * alt_ref and w <= 14 * alt_ref  # até um bloco de linhas


def _letras_contornadas(claro, lab, n, r, comp) -> bool:
    """Letras claras com contorno escuro em cima de fundo irregular (linhas de velocidade):
    o maior "fundo" no retângulo não é balão, as letras são componentes finos do tamanho de letra."""
    rx0, ry0, rx1, ry1 = r
    alt = ry1 - ry0 + 1
    if comp[ry0:ry1 + 1, rx0:rx1 + 1].mean() > 0.5:  # retângulo é quase todo fundo: balão de verdade
        return False
    sub = lab[ry0:ry1 + 1, rx0:rx1 + 1]
    ks = [k for k in np.unique(sub) if k]
    if not ks:
        return False
    _, _, st, _ = cv2.connectedComponentsWithStats(claro.astype(np.uint8), 8)
    letras = [k for k in ks if k < len(st) and _parece_letra(st[k], min(alt, 60))]
    area_letras = sum(int((sub == k).sum()) for k in letras)
    area_fundo = int((sub == lab[comp.astype(bool)][0]).sum()) if comp.any() else 0
    # comp = componente de maior sobreposição: se for "fundo" grande e irregular e houver muitas letras finas
    eh_grande = comp.sum() > 40 * alt * alt
    return eh_grande and len(letras) >= 3 and area_letras > 0.25 * max(1, area_fundo)


def _apagar_contornado(Q, rect, escuro: bool, margem: int = 320, so_letra_vazada: bool = False,
                       min_frac: float = 0.0, apagar: bool = True):
    """Texto com contorno sobre a arte. Junta todas as letras contornadas coladas na frase
    (o OCR às vezes só pega um pedaço dela), apaga com inpaint e devolve o trabalho pra fase 2.
    Dois jeitos: borda clara em volta de letra escura/colorida (o claro É o contorno) ou letra
    clara com contorno escuro (o claro É a letra)."""
    H, W = Q.shape[:2]
    x0, y0, x1, y1 = rect
    wx0, wy0, wx1, wy1 = max(0, x0 - margem), max(0, y0 - margem), min(W, x1 + margem), min(H, y1 + margem)
    win = Q[wy0:wy1, wx0:wx1]
    claro = (win.max(axis=2) < 70) if escuro else (win.min(axis=2) > 195)
    n, lab, st, _ = cv2.connectedComponentsWithStats(claro.astype(np.uint8), 8)
    rx0, ry0, rx1, ry1 = x0 - wx0, y0 - wy0, x1 - wx0, y1 - wy0
    ov = np.bincount(lab[ry0:ry1 + 1, rx0:rx1 + 1].ravel(), minlength=n)
    ov[0] = 0
    if ov.max() == 0:
        return None
    # componentes finos (contorno/letra), não muito grandes: candidatos a fazer parte da frase
    finos = [k for k in range(1, n) if st[k, 4] >= 20 and st[k, 3] < 0.6 * win.shape[0] and st[k, 2] < 0.9 * win.shape[1]]
    dt = cv2.distanceTransform(claro.astype(np.uint8), cv2.DIST_L2, 3)
    maxdt = np.zeros(n, np.float32)
    np.maximum.at(maxdt, lab.ravel(), dt.ravel())
    finos = [k for k in finos if maxdt[k] < FINO]
    k0 = int(ov.argmax())
    grande = st[k0, 4] > 40 * (ry1 - ry0 + 1) ** 2 or st[k0, 3] > 3 * (ry1 - ry0 + 1)
    alt_ref = _altura_letra(lab == k0) if not grande else 0
    if not alt_ref:
        alt_ref = min(ry1 - ry0 + 1, 60)
    alt_ref = max(12, alt_ref)
    finos = [k for k in finos if _parece_letra(st[k], alt_ref)]
    # cresce a partir do que está no retângulo: junta os vizinhos próximos (mesma frase)
    escolhidos = {k for k in finos if ov[k] > 0} | (set() if grande else {k0})
    if not escolhidos:
        return None
    caixa = [rx0, ry0, rx1, ry1]
    for k in escolhidos:
        caixa = [min(caixa[0], st[k, 0]), min(caixa[1], st[k, 1]),
                 max(caixa[2], st[k, 0] + st[k, 2]), max(caixa[3], st[k, 1] + st[k, 3])]
    gx, gy = 1.2 * alt_ref, 0.7 * alt_ref
    mudou = True
    while mudou:
        mudou = False
        for k in finos:
            if k in escolhidos:
                continue
            a0, b0, a1, b1 = st[k, 0], st[k, 1], st[k, 0] + st[k, 2], st[k, 1] + st[k, 3]
            if a1 >= caixa[0] - gx and a0 <= caixa[2] + gx and b1 >= caixa[1] - gy and b0 <= caixa[3] + gy \
                    and st[k, 3] < 8 * alt_ref:
                escolhidos.add(k)
                caixa = [min(caixa[0], a0), min(caixa[1], b0), max(caixa[2], a1), max(caixa[3], b1)]
                mudou = True
    c = np.isin(lab, list(escolhidos))
    cnts, _ = cv2.findContours(c.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    interior = np.zeros(c.shape, np.uint8)
    cv2.drawContours(interior, cnts, -1, 1, -1)
    h = (interior == 1) & ~c
    if c.sum() < 40:
        return None
    if min_frac and c[ry0:ry1 + 1, rx0:rx1 + 1].mean() < min_frac:
        return None  # só miolo de letra comum (o "O", o "A"), não letra clara contornada
    if so_letra_vazada and h.sum() < 0.8 * c.sum():
        return None  # letra comum (traço cheio), não letra vazada com contorno
    if h.sum() > 0.5 * c.sum():  # letra (buracos) dentro do contorno
        letra, borda = np.median(win[h], axis=0), np.median(win[c], axis=0)
        texto, base_alt = c | h, h
    else:  # o claro é a própria letra; o contorno é o anel em volta
        anel = cv2.dilate(c.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~c
        letra, borda = np.median(win[c], axis=0), np.median(win[anel], axis=0)
        texto, base_alt = c | h, c
    ys, xs = np.nonzero(texto)
    gx0, gy0, gx1, gy1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
    mascara = cv2.dilate(texto.astype(np.uint8), np.ones((9, 9), np.uint8))
    if apagar:
        win[:] = cv2.inpaint(np.ascontiguousarray(win), mascara, 7, cv2.INPAINT_TELEA)
    nn, _, s2, _ = cv2.connectedComponentsWithStats(base_alt.astype(np.uint8), 8)
    alts = sorted(s2[k, 3] for k in range(1, nn) if s2[k, 3] > 8)
    cap = alts[len(alts) // 2] if alts else 25
    return dict(contorno=True, cor=tuple(int(v) for v in letra), borda=tuple(int(v) for v in borda),
                win=(wx0, wy0, wx1, wy1), gb=(wx0 + gx0, wy0 + gy0, wx0 + gx1, wy0 + gy1), cap=cap,
                escuro=False, italico=False, centro=None, interior=np.ones(c.shape, np.uint8),
                **({} if apagar else {"mascara": mascara}))


def _cor_da_letra(win: np.ndarray, glifo: np.ndarray, escuro: bool):
    """Cor do texto original (miolo das letras). Preto/branco puro quando é quase neutro
    (fica nítido); a cor de verdade quando a scan usa letra colorida (vermelho, azul...)."""
    neutro = (255, 255, 255) if escuro else (0, 0, 0)
    miolo = cv2.erode(glifo.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    if miolo.sum() < 30:
        miolo = glifo
    if miolo.sum() < 30:
        return neutro
    px = win[miolo].astype(np.int16)
    med = np.median(px, axis=0)
    sat = med.max() - med.min()
    if sat < 60:  # cinza/preto/branco: usa o neutro
        return neutro
    return tuple(int(v) for v in med)


def _centro_do_balao(Q: np.ndarray, rect, escuro: bool, margem: int = 320):
    """Centro do balão em coordenadas da tira (olha uma janela grande em volta da fala).
    Só quando o balão é fechado e cabe na janela; senão None (texto solto/narração em cima
    da arte: fica onde o original estava)."""
    H, W = Q.shape[:2]
    x0, y0, x1, y1 = rect
    wx0, wy0, wx1, wy1 = max(0, x0 - margem), max(0, y0 - margem), min(W, x1 + margem), min(H, y1 + margem)
    win = Q[wy0:wy1, wx0:wx1]
    bg = (win.max(axis=2) < 70) if escuro else (win.min(axis=2) > 195)
    n, lab, _, _ = cv2.connectedComponentsWithStats(bg.astype(np.uint8), 8)
    ov = np.bincount(lab[y0 - wy0:y1 - wy0 + 1, x0 - wx0:x1 - wx0 + 1].ravel(), minlength=n)
    ov[0] = 0
    if ov.max() == 0:
        return None
    comp = (lab == ov.argmax()).astype(np.uint8)
    h, w = comp.shape

    def _encosta(c):  # encosta na janela (onde a janela não é a borda da tira) = não é balão fechado
        ys, xs = np.nonzero(c)
        return (xs.min() == 0 and wx0 > 0) or (ys.min() == 0 and wy0 > 0) or \
            (xs.max() >= w - 1 and wx1 < W) or (ys.max() >= h - 1 and wy1 < H)
    if _encosta(comp):
        # o branco do balão pode vazar por uma brecha do contorno e se juntar com parte clara do
        # desenho: corta as ligações finas e pega o pedaço onde está o texto
        k = max(9, int(min(y1 - y0, x1 - x0) * 0.35) | 1)
        aberto = cv2.morphologyEx(comp, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        n2, lab2 = cv2.connectedComponents(aberto, 8)
        cx, cy = (x0 + x1) // 2 - wx0, (y0 + y1) // 2 - wy0
        r0, r1 = max(0, y0 - wy0 - 20), y1 - wy0 + 20
        c0, c1 = max(0, x0 - wx0 - 20), x1 - wx0 + 20
        ov2 = np.bincount(lab2[r0:r1, c0:c1].ravel(), minlength=n2)
        ov2[0] = 0
        if ov2.max() == 0:
            return None
        comp = cv2.dilate((lab2 == ov2.argmax()).astype(np.uint8), np.ones((3, 3), np.uint8)) & comp
        if _encosta(comp) or comp.sum() < 4 * (y1 - y0) * (x1 - x0) * 0.3:
            return None
    ys, xs = np.nonzero(comp)
    if xs.min() == 0 or xs.max() >= w - 1:  # ocupa a largura toda da tira: fundo do quadro, não balão
        return None
    cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    interior = np.zeros_like(comp)
    cv2.drawContours(interior, cnts, -1, 1, -1)
    dist = cv2.distanceTransform(interior, cv2.DIST_L2, 5)
    fy, fx = np.nonzero(dist > dist.max() * 0.5)  # parte "funda": ignora rabicho e bordas
    iy, ix = np.nonzero(interior)
    return (wx0 + float(fx.mean()), wy0 + float(fy.mean()),
            float(ix.max() - ix.min() + 1), float(iy.max() - iy.min() + 1))


def diagramar(Q: np.ndarray, blocos: List[list], itens: Dict[int, Tuple[str, str]],
              metricas: Optional[dict] = None, perfil: Optional[dict] = None,
              forcar_contorno=None) -> List[str]:
    """Altera `Q` no lugar. `itens`: {id do bloco: (texto pt, estilo)}; estilo "x"
    ou id ausente = não mexe. Devolve um log curto por fala. `forcar_contorno`: ids que devem ser
    apagados como texto solto sobre a arte (2ª tentativa quando sobrou inglês)."""
    forcar = set(forcar_contorno or ())
    # ajustes da calibração manual: escala da fonte (1.0 = padrão) e centralizar sempre no balão
    esc = float((perfil or {}).get("escala_fonte") or 1.0)
    centralizar = bool((perfil or {}).get("centralizar", True))
    if perfil and esc != 1.0 and perfil.get("letra_rel"):
        perfil = dict(perfil, letra_rel={k: (v * esc if isinstance(v, (int, float)) else v)
                                         for k, v in perfil["letra_rel"].items()})
    H, W = Q.shape[:2]
    log = []
    itens = dict(itens)
    metricas = {} if metricas is None else metricas  # por fala, pra nota de diagramação
    rects = {i: blocos[i][:4] for i, (t, st) in itens.items()
             if 0 <= i < len(blocos) and st != "x" and (t or "").strip()}
    # blocos que a IA deixou vazios porque juntou o texto deles numa fala vizinha (o OCR quebrou a
    # frase): mesma linha, colados e com letra do mesmo tamanho → fazem parte dela e são apagados juntos
    vazios = [j for j in range(len(blocos)) if j not in rects and
              (j not in itens or itens[j][1] == "x" or not (itens[j][0] or "").strip())]
    mudou = True
    while mudou:
        mudou = False
        for j in list(vazios):
            a0, b0, a1, b1 = blocos[j][:4]
            for i, (x0, y0, x1, y1) in rects.items():
                h_i, h_j = y1 - y0 + 1, b1 - b0 + 1
                sobre = min(y1, b1) - max(y0, b0)
                gap = max(a0 - x1, x0 - a1, 0)
                lim_gap = 3 * min(h_i, h_j)
                if gap >= lim_gap and gap < 9 * min(h_i, h_j) and blocos[i][4] == 0 and \
                        _centro_do_balao(Q, (x0, y0, x1, y1), False) is None and \
                        _centro_do_balao(Q, (a0, b0, a1, b1), False) is None:
                    lim_gap = 9 * min(h_i, h_j)  # texto solto no painel (sem balão): frase pode ter buraco no meio
                if sobre > 0.5 * min(h_i, h_j) and gap < lim_gap and 0.6 <= h_j / max(1, h_i) <= 1.6 \
                        and len(blocos[j]) > 4 and len(blocos[i]) > 4 and blocos[j][4] == blocos[i][4]:
                    rects[i] = [min(x0, a0), min(y0, b0), max(x1, a1), max(y1, b1)]
                    vazios.remove(j)
                    metricas[j] = {"status": "junto", "com": i}
                    log.append(f"{j}: anexado a {i} (mesma frase)")
                    mudou = True
                    break
    trabalhos = []
    # centro de cada balão antes de apagar qualquer texto (a fase 1 mexe em Q)
    centros = {}
    for i, (x0, y0, x1, y1) in rects.items():
        sub0 = Q[y0:y1 + 1, x0:x1 + 1]
        esc0 = (sub0.max(axis=2) < 60).sum() > (sub0.min(axis=2) > 200).sum()
        centros[i] = _centro_do_balao(Q, (x0, y0, x1, y1), esc0)
    # várias falas no mesmo balão fechado (o OCR quebrou o texto e a IA dividiu a tradução):
    # vira uma fala só, em ordem de leitura, centralizada no balão
    por_balao = {}
    for i, c in centros.items():
        if c:
            por_balao.setdefault((round(c[0] / 6), round(c[1] / 6), round(c[2] / 6)), []).append(i)
    for ids in por_balao.values():
        if len(ids) < 2:
            continue
        ids.sort(key=lambda k: (rects[k][1] // 20, rects[k][0]))
        prim = ids[0]
        textos = [itens[k][0].strip() for k in ids if (itens[k][0] or "").strip()]
        estilo = itens[prim][1]
        rects[prim] = [min(rects[k][0] for k in ids), min(rects[k][1] for k in ids),
                       max(rects[k][2] for k in ids), max(rects[k][3] for k in ids)]
        itens[prim] = (" ".join(textos), estilo)
        for k in ids[1:]:
            del rects[k]
            centros.pop(k, None)
            metricas[k] = {"status": "junto", "com": prim}
            log.append(f"{k}: mesmo balão de {prim}")
    # fase 1: analisa e apaga tudo (antes de escrever, pra uma fala não apagar a outra)
    for i, (x0, y0, x1, y1) in rects.items():
        m = 90
        wx0, wy0, wx1, wy1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)
        win = Q[wy0:wy1, wx0:wx1]
        rx0, ry0, rx1, ry1 = x0 - wx0, y0 - wy0, x1 - wx0, y1 - wy0
        sub = win[ry0:ry1 + 1, rx0:rx1 + 1]
        escuro = (sub.max(axis=2) < 60).sum() > (sub.min(axis=2) > 200).sum()
        if i in forcar:  # 2ª tentativa: sobrou inglês do jeito normal → apaga como texto solto
            t = _apagar_contornado(Q, (x0, y0, x1, y1), escuro, apagar=False)
            if t is None and not escuro:
                t = _apagar_contornado(Q, (x0, y0, x1, y1), True, apagar=False)
            if t:
                t["i"] = i
                trabalhos.append(t)
                log.append(f"{i}: apagado como texto solto (2ª tentativa)")
                continue
        bg = (win.max(axis=2) < 70) if escuro else (win.min(axis=2) > 195)
        n, lab, _, _ = cv2.connectedComponentsWithStats(bg.astype(np.uint8), 8)
        ov = np.bincount(lab[ry0:ry1 + 1, rx0:rx1 + 1].ravel(), minlength=n)
        ov[0] = 0
        if ov.max() == 0:
            log.append(f"{i}: sem fundo")
            metricas[i] = {"status": "nao_mexeu", "motivo": "sem fundo"}
            continue
        comp = (lab == ov.argmax()).astype(np.uint8)
        cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        interior = np.zeros_like(comp)
        cv2.drawContours(interior, cnts, -1, 1, -1)
        holes = (interior == 1) & (comp == 0)
        aberto = comp[0].any() or comp[-1].any() or comp[:, 0].any() or comp[:, -1].any()
        vazada = None
        if aberto and comp[ry0:ry1 + 1, rx0:rx1 + 1].mean() < 0.7:
            # fundo claro irregular (degradê, linhas de velocidade): letra clara vazada com contorno escuro?
            vazada = _apagar_contornado(Q, (x0, y0, x1, y1), escuro, min_frac=0.2, apagar=False)
        if vazada:
            vazada["i"] = i
            trabalhos.append(vazada)
            continue
        if cv2.distanceTransform(comp, cv2.DIST_L2, 3).max() < FINO or \
                _letras_contornadas(bg, lab, n, (rx0, ry0, rx1, ry1), comp):
            # não é balão: é texto com contorno solto em cima da arte (o "fundo" achado é só
            # a borda das letras). Apaga tudo recompondo a arte e reescreve com as mesmas cores.
            t = _apagar_contornado(Q, (x0, y0, x1, y1), escuro, apagar=False)
            if t:
                t["i"] = i
                trabalhos.append(t)
            else:
                log.append(f"{i}: contorno sem letras")
                metricas[i] = {"status": "nao_mexeu", "motivo": "contorno sem letras"}
            continue
        hn, hl, hs, _ = cv2.connectedComponentsWithStats(holes.astype(np.uint8), 8)
        # painel aberto (texto solto no fundo, não balão): o OCR às vezes só pega um pedaço da
        # frase — procura letras do mesmo tamanho nos lados, na mesma linha
        tol_x = 85 if aberto else ww  # balão fechado: só tem texto dentro, apaga todas as letras dele
        alts_rect = [hs[k, 3] for k in range(1, hn) if hs[k, 0] >= rx0 - 2 and hs[k, 0] + hs[k, 2] <= rx1 + 2
                     and hs[k, 1] >= ry0 - 2 and hs[k, 1] + hs[k, 3] <= ry1 + 2 and hs[k, 3] > 5]
        alt_txt = float(np.median(alts_rect)) if alts_rect else (ry1 - ry0 + 1)
        sel = []
        meus = []
        hh, ww = holes.shape
        for k in range(1, hn):
            gx, gy, gw, gh, _ = hs[k]
            if gh > 170 or gw > 0.8 * ww:
                continue
            if gx == 0 or gy == 0 or gx + gw >= ww or gy + gh >= hh:
                continue
            tol_y = 30 if aberto else hh
            if gx + gw < rx0 - tol_x or gx > rx1 + tol_x or gy + gh < ry0 - tol_y or gy > ry1 + tol_y:
                continue
            if not aberto and (gy + gh < ry0 - 30 or gy > ry1 + 30 or gx + gw < rx0 - 30 or gx > rx1 + 30) and \
                    not (0.4 * alt_txt <= gh <= 1.8 * alt_txt):
                continue  # longe do bloco, dentro do balão: só se tiver tamanho de letra
            if aberto and (gx + gw < rx0 - 30 or gx > rx1 + 30) and \
                    not (0.4 * alt_txt <= gh <= 1.6 * alt_txt and ry0 - 8 <= gy + gh / 2 <= ry1 + 8):
                continue  # fora do bloco, só aceita letra do mesmo tamanho e na mesma linha
            sel.append(k)
            gcx, gcy = wx0 + gx + gw / 2, wy0 + gy + gh / 2

            def dist(r):
                ax0, ay0, ax1, ay1 = r
                return max(ax0 - gcx, 0, gcx - ax1) + max(ay0 - gcy, 0, gcy - ay1)
            if min(rects, key=lambda j: dist(rects[j])) == i:
                meus.append((gx, gy, gx + gw, gy + gh))
        glifo = np.isin(hl, sel) if sel else np.zeros(holes.shape, bool)
        if not meus:
            log.append(f"{i}: sem glifos")
            metricas[i] = {"status": "nao_mexeu", "motivo": "sem glifos"}
            continue
        cor_bg = np.median(win[comp == 1], axis=0).astype(np.uint8)
        cor_letra = _cor_da_letra(win, glifo, escuro)
        em = cv2.dilate(glifo.astype(np.uint8), np.ones((5, 5), np.uint8)) & interior
        original = win.copy()  # se a tradução não couber no balão, volta e apaga do outro jeito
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
                              italico=italico, cor=cor_letra, centro=centros.get(i),
                              original=original, apagado=em, cor_bg=tuple(int(v) for v in cor_bg)))
    # texto com contorno: só agora apaga (todas as falas foram analisadas na imagem intacta). Pedaços
    # da mesma frase (o OCR quebrou em vários blocos) viram uma fala só, com o texto em ordem.
    cont = sorted((t for t in trabalhos if "mascara" in t), key=lambda t: t["i"])
    grupos = []
    for t in cont:
        a = t["gb"]
        for g in grupos:
            b = g["gb"]
            if a[0] <= b[2] + 10 and b[0] <= a[2] + 10 and a[1] <= b[3] + 10 and b[1] <= a[3] + 10:
                g["membros"].append(t)
                g["gb"] = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
                break
        else:
            grupos.append({"gb": a, "membros": [t]})
    for g in grupos:
        for t in g["membros"]:
            wx0, wy0, wx1, wy1 = t["win"]
            w_ = Q[wy0:wy1, wx0:wx1]
            w_[:] = cv2.inpaint(np.ascontiguousarray(w_), t.pop("mascara"), 7, cv2.INPAINT_TELEA)
        prim = g["membros"][0]
        if len(g["membros"]) > 1:
            wins = [t["win"] for t in g["membros"]]
            prim["win"] = (min(w[0] for w in wins), min(w[1] for w in wins), max(w[2] for w in wins), max(w[3] for w in wins))
            prim["gb"] = g["gb"]
            prim["interior"] = np.ones((prim["win"][3] - prim["win"][1], prim["win"][2] - prim["win"][0]), np.uint8)
            textos = [itens[t["i"]][0] for t in g["membros"] if (itens[t["i"]][0] or "").strip()]
            itens[prim["i"]] = (" ".join(textos), itens[prim["i"]][1])
            for t in g["membros"][1:]:
                log.append(f'{t["i"]}: junto com {prim["i"]}')
                metricas[t["i"]] = {**metricas.get(t["i"], {}), "status": "junto", "com": prim["i"]}
                trabalhos.remove(t)
    # foto de cada área depois de apagar e antes de escrever: o que ainda tiver letra ali é resto
    # que não foi apagado (a nota de diagramação lê isso com OCR)
    for i, (x0, y0, x1, y1) in rects.items():
        mx = max(60, 5 * (y1 - y0 + 1))  # o OCR às vezes só pega um pedaço da frase: olha os lados
        metricas.setdefault(i, {})["_apagado"] = Q[max(0, y0 - 15):min(H, y1 + 16),
                                                   max(0, x0 - mx):min(W, x1 + mx + 1)].copy()
    # mesma frase quebrada em vários blocos pelo OCR: junta numa fala só (senão uma esconde a outra)
    juntos = []
    for t in sorted(trabalhos, key=lambda t: t["i"]):
        if t.get("contorno") and juntos and juntos[-1].get("contorno"):
            a, b = juntos[-1]["gb"], t["gb"]
            if a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]:
                j = juntos[-1]
                j["gb"] = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
                itens[j["i"]] = (f'{itens[j["i"]][0]} {itens[t["i"]][0]}', itens[j["i"]][1])
                log.append(f'{t["i"]}: junto com {j["i"]}')
                metricas[t["i"]] = {**metricas.get(t["i"], {}), "status": "junto", "com": j["i"]}
                continue
        juntos.append(t)
    trabalhos = juntos
    # fase 2: escreve
    caixas = {t["i"]: t["gb"] for t in trabalhos}
    for t in trabalhos:
        i = t["i"]
        texto, st = itens[i]
        texto = " ".join(texto.split())
        wx0, wy0, wx1, wy1 = t["win"]
        win = Q[wy0:wy1, wx0:wx1]
        gx0, gy0, gx1, gy1 = [v - o for v, o in zip(t["gb"], (wx0, wy0, wx0, wy0))]
        if t.get("contorno"):
            permitido = np.zeros(t["interior"].shape, bool)
            mx, my = int((gx1 - gx0) * 0.3) + 20, int((gy1 - gy0) * 0.25) + 14
            permitido[max(0, gy0 - my):gy1 + my, max(0, gx0 - mx):gx1 + mx] = True
        else:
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
        def _dentro(bb):  # outra fala com o centro dentro deste mesmo balão?
            ox, oy = int((bb[0] + bb[2]) / 2) - wx0, int((bb[1] + bb[3]) / 2) - wy0
            return 0 <= oy < t["interior"].shape[0] and 0 <= ox < t["interior"].shape[1] and t["interior"][oy, ox]
        sozinho = not any(k != i and _dentro(bb) for k, bb in caixas.items())
        if t["centro"] and sozinho:  # balão fechado com uma fala só: centraliza no balão, não no texto antigo
            bx, by = t["centro"][0] - wx0, t["centro"][1] - wy0
            if 0 <= int(by) < permitido.shape[0] and 0 <= int(bx) < permitido.shape[1] and permitido[int(by), int(bx)]:
                cx, cy = bx, by
        if centralizar and sozinho and not t["centro"] and not t.get("contorno"):
            # balão que não deu pra medir como fechado: centraliza na parte funda do fundo em volta do texto
            dI = cv2.distanceTransform(t["interior"].astype(np.uint8), cv2.DIST_L2, 5)
            perto = np.zeros(dI.shape, bool)
            perto[max(0, gy0 - 60):gy1 + 60, max(0, gx0 - 90):gx1 + 90] = True
            fundo = (dI > dI[perto].max() * 0.5) & perto if perto.any() and dI[perto].max() > 0 else None
            if fundo is not None and fundo.any():
                fy, fx = np.nonzero(fundo)
                nx, ny = float(fx.mean()), float(fy.mean())
                if permitido[int(ny), int(nx)]:
                    cx, cy = nx, ny
        cap = t["cap"]
        if t.get("contorno") and st == "n":
            st = "s"  # texto solto com contorno nas scans é sempre fonte forte
        if st == "g" or (st == "s" and re.match(r"^\W*(\w)-", texto)):
            fp, lim_ = FM, ((30, 95) if st == "g" else (26, 56))
        elif st == "s":
            fp, lim_ = FB, (18, 56)
        else:
            fp, lim_ = FN, (16, 40)
        maxs = int(min(max(cap / CAP[fp] * 1.03 * esc, lim_[0]), lim_[1] * max(1.0, esc)))
        if perfil and t["centro"] and sozinho and not t.get("contorno") and st in ("n", "s"):
            # tamanho da letra no padrão da scan BR (em relação à largura do balão)
            lr = perfil.get("letra_rel") or {}
            bw = t["centro"][2]
            if lr.get("p75") and maxs * CAP[fp] > lr["p75"] * 1.15 * bw:
                maxs = max(lim_[0], int(lr["p75"] * 1.15 * bw / CAP[fp]))
            elif lr.get("mediana") and maxs * CAP[fp] < lr["p25"] * bw:
                maxs = int(min(lim_[1], lr["mediana"] * bw / CAP[fp]))
        inc = -ITALICO if t["italico"] else 0.0
        prop = (gx1 - gx0 + 1) / max(1, gy1 - gy0 + 1)
        res = None
        if perfil and t["centro"] and sozinho and not t.get("contorno") and st in ("n", "s"):
            # procura, entre todos os tamanhos e quebras de linha que cabem, o layout mais parecido
            # com o da scan BR — não só o primeiro que cabe
            bw = t["centro"][2]
            alvo = _distancia_br(perfil, bw, CAP[fp])
            lr = perfil.get("letra_rel") or {}
            topo = int(min(lim_[1] * 1.3, max(maxs, (lr.get("p75") or 0) * 1.3 * bw / CAP[fp])))
            melhor = None
            for size in range(topo, 13, -1):
                r = _layout(texto, fp, size, permitido, cx, cy, inc=inc, alvo=alvo)
                if r and (melhor is None or r[2] < melhor[2]):
                    melhor = r
                if melhor and size * CAP[fp] < (lr.get("p25") or 0) * 0.6 * bw:
                    break  # bem menor que a letra da scan: não vai melhorar
            if melhor:
                res = melhor[:2]
        for size in ([] if res else range(maxs, 13, -1)):
            res = _layout(texto, fp, size, permitido, cx, cy, proporcao=prop, inc=inc)
            if res:
                break
        if not res and permitido.any():
            ys, xs = np.nonzero(permitido)
            for size in range(maxs, 12, -1):
                res = _layout(texto, fp, size, permitido, xs.mean(), ys.mean(), inc=inc)
                if res:
                    break
        if not res and "original" in t:
            # não coube no "balão" (fundo irregular: linhas de velocidade, degradê…): volta o
            # original, apaga só as letras recompondo a arte e escreve com contorno, mais folgado
            win[:] = t["original"]
            masc = cv2.dilate(t["apagado"], np.ones((5, 5), np.uint8))
            win[:] = cv2.inpaint(np.ascontiguousarray(win), masc, 7, cv2.INPAINT_TELEA)
            t.update(contorno=True, borda=t["cor_bg"])
            permitido = np.zeros(permitido.shape, bool)
            mx, my = int((gx1 - gx0) * 0.35) + 24, int((gy1 - gy0) * 0.3) + 16
            permitido[max(0, gy0 - my):gy1 + my, max(0, gx0 - mx):gx1 + mx] = True
            for size in range(maxs, 11, -1):
                res = _layout(texto, fp, size, permitido, cx, cy, inc=inc)
                if res:
                    break
        if not res:
            log.append(f"{i}: NÃO COUBE")
            metricas[i] = {**metricas.get(i, {}), "status": "nao_coube"}
            continue
        fonte, linhas = res
        cor = np.array(t["cor"], np.float32)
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
        if t.get("contorno"):  # contorno da cor original por baixo da letra
            sw = max(2, fonte.size // 7)
            cam_b = Image.new("L", (win.shape[1], win.shape[0]), 0)
            db = ImageDraw.Draw(cam_b)
            for ln, x, y in linhas:
                db.text((x, y), ln, font=fonte, fill=255, stroke_width=sw, stroke_fill=255)
            ab = (np.array(cam_b).astype(np.float32) / 255)[:, :, None]
            win[:] = (win * (1 - ab) + np.array(t["borda"], np.float32) * ab).astype(np.uint8)
        a = (alfa.astype(np.float32) / 255)[:, :, None]
        win[:] = (win * (1 - a) + cor * a).astype(np.uint8)
        log.append(f"{i}: {fonte.size}px {len(linhas)} linhas{' itálico' if inc else ''}")
        txt = alfa > 128
        m = {"status": "ok", "modo": "contorno" if t.get("contorno") else "balao",
             "tamanho": round(fonte.size * CAP[fp] / max(1, t["cap"]), 2), "fora": 0.0, "desvio": None}
        if txt.any():
            ys_, xs_ = np.nonzero(txt)
            m["caixa"] = [int(wx0 + xs_.min()), int(wy0 + ys_.min()), int(wx0 + xs_.max()), int(wy0 + ys_.max())]
            if not t.get("contorno"):
                m["fora"] = round(float((txt & (t["interior"] == 0)).sum()) / txt.sum(), 3)
            if t["centro"] and sozinho:
                m["preench_l"] = round((xs_.max() - xs_.min() + 1) / t["centro"][2], 3)
                m["letra_rel"] = round(fonte.size * CAP[fp] / t["centro"][2], 4)
                bx, by, bw, bh = t["centro"][0] - wx0, t["centro"][1] - wy0, t["centro"][2], t["centro"][3]
                m["desvio"] = round(max(abs((xs_.min() + xs_.max()) / 2 - bx) / bw,
                                        abs((ys_.min() + ys_.max()) / 2 - by) / bh), 3)
        metricas[i] = {**metricas.get(i, {}), **m}
    return log
