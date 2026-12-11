# -*- coding: utf-8 -*-
"""Reserva da tradução: API da OpenAI (GPT), usada quando o Gemini falha 3 vezes
seguidas (ver `ia._gerar_json`). É paga (créditos pré-pagos na conta da OpenAI).

Configuração (backend/.env):
    OPENAI_API_KEY=sk-...     # https://platform.openai.com/api-keys
    OPENAI_MODEL=...          # opcional; sem ela usa o GPT principal mais novo da conta"""
import base64
import json
import os
import re
import time
from typing import List, Optional

import requests

import ia_situacao

BASE = "https://api.openai.com/v1"
TIMEOUT = int(os.environ.get("OPENAI_TIMEOUT", "900"))
MSG_CHAVE = ("A chave da OpenAI está faltando ou é inválida. Crie em https://platform.openai.com/api-keys "
             "e coloque OPENAI_API_KEY=... no backend/.env (depois reinicie o backend).")
MSG_LIMITE = "O GPT (OpenAI) atingiu o limite de uso ou acabaram os créditos. Tente de novo mais tarde."
_modelo_cache: Optional[str] = None


def chave() -> str:
    return os.environ.get("OPENAI_API_KEY", "").strip()


def configurado() -> bool:
    return bool(chave())


def _headers() -> dict:
    return {"Authorization": f"Bearer {chave()}", "Content-Type": "application/json"}


def escolher_modelo(ids: List[str]) -> Optional[str]:
    """O GPT principal mais novo ("gpt-5", "gpt-5.2"…), sem mini/nano/áudio/imagem/datado."""
    ok = [i for i in ids if re.fullmatch(r"gpt-\d+(\.\d+)?", i)]
    if not ok:
        ok = [i for i in ids if re.fullmatch(r"gpt-\d+(\.\d+)?o?", i)]
    if not ok:
        return None
    return max(ok, key=lambda i: tuple(int(x) for x in re.findall(r"\d+", i)))


def modelo() -> str:
    global _modelo_cache
    if os.environ.get("OPENAI_MODEL"):
        return os.environ["OPENAI_MODEL"]
    if _modelo_cache is None:
        r = requests.get(f"{BASE}/models", headers=_headers(), timeout=60)
        if r.status_code in (401, 403):
            raise ia_situacao.IaIndisponivel(MSG_CHAVE)
        r.raise_for_status()
        _modelo_cache = escolher_modelo([m["id"] for m in r.json().get("data", [])]) or "gpt-5"
    return _modelo_cache


def _mime(caminho: str) -> str:
    return "image/png" if caminho.lower().endswith(".png") else "image/jpeg"


def gerar(prompt: str, imagens: Optional[List[str]] = None, json_saida: bool = True) -> str:
    if not configurado():
        raise ia_situacao.IaIndisponivel(MSG_CHAVE)
    conteudo = [{"type": "text", "text": prompt}]
    for c in imagens or []:
        with open(c, "rb") as f:
            url = f"data:{_mime(c)};base64,{base64.b64encode(f.read()).decode()}"
        conteudo.append({"type": "image_url", "image_url": {"url": url, "detail": "high"}})
    corpo = {"model": modelo(), "messages": [{"role": "user", "content": conteudo}],
             "max_completion_tokens": 64000}
    if json_saida:
        corpo["response_format"] = {"type": "json_object"}
    for tentativa in range(4):
        try:
            r = requests.post(f"{BASE}/chat/completions", headers=_headers(), data=json.dumps(corpo),
                              timeout=TIMEOUT)
        except requests.RequestException as exc:
            if tentativa == 3:
                raise RuntimeError(f"OpenAI fora do ar: {exc}")
            time.sleep(30)
            continue
        if r.status_code in (401, 403):
            raise ia_situacao.IaIndisponivel(MSG_CHAVE)
        if r.status_code == 429:
            erro = (r.json() if r.content else {}).get("error", {})
            if erro.get("code") == "insufficient_quota" or tentativa == 3:
                raise ia_situacao.IaIndisponivel(MSG_LIMITE)
            time.sleep(min(float(r.headers.get("retry-after", 30) or 30) + 2, 120))
            continue
        if r.status_code >= 500:
            time.sleep(30)
            continue
        if r.status_code != 200:
            raise RuntimeError(f"OpenAI respondeu {r.status_code}: {r.text[:300]}")
        esc = r.json()["choices"][0]
        if esc.get("finish_reason") == "length":
            raise RuntimeError("A resposta do GPT foi cortada (lote grande demais).")
        return esc["message"].get("content") or ""
    raise RuntimeError("OpenAI não respondeu depois de 4 tentativas.")


def extrair_json(texto: str) -> dict:
    ini, fim = texto.find("{"), texto.rfind("}")
    if ini < 0 or fim <= ini:
        raise RuntimeError(f"Resposta do GPT sem JSON: {texto[:200]!r}")
    return json.loads(texto[ini:fim + 1])
