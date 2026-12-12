# -*- coding: utf-8 -*-
"""Detecção dos textos com o RapidOCR (posição exata de cada LINHA, em qualquer fundo: balão,
narração colorida sobre a arte, janela de sistema) + a IA (Gemini) olhando a página com as linhas
numeradas: junta as linhas de cada balão numa fala só, corrige a leitura, diz o tipo e aponta
texto que ficou sem linha. Sem IA, junta as linhas por proximidade.

Devolve no mesmo formato do detector antigo (`deteccao.detectar_blocos` + `ocr.ler_blocos`):
blocos = [[x0, y0, x1, y1, escuro]], falas = [{id, en, conf, alt, escuro, duvida, tipo}]."""
import os
from typing import List, Optional, Tuple

import cv2
import numpy as np

from . import ocr

FATIA = 1600       # altura de cada pedaço lido pelo RapidOCR
SOBRA = 250        # sobreposição entre pedaços (linha cortada no meio)
VAO = 70          # distância mínima do corte de página até um texto
PAGINA_IA = 3600   # altura de cada "página" mandada pra IA (sem linha nenhuma: não manda)


def _linhas(Q: np.ndarray) -> List[dict]:
    """Todas as linhas de texto da tira: {x0,y0,x1,y1,txt,conf}."""
    eng = ocr._motor()
    H = Q.shape[0]
    linhas = []
    y = 0
    while y < H:
        b = min(H, y + FATIA)
        crop = np.ascontiguousarray(Q[y:b])
        with ocr._trava_gpu:
            r = eng(crop, use_rec=True, use_cls=False)
        for box, txt, sc in zip(r.boxes if r.boxes is not None else [], r.txts or [], r.scores or []):
            x0, x1 = int(box[:, 0].min()), int(box[:, 0].max())
            y0, y1 = int(box[:, 1].min()) + y, int(box[:, 1].max()) + y
            if y > 0 and y0 < y + SOBRA // 2:   # já pego no pedaço anterior
                continue
            if b < H and y1 > b - SOBRA // 2:   # vai ser pego inteiro no próximo
                continue
            if not txt.strip() or (y1 - y0) < 8:
                continue
            linhas.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1, "txt": txt.strip(), "conf": float(sc)})
        if b >= H:
            break
        y = b - SOBRA
    linhas.sort(key=lambda l: (l["y0"], l["x0"]))
    return linhas


def _escuro(Q: np.ndarray, r) -> int:
    x0, y0, x1, y1 = r
    sub = Q[max(0, y0 - 6):y1 + 6, max(0, x0 - 6):x1 + 6]
    if sub.size == 0:
        return 0
    return int((sub.max(axis=2) < 60).sum() > (sub.min(axis=2) > 200).sum())


def _agrupar_sem_ia(linhas: List[dict]) -> List[List[int]]:
    """Junta linhas vizinhas (mesmo balão): uma embaixo da outra, centros perto."""
    grupos: List[List[int]] = []
    for i, l in enumerate(linhas):
        h = l["y1"] - l["y0"]
        cx = (l["x0"] + l["x1"]) / 2
        for g in grupos:
            u = linhas[g[-1]]
            hu = u["y1"] - u["y0"]
            ux = (u["x0"] + u["x1"]) / 2
            if 0 <= l["y0"] - u["y1"] <= 0.9 * max(h, hu) and abs(cx - ux) < 0.6 * max(u["x1"] - u["x0"], l["x1"] - l["x0"]) \
                    and 0.6 <= h / max(1, hu) <= 1.6:
                g.append(i)
                break
        else:
            grupos.append([i])
    return grupos


PROMPT = """A imagem é um trecho de um manhwa (webtoon) em inglês. Um OCR achou as LINHAS de texto marcadas com retângulos vermelhos numerados (#n). Lista do OCR:
{linhas}

Tarefa:
1. Agrupe as linhas por TEXTO: todas as linhas do mesmo balão/caixa/narração formam UM texto (na ordem de leitura). Balões diferentes = textos diferentes, mesmo encostados. Linha que não é texto (desenho lido como letra) fica de fora.
2. Para cada texto: "linhas" (os #n), "en" (o texto completo como está escrito na imagem, com a leitura corrigida), "tipo": "balao", "narracao", "sistema" (janela/caixa de jogo), "cenario" (placa, livro, tela) ou "sfx" (efeito sonoro/onomatopeia desenhada).
3. Em "faltando" liste texto que aparece na imagem mas NÃO tem retângulo: "en", "tipo" e "box" [ymin, xmin, ymax, xmax] aproximado em coordenadas 0–1000 da imagem.

{regras}
RESPONDA SÓ COM UM JSON (sem texto antes ou depois): {{"textos": [{{"linhas": [0, 1], "en": "...", "tipo": "balao"}}], "faltando": [{{"en": "...", "tipo": "narracao", "box": [0, 0, 0, 0]}}]}}"""


def _validar(out: dict) -> dict:
    textos = []
    for t in (out or {}).get("textos") or []:
        try:
            textos.append({"linhas": [int(x) for x in t.get("linhas") or []], "en": str(t.get("en") or "").strip(),
                           "tipo": str(t.get("tipo") or "balao")})
        except (TypeError, ValueError):
            continue
    falt = []
    for t in (out or {}).get("faltando") or []:
        try:
            b = [int(v) for v in t["box"]][:4]
            if len(b) == 4:
                falt.append({"en": str(t.get("en") or "").strip(), "tipo": str(t.get("tipo") or "balao"), "box": b})
        except (KeyError, TypeError, ValueError):
            continue
    if not textos and not falt:
        raise ValueError("a IA não devolveu nenhum texto")
    return {"textos": textos, "faltando": falt}


def _agrupar_ia(Q: np.ndarray, linhas: List[dict], tmp: str, prefixo: str, regras: str = "") -> Optional[List[dict]]:
    """Grupos [{linhas: [idx], en, tipo}] e textos faltando [{box px, en, tipo}] por página. None se a IA falhar."""
    from . import ia
    H, W = Q.shape[:2]
    resultado = []
    a = 0
    k = 0
    while a < H:
        b = min(H, a + PAGINA_IA)
        # corta num vão sem texto (≥ VAO px longe de qualquer linha), senão um balão de várias linhas
        # fica metade em cada página e vira duas falas
        if b < H:
            for _ in range(200):
                perto = [l for l in linhas if l["y0"] - VAO < b < l["y1"] + VAO]
                if not perto:
                    break
                b = max(l["y1"] for l in perto) + VAO
            b = min(H, b)
        idx = [i for i, l in enumerate(linhas) if l["y0"] >= a and l["y1"] <= b]
        pag = np.ascontiguousarray(Q[a:b]).copy()
        local = {}
        for n, i in enumerate(idx):
            l = linhas[i]
            local[n] = i
            cv2.rectangle(pag, (l["x0"], l["y0"] - a), (l["x1"], l["y1"] - a), (0, 0, 255), 2)
            cv2.putText(pag, f"#{n}", (max(0, l["x0"] - 2), max(14, l["y0"] - a - 4)), 0, 0.6, (0, 0, 255), 2)
        if not idx:  # trecho sem texto (só arte): não gasta pedido
            a, k = b, k + 1
            continue
        arq = os.path.join(tmp, f"{prefixo}det_{k}.jpg")
        cv2.imwrite(arq, pag, [cv2.IMWRITE_JPEG_QUALITY, 85])
        lista = "\n".join(f"#{n}: {linhas[i]['txt']}" for n, i in local.items()) or "(nenhuma linha)"
        try:
            out = ia._gerar_json(PROMPT.format(linhas=lista, regras=regras), [arq], _validar)
        except Exception as exc:
            print(f"⚠️ detecção pela IA falhou no trecho {a}-{b} ({str(exc)[:120]})")
            return None
        finally:
            try:
                os.remove(arq)
            except OSError:
                pass
        usados = set()
        for t in out["textos"]:
            ls = [local[n] for n in t["linhas"] if n in local and local[n] not in usados]
            if not ls:
                continue
            usados.update(ls)
            resultado.append({"linhas": ls, "en": t["en"], "tipo": t["tipo"]})
        h = b - a
        for f in out["faltando"]:
            y0, x0, y1, x1 = f["box"]
            resultado.append({"box": [int(x0 * W / 1000), a + int(y0 * h / 1000), int(x1 * W / 1000), a + int(y1 * h / 1000)],
                              "en": f["en"], "tipo": f["tipo"], "aproximado": True})
        a, k = b, k + 1
    return resultado


def detectar(Q: np.ndarray, tmp: str, prefixo: str = "", usar_ia: bool = True, obra: str = "") -> Tuple[List[list], List[dict]]:
    linhas = _linhas(Q)
    regras = ""
    if obra:
        try:
            from . import calibracao
            regras = calibracao.regras_txt(obra, "ocr")
        except Exception:
            pass
    grupos = _agrupar_ia(Q, linhas, tmp, prefixo, regras) if usar_ia else None
    if grupos is None:
        grupos = [{"linhas": g, "en": " ".join(linhas[i]["txt"] for i in g), "tipo": "balao"}
                  for g in _agrupar_sem_ia(linhas)]
    itens = []
    for g in grupos:
        if g.get("box"):
            r = g["box"]
            alt = 0
        else:
            ls = [linhas[i] for i in g["linhas"]]
            r = [min(l["x0"] for l in ls), min(l["y0"] for l in ls), max(l["x1"] for l in ls), max(l["y1"] for l in ls)]
            alt = float(np.median([l["y1"] - l["y0"] for l in ls]))
        if r[2] <= r[0] or r[3] <= r[1]:
            continue
        itens.append((r, g, alt))
    itens.sort(key=lambda x: (x[0][1], x[0][0]))
    blocos, falas = [], []
    for i, (r, g, alt) in enumerate(itens):
        esc = _escuro(Q, r)
        blocos.append([int(r[0]), int(r[1]), int(r[2]), int(r[3]), esc])
        falas.append({"id": i, "en": g["en"], "conf": 1.0, "alt": round(alt, 1), "escuro": bool(esc),
                      "duvida": bool(g.get("aproximado")), "tipo": g["tipo"]})
    return blocos, falas
