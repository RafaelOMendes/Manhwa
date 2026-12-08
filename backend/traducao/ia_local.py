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
  TRADUCAO_LOCAL_VISAO        modelo de leitura   (padrão gemma4:12b)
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
VISAO = os.environ.get("TRADUCAO_LOCAL_VISAO", "gemma4:12b")
TRADUTOR = os.environ.get("TRADUCAO_LOCAL_TRADUTOR", "gemma4:12b")
LOTE = 120  # o capítulo inteiro numa chamada: o modelo vê a cena toda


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

PROMPT_LEITURA = """Crop of a speech bubble / caption from an English webtoon. Transcribe EXACTLY the English text you can see, joining lines with spaces (keep CAPS, "...", "?!", stutters).
If there are no readable letters (only lines, speed lines, art, noise, Korean, watermark), answer texto "" and estilo "x". Never invent text.
estilo: "n" normal speech; "s" shouting / bold lettering; "g" HUGE letters or desperate scream; "x" not text to translate (scan credits, ads, watermark).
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


def _medir(Q: np.ndarray, bloco: list):
    """(altura mediana da letra, inclinação) do texto original do bloco."""
    from .diagramacao import inclinacao
    x0, y0, x1, y1, escuro = bloco[:5]
    g = cv2.cvtColor(Q[y0:y1 + 1, x0:x1 + 1], cv2.COLOR_BGR2GRAY)
    m = ((g > 160) if escuro else (g < 90)).astype(np.uint8)
    _, _, st, _ = cv2.connectedComponentsWithStats(m, 8)
    hs = sorted(h for h in st[1:, 3] if h > 8)
    return (hs[len(hs) // 2] if hs else 0), inclinacao(m), len(hs)


def _estilo_pelos_pixels(Q, bloco, estilo_modelo, caps) -> str:
    """O modelo erra muito o estilo; a letra original diz melhor: itálico vira
    "s" (negrito-itálico, como a scan faz), letra gigante "g"."""
    cap, inc, n = _medir(Q, bloco)
    med = caps or 28
    if cap >= 1.6 * med and estilo_modelo in ("g", "s"):
        return "g"
    if inc <= -0.15 and (n >= 6 or inc <= -0.3):
        return "s"
    return "n"


def ler_falas(Q: np.ndarray, blocos: List[list], modelo: str = None, progresso=None) -> Dict[int, dict]:
    modelo = modelo or VISAO
    saida = {}
    alturas = sorted(c for c, _, n in (_medir(Q, b) for b in blocos) if c and n >= 6)
    caps = alturas[len(alturas) // 2] if alturas else 0
    for i, b in enumerate(blocos):
        try:
            out = _json(_chat(modelo, PROMPT_LEITURA, _recorte_png(Q, b), SCHEMA_LEITURA, 0.0,
                             timeout=400, max_tokens=2048))
        except Exception as exc:  # um recorte ruim não derruba o capítulo
            out = {"texto": "", "estilo": "x", "erro": str(exc)[:200]}
        texto = " ".join(str(out.get("texto") or "").split())
        estilo = out.get("estilo") if out.get("estilo") in ("n", "s", "g", "x") else "n"
        if not texto or estilo == "x" or not any(c.isalpha() for c in texto):
            estilo = "x"
        else:
            estilo = _estilo_pelos_pixels(Q, b, estilo, caps)
        saida[i] = {"en": texto, "estilo": estilo}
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

PROMPT_TRAD = """Você é o tradutor de uma scan brasileira de manhwa, traduzindo do inglês para o português do Brasil.
Obra: {titulo} — capítulo {capitulo}.
{contexto}
Abaixo está o capítulo INTEIRO, fala por fala, na ordem de leitura (formato "id: texto"). Primeiro leia tudo para
entender a cena, quem fala com quem e o tom; depois traduza cada fala.

Como uma boa scan brasileira traduz:
- Pelo SENTIDO, nunca palavra por palavra. Reescreva como um brasileiro falaria naquela situação.
  "OPEN THE WINDOW." → "ABRE A JANELA."; "I KNEW SOMETHING WAS OFF." → "EU SABIA QUE TINHA ALGO ERRADO."; "OH MY..." → "MINHA NOSSA...";
  "WHAT THE HELL?!" → "QUE DIABOS?!"; "LET'S GO." → "BORA."; "I SEE." → "ENTENDI."; "IS THAT SO?" → "É MESMO?"; "DAMN IT!" → "DROGA!".
- Português falado e natural: "TÁ", "PRA", "A GENTE", "NÉ" quando o personagem é informal; formal só para sistema,
  narração e personagens formais. Palavrões fortes viram palavrões brasileiros.
- Frases curtas, do tamanho do original (o texto precisa caber no mesmo balão).
- MAIÚSCULAS como o original. Mantenha "...", "?!", "~" e gagueira ("E-ESPERA").
- Onomatopeias e gemidos viram os brasileiros ("UGH" → "ARGH", "SNIFF" → "SNIF", "HUH?" → "HÃ?").
- Uma fala pode continuar na seguinte (frase quebrada em dois balões): traduza as duas como uma frase só, dividida no mesmo ponto.
- O inglês veio de leitura automática e pode ter letras trocadas ("MLURIM" = MURIM, "RICH" no meio de uma cena com LICH = LICH):
  corrija pelo contexto e pelo glossário.
- Nomes próprios: grafia do inglês, salvo o glossário. Técnicas, títulos e termos de murim/RPG: o termo que as scans brasileiras usam.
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
                   resumo_anterior: str, modelo: str = None, progresso=None,
                   exemplos: str = "") -> Dict[int, str]:
    """`exemplos`: texto de `exemplos.para_prompt` (pares da scan BR desta obra)."""
    modelo = modelo or TRADUTOR
    contexto = exemplos or ""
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
            out = _json(_chat(modelo, prompt, schema=SCHEMA_TRAD, temperatura=0.3, max_tokens=8192))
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
             progresso=None, exemplos: str = "") -> dict:
    """Mesmo formato de saída do `ia.traduzir`."""
    falas = ler_falas(Q, blocos, modelo_visao, progresso)
    trad = traduzir_falas(falas, titulo, capitulo, glossario, resumo_anterior, modelo_tradutor, progresso,
                          exemplos)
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
