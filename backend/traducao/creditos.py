# -*- coding: utf-8 -*-
"""Marca d'água + página de créditos dos capítulos traduzidos por IA: qual IA, qual
modelo e como foi feito. A marca vai discreta no rodapé da 1ª página; a página de
créditos entra no fim do capítulo.

`info` = {"motor": "Google Gemini", "modelo": "gemini-3.8-flash", "metodo": "ocr+paginas",
          "data": ISO}. Também gravado no registro da pasta (`.traducao_claude.json`).

Pra marcar os capítulos que já existiam: `python -m traducao.creditos` (pula os já marcados)."""
import io
import json
import os
import zipfile
from datetime import datetime, timezone
from typing import Optional

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

_FONTES = ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf")
_FONTES_B = ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf")
NOME_CREDITOS = "zz_creditos_traducao.jpg"  # ordena por último

METODOS = {
    "imagem": "A IA leu o texto em inglês direto das imagens e traduziu cada balão. "
              "Balões apagados e redesenhados automaticamente.",
    "ocr": "Texto em inglês lido por OCR local (RapidOCR). A IA traduziu o texto com o contexto "
           "da história (resumo e glossário dos capítulos anteriores). Balões redesenhados automaticamente.",
    "ocr+paginas": "Texto em inglês lido por OCR local (RapidOCR, na placa de vídeo). A IA traduziu "
                   "vendo as páginas com cada balão numerado (cena, quem fala, emoção) e o contexto da "
                   "história (resumo e glossário), no estilo das scans BR. Balões redesenhados automaticamente.",
    "ocr+revisao": "Texto em inglês lido por OCR local (RapidOCR). A IA traduziu com o contexto da história "
                   "(resumo e glossário) e depois revisou a própria tradução (sentido, nomes e termos). "
                   "Balões redesenhados automaticamente.",
    "ocr+paginas+revisao": "Texto em inglês lido por OCR local (RapidOCR, na placa de vídeo). A IA traduziu "
                           "vendo as páginas com cada balão numerado (cena, quem fala, emoção) e o contexto da "
                           "história, no estilo das scans BR, e depois uma segunda passada revisou a tradução "
                           "(sentido, nomes e termos, gênero e tratamento pela cena). Balões redesenhados "
                           "automaticamente."
}


def _fonte(tam: int, negrito: bool = False):
    for f in (_FONTES_B if negrito else _FONTES):
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def nome_modelo(info: dict) -> str:
    return f"{info.get('motor', 'IA')} ({info.get('modelo', '?')})"


def marca(img: np.ndarray, info: dict) -> np.ndarray:
    """Faixa discreta no canto de baixo da página (BGR)."""
    h, w = img.shape[:2]
    texto = f"Tradução por IA: {nome_modelo(info)}"
    f = _fonte(max(12, w // 52))
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert("RGBA")
    camada = Image.new("RGBA", pil.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    x0, y0, x1, y1 = d.textbbox((0, 0), texto, font=f)
    tw, th = x1 - x0, y1 - y0
    m = max(6, w // 120)
    bx1, by1 = w - m, h - m
    bx0, by0 = bx1 - tw - 2 * m, by1 - th - 2 * m
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=m, fill=(0, 0, 0, 140))
    d.text((bx0 + m - x0, by0 + m - y0), texto, font=f, fill=(255, 255, 255, 230))
    return cv2.cvtColor(np.array(Image.alpha_composite(pil, camada).convert("RGB")), cv2.COLOR_RGB2BGR)


def _quebrar(d, texto, fonte, largura):
    linhas, atual = [], ""
    for p in texto.split():
        t = (atual + " " + p).strip()
        if d.textlength(t, font=fonte) <= largura:
            atual = t
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def pagina(largura: int, info: dict) -> np.ndarray:
    """Página de créditos (BGR) com IA, modelo, método e data."""
    m = largura // 14
    t1, t2, t3 = _fonte(largura // 18, True), _fonte(largura // 30, True), _fonte(largura // 34)
    try:
        data = datetime.fromisoformat(info.get("data", "")).astimezone().strftime("%d/%m/%Y")
    except ValueError:
        data = ""
    blocos = [("TRADUÇÃO AUTOMÁTICA POR IA", t1, (255, 255, 255)),
              ("", t3, None),
              (f"IA: {info.get('motor', '?')}", t2, (130, 200, 255)),
              (f"Modelo: {info.get('modelo', '?')}", t2, (130, 200, 255)),
              ("", t3, None),
              ("Como foi feito:", t2, (255, 255, 255)),
              (METODOS.get(info.get("metodo"), info.get("metodo", "")), t3, (215, 215, 215)),
              ("", t3, None),
              ("Fonte em inglês: Asura Scans.", t3, (215, 215, 215)),
              ("Se a scan brasileira lançar este capítulo, ele é substituído pela versão dela.", t3, (215, 215, 215))]
    if data:
        blocos.append((f"Traduzido em {data}.", t3, (160, 160, 160)))
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    linhas = []
    for txt, f, cor in blocos:
        if not txt:
            linhas.append(("", f, cor))
            continue
        for l in _quebrar(tmp, txt, f, largura - 2 * m):
            linhas.append((l, f, cor))
    alt_linha = lambda f: int(f.size * 1.45)  # noqa: E731
    altura = 2 * m + sum(alt_linha(f) for _, f, _ in linhas)
    im = Image.new("RGB", (largura, max(altura, int(largura * 0.6))), (24, 24, 28))
    d = ImageDraw.Draw(im)
    y = m
    for l, f, cor in linhas:
        if l:
            d.text(((largura - d.textlength(l, font=f)) / 2, y), l, font=f, fill=cor)
        y += alt_linha(f)
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def _jpg(img: np.ndarray, qualidade: int = 95) -> bytes:
    prm = [cv2.IMWRITE_JPEG_QUALITY, qualidade]
    if hasattr(cv2, "IMWRITE_JPEG_SAMPLING_FACTOR"):
        prm += [cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
    return cv2.imencode(".jpg", img, prm)[1].tobytes()


def marcar_cbz(caminho: str, info: dict) -> bool:
    """Põe a marca na 1ª página e a página de créditos no fim de um .cbz já gravado.
    Não mexe nas outras páginas. False se já estava marcado."""
    with zipfile.ZipFile(caminho) as z:
        nomes = z.namelist()
        if NOME_CREDITOS in nomes:
            return False
        imgs = sorted(n for n in nomes if n.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
        if not imgs:
            return False
        primeira = cv2.imdecode(np.frombuffer(z.read(imgs[0]), np.uint8), cv2.IMREAD_COLOR)
        largura = primeira.shape[1]
        tmp = caminho + ".part"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED) as out:
            for n in nomes:
                if n == imgs[0]:
                    out.writestr(os.path.splitext(n)[0] + ".jpg", _jpg(marca(primeira, info)))
                else:
                    out.writestr(z.getinfo(n), z.read(n))
            out.writestr(NOME_CREDITOS, _jpg(pagina(largura, info)))
    os.replace(tmp, caminho)
    return True


def info_por_data(data_iso: str) -> dict:
    """Pra capítulos antigos (sem o campo no registro): deduz pela data em que foram feitos."""
    d = data_iso or ""
    if d < "2026-12-10T00:45:54+00:00":  # antes do OCR local: Claude lendo as imagens
        return {"motor": "Anthropic Claude", "modelo": "claude-opus-5-5", "metodo": "imagem", "data": d}
    if d < "2026-12-11T01:00:00+00:00":  # OCR local + Claude
        return {"motor": "Anthropic Claude", "modelo": "claude-opus-5-5", "metodo": "ocr", "data": d}
    if d < "2026-12-11T03:09:31+00:00":  # Gemini, só texto
        return {"motor": "Google Gemini", "modelo": "gemini-3.8-flash", "metodo": "ocr", "data": d}
    return {"motor": "Google Gemini", "modelo": "gemini-3.8-flash", "metodo": "ocr+paginas", "data": d}


def marcar_existentes(raiz: str = "D:/Manhwas") -> dict:
    from . import pipeline
    feitos, pulados, erros = 0, 0, []
    for nome_pasta in sorted(os.listdir(raiz)):
        pasta = os.path.join(raiz, nome_pasta)
        if not os.path.exists(os.path.join(pasta, pipeline.REGISTRO)):
            continue
        reg = pipeline.ler_registro(pasta)
        for arq, e in list(reg["arquivos"].items()):
            caminho = os.path.join(pasta, arq)
            if e.get("creditos") or not os.path.exists(caminho):
                pulados += 1
                continue
            info = {k: e[k] for k in ("motor", "modelo", "metodo") if k in e} or info_por_data(e.get("data"))
            info.setdefault("data", e.get("data", ""))
            try:
                marcar_cbz(caminho, info)
            except Exception as exc:
                erros.append(f"{nome_pasta}/{arq}: {exc}")
                continue
            with pipeline._trava_registro:
                reg = pipeline.ler_registro(pasta)
                if arq in reg["arquivos"]:
                    reg["arquivos"][arq].update(info, creditos=True, tamanho=os.path.getsize(caminho))
                    pipeline.gravar_registro(pasta, reg)
            feitos += 1
            print(f"marcado: {nome_pasta[:40]} / {arq} ({nome_modelo(info)}, {info['metodo']})", flush=True)
    return {"marcados": feitos, "pulados": pulados, "erros": erros}


if __name__ == "__main__":
    print(json.dumps(marcar_existentes(), ensure_ascii=False, indent=1))
