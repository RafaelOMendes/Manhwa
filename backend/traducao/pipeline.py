# -*- coding: utf-8 -*-
"""Traduz UM capítulo da Asura (inglês) para português e grava o .cbz na pasta
do manhwa. Os capítulos traduzidos ficam registrados em `.traducao_claude.json`
na mesma pasta (com o tamanho do arquivo): assim dá pra saber quais vieram do
Claude e trocar pelo do Telegram quando ele postar."""
import io
import json
import os
import re
import shutil
import tempfile
import zipfile
from datetime import datetime, timezone
from xml.sax.saxutils import escape

import cv2
import numpy as np
from PIL import Image

from . import asura, deteccao, diagramacao, ia

REGISTRO = ".traducao_claude.json"
MARCA = "Tradução Claude (Asura EN)"


def numero_capitulo(nome: str):
    m = re.search(r'(?:cap(?:[ií]tulo)?\.?\s*|chapter\s*|ch\.?\s*|ep\.?\s*|#)(\d+(?:\.\d+)?)', nome, re.I)
    if m:
        return float(m.group(1))
    nums = re.findall(r'(\d+(?:\.\d+)?)', nome)
    return float(nums[-1]) if nums else None


def ler_registro(pasta: str) -> dict:
    p = os.path.join(pasta, REGISTRO)
    try:
        with open(p, encoding="utf-8") as f:
            r = json.load(f)
    except (OSError, ValueError):
        r = {}
    r.setdefault("arquivos", {})
    r.setdefault("glossario", {})
    r.setdefault("resumo", "")
    return r


def gravar_registro(pasta: str, reg: dict):
    p = os.path.join(pasta, REGISTRO)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def capitulos_locais(pasta: str) -> dict:
    """{número: nome do arquivo} dos .cbz da pasta."""
    saida = {}
    if not os.path.isdir(pasta):
        return saida
    for f in os.listdir(pasta):
        if f.lower().endswith(".cbz"):
            n = numero_capitulo(f)
            if n is not None:
                saida[n] = f
    return saida


def nome_arquivo(pasta: str, n: float) -> str:
    """Segue o padrão de nome que a pasta já usa ("Capítulo N" ou "Chapter N")."""
    num = str(int(n)) if float(n).is_integer() else str(n)
    nomes = [f for f in os.listdir(pasta) if f.lower().endswith(".cbz")] if os.path.isdir(pasta) else []
    ingles = sum(1 for f in nomes if f.lower().startswith("chapter"))
    return f"Chapter {num}.cbz" if ingles > len(nomes) / 2 else f"Capítulo {num}.cbz"


def limpar_apos_telegram(pasta: str) -> list:
    """Depois do download do Telegram: o capítulo que o Claude traduziu e que o
    Telegram também tem sai (o do Telegram fica). Devolve os removidos."""
    reg = ler_registro(pasta)
    if not reg["arquivos"]:
        return []
    locais = {}
    for f in os.listdir(pasta):
        if f.lower().endswith(".cbz"):
            locais.setdefault(numero_capitulo(f), []).append(f)
    removidos = []
    for nome, info in list(reg["arquivos"].items()):
        caminho = os.path.join(pasta, nome)
        if not os.path.exists(caminho):
            reg["arquivos"].pop(nome)
            continue
        if os.path.getsize(caminho) != info.get("tamanho"):
            reg["arquivos"].pop(nome)  # o Telegram já sobrescreveu com o dele
            removidos.append(nome)
            continue
        outros = [f for f in locais.get(numero_capitulo(nome), []) if f != nome]
        if outros:
            os.remove(caminho)
            reg["arquivos"].pop(nome)
            removidos.append(nome)
    gravar_registro(pasta, reg)
    return removidos


def _comicinfo(pasta: str, serie: str, n: float, url: str) -> str:
    num = str(int(n)) if float(n).is_integer() else str(n)
    base = None
    for f in sorted(os.listdir(pasta), key=lambda x: numero_capitulo(x) or 0, reverse=True):
        if f.lower().endswith(".cbz"):
            try:
                with zipfile.ZipFile(os.path.join(pasta, f)) as z:
                    if "ComicInfo.xml" in z.namelist():
                        base = z.read("ComicInfo.xml").decode("utf-8", "replace")
                        break
            except (OSError, zipfile.BadZipFile):
                continue
    if base and "<Title>" in base:
        base = re.sub(r"<Title>.*?</Title>", f"<Title>Capítulo {num}</Title>", base, flags=re.S)
        base = re.sub(r"<Number>.*?</Number>", f"<Number>{num}</Number>", base, flags=re.S)
        base = re.sub(r"<Web>.*?</Web>", f"<Web>{escape(url)}</Web>", base, flags=re.S)
        base = re.sub(r"(<mh:SourceMihon[^>]*>).*?(</mh:SourceMihon>)", rf"\g<1>{MARCA}\g<2>", base, flags=re.S)
        return base
    return ("<?xml version='1.0' encoding='UTF-8' ?>\n<ComicInfo>\n"
            f"  <Title>Capítulo {num}</Title>\n  <Series>{escape(serie)}</Series>\n"
            f"  <Number>{num}</Number>\n  <Web>{escape(url)}</Web>\n  <Notes>{MARCA}</Notes>\n</ComicInfo>\n")


def traduzir_capitulo(titulo: str, pasta: str, slug: str, n: float, progresso=None) -> dict:
    """Baixa, traduz, diagrama e grava. Devolve {arquivo, falas, log}."""
    def passo(t):
        if progresso:
            progresso(t)
    passo("baixando páginas da Asura")
    urls = asura.paginas(slug, n)
    if not urls:
        raise RuntimeError("capítulo sem páginas na Asura")
    imgs = []
    for u in urls:
        im = Image.open(io.BytesIO(asura.baixar_imagem(u))).convert("RGB")
        imgs.append(cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR))
    Q, limites = deteccao.montar_tira(imgs)
    del imgs
    passo("achando os balões")
    blocos = deteccao.detectar_blocos(Q)
    reg = ler_registro(pasta)
    with tempfile.TemporaryDirectory(prefix="manhwa_trad_") as tmp:
        folhas = deteccao.folhas_de_leitura(Q, blocos, tmp)
        passo(f"traduzindo {len(blocos)} falas com a IA")
        num = str(int(n)) if float(n).is_integer() else str(n)
        out = ia.traduzir(titulo, num, folhas, reg["glossario"], reg.get("resumo", ""), tmp)
    itens = {}
    for it in out.get("itens", []):
        try:
            itens[int(it["id"])] = (str(it.get("texto") or ""), it.get("estilo") or "n")
        except (KeyError, ValueError, TypeError):
            continue
    passo("diagramando")
    log = diagramacao.diagramar(Q, blocos, itens)
    os.makedirs(pasta, exist_ok=True)
    nome = nome_arquivo(pasta, n)
    destino = os.path.join(pasta, nome)
    url = f"{asura.BASE}/comics/{slug}/chapter/{num}"
    prm = [cv2.IMWRITE_JPEG_QUALITY, 95]
    if hasattr(cv2, "IMWRITE_JPEG_SAMPLING_FACTOR"):
        prm += [cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
    tmp_cbz = destino + ".part"
    with zipfile.ZipFile(tmp_cbz, "w", zipfile.ZIP_STORED) as z:
        k = 0
        for a, b in zip(limites[:-1], limites[1:]):
            if b <= a:
                continue
            k += 1
            ok, buf = cv2.imencode(".jpg", Q[a:b], prm)
            z.writestr(f"{k:03d}.jpg", buf.tobytes())
        z.writestr("ComicInfo.xml", _comicinfo(pasta, titulo, n, url).encode("utf-8"))
    os.replace(tmp_cbz, destino)
    reg = ler_registro(pasta)
    reg["arquivos"][nome] = {"cap": n, "slug": slug, "tamanho": os.path.getsize(destino),
                             "data": datetime.now(timezone.utc).isoformat(), "falas": len(itens)}
    for g in out.get("glossario", []) or []:
        if g.get("en") and g.get("pt"):
            reg["glossario"][g["en"]] = g["pt"]
    if len(reg["glossario"]) > 150:
        reg["glossario"] = dict(list(reg["glossario"].items())[-150:])
    reg["resumo"] = out.get("resumo") or reg.get("resumo", "")
    gravar_registro(pasta, reg)
    return {"arquivo": nome, "falas": len(itens), "log": log}
