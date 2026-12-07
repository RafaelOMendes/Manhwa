# -*- coding: utf-8 -*-
"""Tradução com modelos locais (Ollama), sem gastar tokens do Claude.

Duas etapas, cada uma com o modelo mais adequado:
1. leitura: um modelo de visão lê o inglês de CADA recorte de balão e diz o estilo
   (n normal, s grito, g grito enorme/desespero, x não é texto a traduzir);
2. tradução: um modelo de texto traduz o capítulo em lotes, com as falas
   anteriores como contexto, o glossário da obra e o resumo do capítulo anterior.

Devolve o mesmo formato do `ia.traduzir` ({itens, glossario, resumo}), então o
resto do pipeline (diagramação, .cbz) não muda.

Config (variáveis de ambiente):
  OLLAMA_URL                  (padrão http://127.0.0.1:11434)
  TRADUCAO_LOCAL_VISAO        modelo de leitura   (padrão qwen3-vl:8b)
  TRADUCAO_LOCAL_TRADUTOR     modelo de tradução  (padrão gemma4:12b)
"""
import base64
import json
import os
import time
import urllib.error
import urllib.request
from typing import Dict, List, Tuple

import cv2
import numpy as np

URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
VISAO = os.environ.get("TRADUCAO_LOCAL_VISAO", "qwen3-vl:8b")
TRADUTOR = os.environ.get("TRADUCAO_LOCAL_TRADUTOR", "gemma4:12b")
LOTE = 30


def _chat(modelo: str, prompt: str, imagem: bytes = None, schema: dict = None,
          temperatura: float = 0.2, timeout: int = 900, max_tokens: int = 4096) -> str:
    msg = {"role": "user", "content": prompt}
    if imagem is not None:
        msg["images"] = [base64.b64encode(imagem).decode()]
    corpo = {"model": modelo, "messages": [msg], "stream": False,
             "options": {"temperature": temperatura, "num_ctx": 16384,
                         # teto: às vezes o modelo entra em laço e gera até estourar
                         "num_predict": max_tokens, "repeat_penalty": 1.1},
             "keep_alive": "10m"}
    if schema:
        corpo["format"] = schema
    # Modelos com "thinking" (qwen3-vl, gemma4) gastam dezenas de segundos
    # raciocinando por balão; aqui não ajuda. Quem não suporta recusa o campo (400).
    if modelo not in _SEM_THINK:
        corpo["think"] = False
    req = urllib.request.Request(f"{URL}/api/chat", data=json.dumps(corpo).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())["message"]["content"]
    except urllib.error.HTTPError as exc:
        if exc.code == 400 and "think" in corpo:
            _SEM_THINK.add(modelo)
            return _chat(modelo, prompt, imagem, schema, temperatura, timeout, max_tokens)
        raise


_SEM_THINK = set()


def _json(texto: str) -> dict:
    ini, fim = texto.find("{"), texto.rfind("}")
    return json.loads(texto[ini:fim + 1]) if ini >= 0 and fim > ini else {}


# ---------------------------------------------------------------- 1. leitura
SCHEMA_LEITURA = {
    "type": "object",
    "properties": {"texto": {"type": "string"},
                   "estilo": {"type": "string", "enum": ["n", "s", "g", "x"]}},
    "required": ["texto", "estilo"],
}

PROMPT_LEITURA = """This is a crop of a speech bubble / caption from an English manhwa (webtoon).
Transcribe EXACTLY the English text in it, joining the lines with spaces (keep CAPS, "...", "?!", stutters like "W-WAIT").
"estilo": "n" normal speech; "s" shouting / bold-italic; "g" HUGE letters or desperate/stuttering scream;
"x" if it is NOT text to translate (no English text, Korean letters, watermark, scan credits, ads, only punctuation like "......" — then put that punctuation in "texto").
Answer only the JSON."""


def _recorte_png(Q: np.ndarray, bloco: list) -> bytes:
    H, W = Q.shape[:2]
    x0, y0, x1, y1 = bloco[:4]
    m = 25
    c = Q[max(0, y0 - m):min(H, y1 + m), max(0, x0 - m):min(W, x1 + m)]
    if c.shape[1] < 260:  # letra pequena lê melhor ampliada
        s = 260 / c.shape[1]
        c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    return cv2.imencode(".png", c)[1].tobytes()


def ler_falas(Q: np.ndarray, blocos: List[list], modelo: str = None, progresso=None) -> Dict[int, dict]:
    modelo = modelo or VISAO
    saida = {}
    for i, b in enumerate(blocos):
        try:
            out = _json(_chat(modelo, PROMPT_LEITURA, _recorte_png(Q, b), SCHEMA_LEITURA, 0.0,
                             timeout=400, max_tokens=2048))
        except Exception as exc:  # um recorte ruim não derruba o capítulo
            out = {"texto": "", "estilo": "x", "erro": str(exc)[:200]}
        texto = " ".join(str(out.get("texto") or "").split())
        estilo = out.get("estilo") if out.get("estilo") in ("n", "s", "g", "x") else "n"
        saida[i] = {"en": texto, "estilo": estilo if texto else "x"}
        if progresso and i % 10 == 0:
            progresso(f"lendo falas {i + 1}/{len(blocos)}")
    return saida


# --------------------------------------------------------------- 2. tradução
SCHEMA_TRAD = {
    "type": "object",
    "properties": {"itens": {"type": "array", "items": {
        "type": "object",
        "properties": {"id": {"type": "integer"}, "texto": {"type": "string"}},
        "required": ["id", "texto"]}}},
    "required": ["itens"],
}

PROMPT_TRAD = """Você é tradutor de manhwa (scanlation) do inglês para o português do Brasil.
Obra: {titulo} — capítulo {capitulo}.
{contexto}
Traduza CADA fala abaixo (formato "id: texto em inglês", na ordem de leitura) para português do Brasil natural,
como uma scan brasileira faria: com sentido, gírias leves quando couber, nunca tradução literal palavra por palavra.
- Use MAIÚSCULAS (como o original). Mantenha reticências, "?!" e gagueira ("E-ESPERA").
- Onomatopeias em inglês viram as brasileiras ("UGH" → "ARGH").
- Nomes próprios: mantenha a grafia do inglês, salvo o glossário. Técnicas e títulos: use o termo das scans brasileiras.
- Falas vizinhas são da mesma cena: use-as para entender quem fala e o tom; uma fala pode continuar na seguinte.
- Devolva um item para CADA id, com o mesmo id.
{anteriores}
FALAS:
{falas}"""

SCHEMA_RESUMO = {
    "type": "object",
    "properties": {
        "glossario": {"type": "array", "items": {
            "type": "object",
            "properties": {"en": {"type": "string"}, "pt": {"type": "string"}},
            "required": ["en", "pt"]}},
        "resumo": {"type": "string"}},
    "required": ["glossario", "resumo"],
}

PROMPT_RESUMO = """Abaixo estão as falas de um capítulo do manhwa "{titulo}" (inglês → português).
Em "glossario" liste os nomes próprios e termos importantes (en → pt, como você traduziu).
Em "resumo" escreva 2 ou 3 frases em português sobre o que aconteceu no capítulo.

{pares}"""


def traduzir_falas(falas: Dict[int, dict], titulo: str, capitulo: str, glossario: dict,
                   resumo_anterior: str, modelo: str = None, progresso=None) -> Dict[int, str]:
    modelo = modelo or TRADUTOR
    contexto = ""
    if resumo_anterior:
        contexto += f"Resumo do capítulo anterior: {resumo_anterior}\n"
    if glossario:
        contexto += "Glossário desta obra (siga): " + "; ".join(
            f"{k} → {v}" for k, v in list(glossario.items())[:80]) + "\n"
    ids = [i for i in sorted(falas) if falas[i]["estilo"] != "x" and falas[i]["en"]]
    trad: Dict[int, str] = {}
    for k in range(0, len(ids), LOTE):
        lote = ids[k:k + LOTE]
        ant = ids[max(0, k - 6):k]
        anteriores = ""
        if ant:
            anteriores = "Falas anteriores (só contexto, já traduzidas):\n" + "\n".join(
                f"{i}: {falas[i]['en']} → {trad.get(i, '')}" for i in ant) + "\n"
        prompt = PROMPT_TRAD.format(titulo=titulo, capitulo=capitulo, contexto=contexto,
                                    anteriores=anteriores,
                                    falas="\n".join(f"{i}: {falas[i]['en']}" for i in lote))
        for tentativa in range(2):
            out = _json(_chat(modelo, prompt, schema=SCHEMA_TRAD, temperatura=0.3))
            for it in out.get("itens", []) or []:
                try:
                    if int(it["id"]) in lote and str(it.get("texto") or "").strip():
                        trad[int(it["id"])] = str(it["texto"]).strip()
                except (KeyError, ValueError, TypeError):
                    continue
            if all(i in trad for i in lote):
                break
        if progresso:
            progresso(f"traduzindo {min(k + LOTE, len(ids))}/{len(ids)}")
    return trad


def traduzir(titulo: str, capitulo: str, Q: np.ndarray, blocos: List[list], glossario: dict,
             resumo_anterior: str, modelo_visao: str = None, modelo_tradutor: str = None,
             progresso=None) -> dict:
    """Mesmo formato de saída do `ia.traduzir`."""
    falas = ler_falas(Q, blocos, modelo_visao, progresso)
    trad = traduzir_falas(falas, titulo, capitulo, glossario, resumo_anterior, modelo_tradutor, progresso)
    itens = []
    for i, f in sorted(falas.items()):
        if f["estilo"] == "x" or i not in trad:
            itens.append({"id": i, "texto": f["en"], "estilo": "x" if f["estilo"] == "x" else "n"})
        else:
            itens.append({"id": i, "texto": trad[i], "estilo": f["estilo"]})
    pares = "\n".join(f"{f['en']} → {trad[i]}" for i, f in sorted(falas.items()) if i in trad)
    try:
        extra = _json(_chat(modelo_tradutor or TRADUTOR, PROMPT_RESUMO.format(titulo=titulo, pares=pares[:12000]),
                            schema=SCHEMA_RESUMO))
    except Exception:
        extra = {}
    return {"itens": itens, "glossario": extra.get("glossario") or [], "resumo": extra.get("resumo") or "",
            "falas_en": {i: f["en"] for i, f in falas.items()}}
