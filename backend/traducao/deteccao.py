# -*- coding: utf-8 -*-
"""Monta a tira vertical do capítulo e acha os blocos de texto dos balões.

Balão claro: componente de fundo branco cujos "buracos" são letras escuras.
Balão escuro: o inverso. Os buracos com tamanho e cor de letra são agrupados
por dilatação em blocos (um por balão/fala)."""
import os
from typing import List, Optional

import cv2
import numpy as np

FIM_ASURA = os.path.join(os.path.dirname(__file__), "fim_asura.png")


def montar_tira(imagens: List[np.ndarray]):
    """Empilha as páginas (BGR) — descarta as de largura diferente (crédito da
    scan no começo) — e corta o banner "Read at Asura" do fim se achar."""
    if not imagens:
        raise ValueError("capítulo sem páginas")
    larguras = [im.shape[1] for im in imagens]
    w = max(set(larguras), key=larguras.count)
    pags = [im for im in imagens if im.shape[1] == w]
    limites = [0]
    for p in pags:
        limites.append(limites[-1] + p.shape[0])
    tira = np.vstack(pags)
    corte = _corte_banner(tira)
    if corte:
        tira = tira[:corte]
        limites = [b for b in limites if b < corte] + [corte]
    return tira, limites


def _corte_banner(tira: np.ndarray):
    """Posição onde começa o banner da Asura no fim, ou None."""
    if not os.path.exists(FIM_ASURA):
        return None
    tpl = cv2.imread(FIM_ASURA)
    h, w = tira.shape[:2]
    if tpl is None or tpl.shape[1] != w or h < 3000:
        return None
    janela = tira[-3000:]
    # a parte de baixo do modelo é o banner propriamente dito
    ban = tpl[-560:]
    res = cv2.matchTemplate(janela, ban, cv2.TM_SQDIFF_NORMED)
    mn, _, loc, _ = cv2.minMaxLoc(res)
    if mn > 0.08:
        return None
    y = h - 3000 + loc[1]
    # sobe pelo espaço branco antes do banner
    while y > 0 and tira[y - 1].min() > 235:
        y -= 1
    return y + 40


def detectar_blocos(Q: np.ndarray, passo: int = 6000, sobra: int = 1500) -> List[list]:
    """[[x0, y0, x1, y1, escuro]] em coordenadas da tira."""
    H, W = Q.shape[:2]
    blocos = []
    for y0 in range(0, H, passo):
        y1 = min(H, y0 + passo + sobra)
        win = Q[y0:y1]
        for dark in (False, True):
            bg = (win.max(axis=2) < 55) if dark else (win.min(axis=2) > 200)
            n, lab, st, _ = cv2.connectedComponentsWithStats(bg.astype(np.uint8), 8)
            for k in range(1, n):
                x, y, w, h, a = st[k]
                if a < 2500 or w < 60 or h < 40:
                    continue
                comp = (lab[y:y + h, x:x + w] == k).astype(np.uint8)
                cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
                inter = np.zeros_like(comp)
                cv2.drawContours(inter, cnts, -1, 1, -1)
                holes = (inter == 1) & (comp == 0)
                hn, hl, hs, _ = cv2.connectedComponentsWithStats(holes.astype(np.uint8), 8)
                sw = win[y:y + h, x:x + w]
                gray = cv2.cvtColor(sw, cv2.COLOR_BGR2GRAY).astype(np.float64)
                sat = cv2.cvtColor(sw, cv2.COLOR_BGR2HSV)[:, :, 1].astype(np.float64)
                cnt = np.bincount(hl.ravel(), minlength=hn)
                cnt[cnt == 0] = 1
                mg = np.bincount(hl.ravel(), gray.ravel(), minlength=hn) / cnt
                ms = np.bincount(hl.ravel(), sat.ravel(), minlength=hn) / cnt
                okh = np.zeros(hn, bool)
                for j in range(1, hn):
                    gx, gy, gw, gh, ga = hs[j]
                    cor = (mg[j] < 95 and ms[j] < 90) if not dark else (mg[j] > 150 and ms[j] < 90)
                    if 6 <= gh <= 110 and gw <= 140 and ga >= 8 and cor:
                        okh[j] = True
                g = okh[hl].astype(np.uint8)
                if g.sum() < 60:
                    continue
                gd = cv2.dilate(g, cv2.getStructuringElement(cv2.MORPH_RECT, (31, 19)))
                bn, bl, bs, _ = cv2.connectedComponentsWithStats(gd, 8)
                for j in range(1, bn):
                    bx, by, bw, bh, _ = bs[j]
                    sub = g[by:by + bh, bx:bx + bw] & (bl[by:by + bh, bx:bx + bw] == j)
                    gn, _, gst, _ = cv2.connectedComponentsWithStats(sub, 8)
                    if gn - 1 < 3 or bw < 30:
                        continue
                    if not (9 <= np.median(gst[1:, 3]) <= 70):
                        continue
                    if comp[by:by + bh, bx:bx + bw].mean() < 0.45:
                        continue
                    ys, xs = np.nonzero(sub)
                    blocos.append([int(x + bx + xs.min()), int(y0 + y + by + ys.min()),
                                   int(x + bx + xs.max()), int(y0 + y + by + ys.max()), int(dark)])
    blocos.sort(key=lambda r: (r[1], r[0]))
    saida = []
    for r in blocos:  # junta repetidos da sobreposição das janelas
        dup = False
        for o in saida[-30:]:
            ix = max(0, min(r[2], o[2]) - max(r[0], o[0]))
            iy = max(0, min(r[3], o[3]) - max(r[1], o[1]))
            if ix * iy > 0.5 * min((r[2] - r[0]) * (r[3] - r[1]), (o[2] - o[0]) * (o[3] - o[1])):
                o[:4] = [min(r[0], o[0]), min(r[1], o[1]), max(r[2], o[2]), max(r[3], o[3])]
                dup = True
                break
        if not dup:
            saida.append(r)
    return saida


def folhas_de_leitura(Q: np.ndarray, blocos: List[list], pasta: str, prefixo: str = "folha",
                      ids: Optional[List[int]] = None, altura_max: Optional[int] = None) -> List[str]:
    """Montagens com o recorte de cada bloco numerado, pra IA ler. Devolve os caminhos.
    `ids`: só esses blocos (o número no recorte continua o índice original).
    `altura_max`: recorte alto (quase sempre desenho, não texto) encolhe pra caber."""
    H, W = Q.shape[:2]
    tiles = []
    for i, (x0, y0, x1, y1, _) in enumerate(blocos):
        if ids is not None and i not in ids:
            continue
        m = 25
        c = Q[max(0, y0 - m):y1 + m, max(0, x0 - m):min(W, x1 + m)].copy()
        s = min(1.0, 560 / c.shape[1], (altura_max or 10 ** 6) / c.shape[0])
        c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        c = np.pad(c, ((22, 0), (0, 0), (0, 0)), constant_values=255)
        cv2.putText(c, str(i), (3, 17), 0, 0.6, (0, 0, 255), 2)
        tiles.append(np.pad(c, ((0, 4), (0, 570 - c.shape[1]), (0, 0)), constant_values=190))
    cols, col, h = [], [], 0
    for t in tiles:
        if h + t.shape[0] > 1700 and col:
            cols.append(col)
            col, h = [], 0
        col.append(t)
        h += t.shape[0]
    if col:
        cols.append(col)
    cols = [np.vstack(c) for c in cols]
    caminhos = []
    for k in range(0, len(cols), 3):
        grupo = cols[k:k + 3]
        hh = max(g.shape[0] for g in grupo)
        grupo = [np.pad(g, ((0, hh - g.shape[0]), (0, 0), (0, 0)), constant_values=190) for g in grupo]
        p = os.path.join(pasta, f"{prefixo}{k // 3:02d}.jpg")
        cv2.imwrite(p, np.hstack(grupo), [cv2.IMWRITE_JPEG_QUALITY, 88])
        caminhos.append(p)
    return caminhos


def paginas_contexto(Q: np.ndarray, blocos: List[list], pasta: str, prefixo: str = "pag",
                     largura: int = 560, altura: int = 2600, qualidade: int = 75) -> List[str]:
    """A tira em "páginas" com cada balão marcado (retângulo + #id vermelho), pra IA ver a
    cena — quem fala, expressão, ação — e traduzir com o contexto. Corta só onde não tem
    balão, pra nenhum ficar partido entre duas imagens."""
    H, W = Q.shape[:2]
    ocupado = np.zeros(H + 1, bool)
    for x0, y0, x1, y1, _ in blocos:
        ocupado[max(0, y0 - 20):min(H, y1 + 20)] = True
    marcada = Q.copy()
    esp = max(2, W // 300)
    for i, (x0, y0, x1, y1, _) in enumerate(blocos):
        cv2.rectangle(marcada, (x0, y0), (x1, y1), (0, 0, 255), esp)
        txt = f"#{i}"
        (tw, th), _ = cv2.getTextSize(txt, 0, 1.0, 2)
        ty = max(th + 6, y0)
        cv2.rectangle(marcada, (x0, ty - th - 6), (x0 + tw + 8, ty + 2), (255, 255, 255), -1)
        cv2.putText(marcada, txt, (x0 + 4, ty - 3), 0, 1.0, (0, 0, 255), 2)
    caminhos, a, k = [], 0, 0
    while a < H:
        b = min(H, a + altura)
        if b < H:
            livres = np.flatnonzero(~ocupado[a + altura // 2:b])
            if livres.size:
                b = a + altura // 2 + int(livres[-1])
            else:  # balão gigante: segue até o fim dele
                depois = np.flatnonzero(~ocupado[b:])
                b = b + int(depois[0]) if depois.size else H
        pag = marcada[a:b]
        s = largura / W
        pag = cv2.resize(pag, (largura, max(1, int(pag.shape[0] * s))), interpolation=cv2.INTER_AREA)
        p = os.path.join(pasta, f"{prefixo}{k:03d}.jpg")
        cv2.imwrite(p, pag, [cv2.IMWRITE_JPEG_QUALITY, qualidade])
        caminhos.append(p)
        a, k = b, k + 1
    return caminhos


def visao_geral(Q: np.ndarray, pasta: str, largura: int = 300, altura_folha: int = 7000) -> List[str]:
    """Tira inteira reduzida em colunas, pra IA entender a história e achar texto
    em inglês fora dos balões."""
    s = largura / Q.shape[1]
    peq = cv2.resize(Q, (largura, int(Q.shape[0] * s)), interpolation=cv2.INTER_AREA)
    caminhos, cols = [], []
    for y in range(0, peq.shape[0], altura_folha):
        c = peq[y:y + altura_folha]
        cols.append(np.pad(c, ((0, altura_folha - c.shape[0]), (0, 8), (0, 0)), constant_values=128))
    for k in range(0, len(cols), 5):
        p = os.path.join(pasta, f"visao{k // 5:02d}.jpg")
        cv2.imwrite(p, np.hstack(cols[k:k + 5]), [cv2.IMWRITE_JPEG_QUALITY, 80])
        caminhos.append(p)
    return caminhos
