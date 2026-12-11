# -*- coding: utf-8 -*-
"""Reserva gratuita da tradução: API da Mistral (plano grátis "Experiment"/Free da La Plateforme).
Usada quando o Gemini falha 3 vezes seguidas ou acaba a cota do dia (ver `ia._gerar_json`).

Configuração (backend/.env):
    MISTRAL_API_KEY=...      # https://console.mistral.ai/api-keys
    MISTRAL_MODEL=...        # opcional; sem ela usa o melhor modelo com visão da conta"""
import base64
import json
import os
import re
import time
from typing import List, Optional

import requests

import ia_situacao

BASE = "https://api.mistral.ai/v1"
TIMEOUT = int(os.environ.get("MISTRAL_TIMEOUT", "900"))
MSG_CHAVE = ("A chave da Mistral está faltando ou é inválida. Crie em https://console.mistral.ai/api-keys "
             "e coloque MISTRAL_API_KEY=... no backend/.env (depois reinicie o backend).")
MSG_PLANO = ("A Mistral pede um plano ativo: em https://console.mistral.ai/upgrade/plans escolha o "
             "plano grátis (Experiment) e confirme o celular.")
MSG_LIMITE = "A Mistral atingiu o limite de uso do plano grátis. Tente de novo mais tarde."
_modelo_cache: Optional[str] = None
# ordem de preferência (o mais forte primeiro); todos leem imagem
PREFERIDOS = ("mistral-large-latest", "mistral-medium-latest", "pixtral-large-latest", "mistral-small-latest")


def chave() -> str:
    return os.environ.get("MISTRAL_API_KEY", "").strip()


def configurado() -> bool:
    return bool(chave())


def _headers() -> dict:
    return {"Authorization": f"Bearer {chave()}", "Content-Type": "application/json"}


def escolher_modelo(modelos: List[dict]) -> Optional[str]:
    """O modelo mais forte que lê imagem e conversa (pela lista da conta)."""
    ok = {m.get("id") for m in modelos
          if (m.get("capabilities") or {}).get("vision") and (m.get("capabilities") or {}).get("completion_chat", True)}
    for p in PREFERIDOS:
        if p in ok:
            return p
    grandes = sorted((i for i in ok if i and "large" in i), reverse=True)
    if grandes:
        return grandes[0]
    return sorted(ok, reverse=True)[0] if ok else None


def modelo() -> str:
    global _modelo_cache
    if os.environ.get("MISTRAL_MODEL"):
        return os.environ["MISTRAL_MODEL"]
    if _modelo_cache is None:
        r = requests.get(f"{BASE}/models", headers=_headers(), timeout=60)
        if r.status_code in (401, 403):
            raise ia_situacao.IaIndisponivel(MSG_CHAVE)
        r.raise_for_status()
        _modelo_cache = escolher_modelo(r.json().get("data", [])) or "mistral-medium-latest"
    return _modelo_cache


def _mime(caminho: str) -> str:
    c = caminho.lower()
    return "image/png" if c.endswith(".png") else "image/webp" if c.endswith(".webp") else "image/jpeg"


def _corpo(prompt: str, imagens: Optional[List[str]], json_saida: bool) -> dict:
    conteudo = [{"type": "text", "text": prompt}]
    for c in imagens or []:
        with open(c, "rb") as f:
            url = f"data:{_mime(c)};base64,{base64.b64encode(f.read()).decode()}"
        conteudo.append({"type": "image_url", "image_url": url})
    corpo = {"model": modelo(), "messages": [{"role": "user", "content": conteudo}],
             "temperature": 0.4, "max_tokens": 32000}
    if json_saida:
        corpo["response_format"] = {"type": "json_object"}
    return corpo


def gerar(prompt: str, imagens: Optional[List[str]] = None, json_saida: bool = True) -> str:
    if not configurado():
        raise ia_situacao.IaIndisponivel(MSG_CHAVE)
    corpo = _corpo(prompt, imagens, json_saida)
    limites = 0
    for tentativa in range(6):
        try:
            r = requests.post(f"{BASE}/chat/completions", headers=_headers(), data=json.dumps(corpo),
                              timeout=TIMEOUT)
        except requests.RequestException as exc:
            if tentativa == 5:
                raise RuntimeError(f"Mistral fora do ar: {exc}")
            time.sleep(30)
            continue
        if r.status_code in (401, 403):
            raise ia_situacao.IaIndisponivel(MSG_CHAVE)
        if r.status_code == 402:
            raise ia_situacao.IaIndisponivel(MSG_PLANO)
        if r.status_code == 429:  # limite por segundo/minuto (espera) ou do mês (para)
            limites += 1
            if "month" in r.text.lower() or limites >= 4:
                raise ia_situacao.IaIndisponivel(MSG_LIMITE)
            time.sleep(min(float(r.headers.get("retry-after", 20) or 20) + 2, 90))
            continue
        if r.status_code >= 500:
            time.sleep(30)
            continue
        if r.status_code in (400, 413, 422) and imagens and re.search(r"image|too large|token", r.text, re.I):
            # imagens demais/grandes pro modelo: manda só o texto (melhor que travar a fila)
            print(f"⚠️ Mistral recusou as imagens ({r.text[:150]}); mandando só o texto.")
            imagens = None
            corpo = _corpo(prompt + "\n\n(As imagens não puderam ser enviadas: ignore as referências a elas.)",
                           None, json_saida)
            continue
        if r.status_code != 200:
            raise RuntimeError(f"Mistral respondeu {r.status_code}: {r.text[:300]}")
        esc = r.json()["choices"][0]
        if esc.get("finish_reason") == "length":
            raise RuntimeError("A resposta da Mistral foi cortada (lote grande demais).")
        cont = esc["message"].get("content") or ""
        if isinstance(cont, list):
            cont = "".join(p.get("text", "") for p in cont if isinstance(p, dict))
        return cont
    raise RuntimeError("Mistral não respondeu depois de 6 tentativas.")


def extrair_json(texto: str) -> dict:
    ini, fim = texto.find("{"), texto.rfind("}")
    if ini < 0 or fim <= ini:
        raise RuntimeError(f"Resposta da Mistral sem JSON: {texto[:200]!r}")
    return json.loads(texto[ini:fim + 1])
