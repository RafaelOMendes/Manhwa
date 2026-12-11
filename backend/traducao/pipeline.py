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
from typing import Optional
from xml.sax.saxutils import escape

import cv2
import numpy as np
from PIL import Image

import threading

from . import asura, creditos, deteccao, diagramacao, ia, nota_diagramacao, ocr, perfil_br, referencia

REGISTRO = ".traducao_claude.json"
# Imagem final: JPEG 95 sem subamostragem de cor (4:4:4), resolução original — igual ao 100 a olho, metade do tamanho.
QUALIDADE_JPG = int(os.environ.get("TRADUCAO_QUALIDADE_JPG", "95"))
# Manda as páginas (com os balões numerados) pra IA ver o contexto da cena.
COM_PAGINAS = os.environ.get("TRADUCAO_PAGINAS", "1") != "0"
MARCA = "Tradução Claude (Asura EN)"
_trava_registro = threading.Lock()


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


def _baixar_tira(slug: str, n: float):
    urls = asura.paginas(slug, n)
    if not urls:
        raise RuntimeError("capítulo sem páginas na Asura")
    imgs = []
    for u in urls:
        im = Image.open(io.BytesIO(asura.baixar_imagem(u))).convert("RGB")
        imgs.append(cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR))
    return deteccao.montar_tira(imgs)


def _num(n: float) -> str:
    return str(int(n)) if float(n).is_integer() else str(n)


def _gravar_cbz(titulo: str, pasta: str, slug: str, n: float, Q, limites, falas: int,
                info: Optional[dict] = None) -> str:
    os.makedirs(pasta, exist_ok=True)
    nome = nome_arquivo(pasta, n)
    destino = os.path.join(pasta, nome)
    url = f"{asura.BASE}/comics/{slug}/chapter/{_num(n)}"
    prm = [cv2.IMWRITE_JPEG_QUALITY, QUALIDADE_JPG]
    if hasattr(cv2, "IMWRITE_JPEG_SAMPLING_FACTOR"):
        prm += [cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
    tmp_cbz = destino + ".part"
    with zipfile.ZipFile(tmp_cbz, "w", zipfile.ZIP_STORED) as z:
        k = 0
        for a, b in zip(limites[:-1], limites[1:]):
            if b <= a:
                continue
            k += 1
            pag = Q[a:b]
            if k == 1 and info:  # marca d'água: qual IA/modelo traduziu
                pag = creditos.marca(pag, info)
            ok, buf = cv2.imencode(".jpg", pag, prm)
            z.writestr(f"{k:03d}.jpg", buf.tobytes())
        if info:  # página de créditos no fim (IA, modelo, como foi feito)
            ok, buf = cv2.imencode(".jpg", creditos.pagina(Q.shape[1], info), prm)
            z.writestr(creditos.NOME_CREDITOS, buf.tobytes())
        z.writestr("ComicInfo.xml", _comicinfo(pasta, titulo, n, url).encode("utf-8"))
    os.replace(tmp_cbz, destino)
    with _trava_registro:
        reg = ler_registro(pasta)
        reg["arquivos"][nome] = {"cap": n, "slug": slug, "tamanho": os.path.getsize(destino),
                                 "data": datetime.now(timezone.utc).isoformat(), "falas": falas,
                                 **({k: info[k] for k in ("motor", "modelo", "metodo", "diagramacao") if k in info} if info else {}),
                                 "creditos": bool(info)}
        gravar_registro(pasta, reg)
    return nome


def _contexto(pasta: str, out: dict):
    """Junta o glossário e o resumo que a IA devolveu ao registro da pasta."""
    with _trava_registro:
        reg = ler_registro(pasta)
        for g in out.get("glossario", []) or []:
            if g.get("en") and g.get("pt"):
                reg["glossario"][g["en"]] = g["pt"]
        if len(reg["glossario"]) > 150:
            reg["glossario"] = dict(list(reg["glossario"].items())[-150:])
        reg["resumo"] = out.get("resumo") or reg.get("resumo", "")
        gravar_registro(pasta, reg)


def _itens(lista) -> dict:
    itens = {}
    for it in lista or []:
        try:
            itens[int(it["id"])] = (str(it.get("texto") or ""), it.get("estilo") or "n")
        except (KeyError, ValueError, TypeError):
            continue
    return itens


# ---------------------------------------------------------------- modo OCR (padrão)
# Lê o inglês localmente e manda só texto (e a imagem das falas duvidosas) pro
# Claude, vários capítulos por chamada. Baixar/ler/diagramar roda em threads
# enquanto a IA traduz o lote anterior.

def modo() -> str:
    m = os.environ.get("TRADUCAO_MODO", "ocr")
    return "ocr" if m == "ocr" and ocr.disponivel() else "imagem"


def preparar(slug: str, n: float, tmp: str) -> dict:
    """Baixa, acha os balões e lê o inglês. A tira fica num .npy (libera a memória)."""
    Q, limites = _baixar_tira(slug, n)
    blocos = deteccao.detectar_blocos(Q)
    falas = ocr.ler_blocos(Q, blocos)
    duvidas = [f["id"] for f in falas if f["duvida"]]
    num = _num(n)
    folhas = deteccao.folhas_de_leitura(Q, blocos, tmp, prefixo=f"c{num}_", ids=duvidas,
                                         altura_max=240) if duvidas else []
    # páginas com os balões numerados: a IA vê a cena (quem fala, emoção, ação)
    paginas = deteccao.paginas_contexto(Q, blocos, tmp, prefixo=f"c{num}_pag") if COM_PAGINAS else []
    caminho = os.path.join(tmp, f"tira_{num}.npy")
    np.save(caminho, Q)
    return {"n": n, "num": num, "tira": caminho, "limites": limites, "blocos": blocos, "falas": falas,
            "base": ocr.tamanho_relativo(falas), "folhas": folhas, "paginas": paginas}


def finalizar(titulo: str, pasta: str, slug: str, prep: dict, itens: dict, info: Optional[dict] = None) -> dict:
    Q = np.load(prep["tira"])
    metricas = {}
    perfil = perfil_br.de(titulo)  # padrão das scans BR (tamanho da letra, quanto do balão ocupa)
    log = diagramacao.diagramar(Q, prep["blocos"], itens, metricas, perfil)
    try:  # nota de diagramação (inglês sobrando, não coube, fora do balão, centro, tamanho, padrão da scan)
        nota = nota_diagramacao.avaliar(Q, prep["blocos"], itens, metricas, perfil=perfil)
        nota["problemas"] = nota["problemas"][:15]
    except Exception as exc:
        nota = {"erro": str(exc)[:200]}
    del metricas
    info = dict(info or {}, data=datetime.now(timezone.utc).isoformat(), diagramacao=nota)
    nome = _gravar_cbz(titulo, pasta, slug, prep["n"], Q, prep["limites"], len(itens), info)
    del Q
    try:
        os.remove(prep["tira"])
    except OSError:
        pass
    return {"cap": prep["n"], "arquivo": nome, "falas": len(itens), "log": log,
            "nota_diagramacao": nota.get("nota"), "graves": nota.get("graves")}


def exemplos_da_scan(pasta: str, slug: str, passo=None) -> list:
    """Pares inglês → tradução da scan BR (do último capítulo BR da pasta), pro
    prompt copiar nomes/termos/tom. Calcula uma vez e guarda no registro."""
    reg = ler_registro(pasta)
    if "exemplos" in reg:
        return reg["exemplos"]
    exemplos, caps = [], []
    try:
        locais = capitulos_locais(pasta)
        caps = referencia.capitulos_br(locais, set(reg["arquivos"]), asura.capitulos(slug))
        for cap in sorted(caps):
            if passo:
                passo(f"aprendendo o estilo da scan BR (cap. {_num(cap)})")
            exemplos += referencia.extrair(os.path.join(pasta, locais[cap]), slug, cap,
                                           obra=os.path.basename(pasta))
    except Exception as exc:  # sem exemplos a tradução segue (só com as regras do prompt)
        from error_logger import log_error
        log_error(exc, context="Tradução: exemplos da scan BR")
        return []
    with _trava_registro:
        reg = ler_registro(pasta)
        reg["exemplos"], reg["exemplos_caps"] = exemplos, caps
        gravar_registro(pasta, reg)
    return exemplos


def _lotes(preps_iter, max_falas: int, max_caps: int):
    lote, falas = [], 0
    for p in preps_iter:
        if lote and (falas + len(p["falas"]) > max_falas or len(lote) >= max_caps):
            yield lote
            lote, falas = [], 0
        lote.append(p)
        falas += len(p["falas"])
    if lote:
        yield lote


def traduzir_capitulos(titulo: str, pasta: str, slug: str, nums: list, progresso=None,
                       ao_terminar=None, continuar=None) -> list:
    """Traduz vários capítulos em ordem, em lotes (contexto passa de um lote pro outro).
    `ao_terminar(resultado)` é chamado a cada capítulo gravado; `continuar()` False = para
    antes do próximo lote. Erro de IA sobe (o job decide se é bloqueio)."""
    from concurrent.futures import ThreadPoolExecutor

    def passo(t):
        if progresso:
            progresso(t)
    if modo() != "ocr":
        feitos = []
        for n in nums:
            if continuar and not continuar():
                break
            r = traduzir_capitulo(titulo, pasta, slug, n, progresso)
            r["cap"] = n
            feitos.append(r)
            if ao_terminar:
                ao_terminar(r)
        return feitos
    max_falas = int(os.environ.get("TRADUCAO_LOTE_FALAS", "700"))
    # com as páginas junto o pedido fica pesado: menos capítulos por lote
    max_caps = int(os.environ.get("TRADUCAO_LOTE_CAPS", "2" if COM_PAGINAS else "5"))
    preparo = int(os.environ.get("TRADUCAO_THREADS_PREPARO", "2"))
    feitos = []
    with tempfile.TemporaryDirectory(prefix="manhwa_trad_") as tmp, \
            ThreadPoolExecutor(preparo) as pool_prep, ThreadPoolExecutor(2) as pool_fim:
        # preparo adiantado, mas no máximo ~2 lotes à frente (cada tira ocupa disco)
        futuros = [pool_prep.submit(preparar, slug, n, tmp) for n in nums[:max_caps * 2]]
        resto = list(nums[max_caps * 2:])

        def preps():
            while futuros:
                f = futuros.pop(0)
                if resto:
                    futuros.append(pool_prep.submit(preparar, slug, resto.pop(0), tmp))
                passo(f"lendo os balões (OCR) — {len(feitos)}/{len(nums)} prontos")
                yield f.result()
        pendentes = []
        exemplos = exemplos_da_scan(pasta, slug, passo)
        try:
            for lote in _lotes(preps(), max_falas, max_caps):
                if continuar and not continuar():
                    break
                reg = ler_registro(pasta)
                caps = ", ".join(p["num"] for p in lote)
                duv = sum(len(p["folhas"]) for p in lote)
                passo(f"traduzindo cap. {caps} ({sum(len(p['falas']) for p in lote)} falas, {duv} imagem(ns))")
                out = ia.traduzir_lote(titulo, lote, reg["glossario"], reg.get("resumo", ""), tmp, exemplos)
                por_cap = {str(c.get("capitulo")).strip(): c.get("itens") for c in out.get("capitulos", [])}
                _contexto(pasta, out)
                for p in lote:
                    itens = _itens(por_cap.get(p["num"]))
                    if not itens and p["falas"]:
                        raise RuntimeError(f"a IA não devolveu o capítulo {p['num']}")
                    pendentes.append(pool_fim.submit(finalizar, titulo, pasta, slug, p, itens, out.get("_ia")))
                while pendentes and pendentes[0].done():
                    r = pendentes.pop(0).result()
                    feitos.append(r)
                    if ao_terminar:
                        ao_terminar(r)
        finally:
            for f in futuros:
                f.cancel()
            for f in pendentes:
                try:
                    r = f.result()
                except Exception as exc:  # não esconde o erro original (se houver)
                    from error_logger import log_error
                    log_error(exc, context="Tradução: gravar capítulo")
                    continue
                feitos.append(r)
                if ao_terminar:
                    ao_terminar(r)
    return feitos


# ---------------------------------------------------------------- modo imagem (antigo)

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
    prm = [cv2.IMWRITE_JPEG_QUALITY, QUALIDADE_JPG]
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
    info = dict(ia.ultimo_uso(), metodo="imagem", data=datetime.now(timezone.utc).isoformat())
    creditos.marcar_cbz(destino, info)
    reg = ler_registro(pasta)
    reg["arquivos"][nome] = {"cap": n, "slug": slug, "tamanho": os.path.getsize(destino),
                             "data": info["data"], "falas": len(itens), "motor": info.get("motor"),
                             "modelo": info.get("modelo"), "metodo": "imagem", "creditos": True}
    for g in out.get("glossario", []) or []:
        if g.get("en") and g.get("pt"):
            reg["glossario"][g["en"]] = g["pt"]
    if len(reg["glossario"]) > 150:
        reg["glossario"] = dict(list(reg["glossario"].items())[-150:])
    reg["resumo"] = out.get("resumo") or reg.get("resumo", "")
    gravar_registro(pasta, reg)
    return {"arquivo": nome, "falas": len(itens), "log": log}
