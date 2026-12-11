# -*- coding: utf-8 -*-
"""Tradução pela API oficial do Gemini (plano gratuito do Google AI Studio), pra não
gastar o limite do Claude.

Configuração (backend/.env):
    GEMINI_API_KEY=...        # chave criada em https://aistudio.google.com/apikey
    GEMINI_MODEL=...          # opcional; sem ela escolhe o melhor "flash" estável da conta

Limites do plano grátis (por projeto): pedidos por minuto e por dia. Estourou o do
minuto → espera o tempo que a API pede e tenta de novo. Estourou o do dia (zera à
meia-noite do Pacífico) → `IaIndisponivel(MSG_LIMITE)`, e a fila espera e retoma
sozinha (ver `job.agendar_retomada`)."""
import base64
import json
import os
import re
import time
from typing import List, Optional

import requests

import ia_situacao

BASE = "https://generativelanguage.googleapis.com/v1beta"
TIMEOUT = int(os.environ.get("GEMINI_TIMEOUT", "900"))
MSG_LIMITE = "O Gemini atingiu o limite de uso agora. Tente de novo mais tarde."
MSG_CHAVE = ("A chave da API do Gemini está faltando ou é inválida. Crie em https://aistudio.google.com/apikey "
             "e coloque GEMINI_API_KEY=... no backend/.env (depois reinicie o backend).")
_modelo_cache: Optional[str] = None


def chave() -> str:
    return os.environ.get("GEMINI_API_KEY", "").strip()


def configurado() -> bool:
    return bool(chave())


def _headers() -> dict:
    return {"x-goog-api-key": chave(), "Content-Type": "application/json"}


def _versao(nome: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", nome.split("/")[-1])[:2]) or (0,)


def escolher_modelo(nomes: List[str]) -> Optional[str]:
    """O "flash" estável mais novo (sem lite/preview/exp/tts/imagem); senão o mais novo que sobrar."""
    ok = [n for n in nomes if "gemini" in n and "flash" in n
          and not re.search(r"lite|preview|exp|tts|image|audio|live|thinking|embedding", n)]
    if not ok:
        ok = [n for n in nomes if "gemini" in n and "flash" in n and not re.search(r"tts|image|audio|live|embedding", n)]
    if not ok:
        return None
    return max(ok, key=lambda n: (_versao(n), -len(n))).split("/")[-1]


def modelo() -> str:
    global _modelo_cache
    if os.environ.get("GEMINI_MODEL"):
        return os.environ["GEMINI_MODEL"]
    if _modelo_cache is None:
        r = requests.get(f"{BASE}/models?pageSize=200", headers=_headers(), timeout=60)
        _checar_chave(r)
        r.raise_for_status()
        nomes = [m["name"] for m in r.json().get("models", [])
                 if "generateContent" in (m.get("supportedGenerationMethods") or [])]
        _modelo_cache = escolher_modelo(nomes) or "gemini-flash-latest"
    return _modelo_cache


def _checar_chave(r):
    if r.status_code in (401, 403) or (r.status_code == 400 and "API key" in r.text):
        raise ia_situacao.IaIndisponivel(MSG_CHAVE)


def _limite_do_dia(erro: dict) -> bool:
    for d in erro.get("details") or []:
        for v in d.get("violations") or []:
            if "PerDay" in str(v.get("quotaId", "")) or "per_day" in str(v.get("quotaMetric", "")).lower():
                return True
    return False


def _espera_pedida(erro: dict) -> float:
    for d in erro.get("details") or []:
        m = re.match(r"([\d.]+)s", str(d.get("retryDelay", "")))
        if m:
            return float(m.group(1))
    return 30.0


def gerar(prompt: str, imagens: Optional[List[str]] = None, json_saida: bool = True) -> str:
    """Manda o prompt (+ imagens PNG) e devolve o texto da resposta."""
    if not configurado():
        raise ia_situacao.IaIndisponivel(MSG_CHAVE)
    partes = [{"text": prompt}]
    for caminho in imagens or []:
        with open(caminho, "rb") as f:
            partes.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(f.read()).decode()}})
    corpo = {"contents": [{"role": "user", "parts": partes}],
             "generationConfig": {"temperature": 0.4, "maxOutputTokens": 65536}}
    if json_saida:
        corpo["generationConfig"]["responseMimeType"] = "application/json"
    url = f"{BASE}/models/{modelo()}:generateContent"
    for tentativa in range(6):
        try:
            r = requests.post(url, headers=_headers(), data=json.dumps(corpo), timeout=TIMEOUT)
        except requests.RequestException as exc:
            if tentativa == 5:
                raise RuntimeError(f"Gemini fora do ar: {exc}")
            time.sleep(20 * (tentativa + 1))
            continue
        _checar_chave(r)
        if r.status_code == 429:
            erro = (r.json() if r.content else {}).get("error", {})
            if _limite_do_dia(erro):
                raise ia_situacao.IaIndisponivel(MSG_LIMITE)
            time.sleep(min(_espera_pedida(erro) + 2, 120))  # limite por minuto: espera e tenta de novo
            continue
        if r.status_code >= 500:
            time.sleep(20 * (tentativa + 1))
            continue
        if r.status_code != 200:
            raise RuntimeError(f"Gemini respondeu {r.status_code}: {r.text[:300]}")
        dados = r.json()
        cands = dados.get("candidates") or []
        if not cands:
            raise RuntimeError(f"Gemini não respondeu nada: {json.dumps(dados.get('promptFeedback'))[:300]}")
        texto = "".join(p.get("text", "") for p in (cands[0].get("content") or {}).get("parts") or [])
        if cands[0].get("finishReason") == "MAX_TOKENS":
            raise RuntimeError("A resposta do Gemini foi cortada (lote grande demais).")
        return texto
    raise ia_situacao.IaIndisponivel(MSG_LIMITE)


def extrair_json(texto: str) -> dict:
    ini, fim = texto.find("{"), texto.rfind("}")
    if ini < 0 or fim <= ini:
        raise RuntimeError(f"Resposta do Gemini sem JSON: {texto[:200]!r}")
    return json.loads(texto[ini:fim + 1])
