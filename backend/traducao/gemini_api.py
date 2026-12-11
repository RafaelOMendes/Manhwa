# -*- coding: utf-8 -*-
"""Tradução pela API oficial do Gemini (plano gratuito do Google AI Studio), pra não
gastar o limite do Claude.

Configuração (backend/.env):
    GEMINI_API_KEY=...        # chave criada em https://aistudio.google.com/apikey
    GEMINI_MODEL=...          # opcional; sem ela escolhe o melhor "flash" estável da conta

Limites do plano grátis (por projeto): pedidos/tokens por minuto e pedidos por dia.
Cada chamada é UMA tentativa; `ia._gerar_json` tenta 3x (uma por minuto) e depois
passa pro GPT (`gpt_api`), se configurado. Sem reserva, a fila para e retoma sozinha
(ver `job.agendar_retomada`)."""
import base64
import json
import os
import re
from typing import List, Optional

import requests

import ia_situacao

BASE = "https://generativelanguage.googleapis.com/v1beta"
TIMEOUT = int(os.environ.get("GEMINI_TIMEOUT", "900"))
MSG_LIMITE = "O Gemini atingiu o limite de uso agora. Tente de novo mais tarde."
MSG_CHAVE = ("A chave da API do Gemini está faltando ou é inválida. Crie em https://aistudio.google.com/apikey "
             "e coloque GEMINI_API_KEY=... no backend/.env (depois reinicie o backend).")


def chave() -> str:
    return os.environ.get("GEMINI_API_KEY", "").strip()


def configurado() -> bool:
    return bool(chave())


def _headers() -> dict:
    return {"x-goog-api-key": chave(), "Content-Type": "application/json"}


def _versao(nome: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", nome.split("/")[-1])[:2]) or (0,)


def escolher_modelos(nomes: List[str]) -> List[str]:
    """Flash estáveis (sem lite/preview/exp/tts/imagem), do mais novo pro mais velho; no fim os
    "-latest". No plano grátis cada modelo tem a sua cota, e um pode estar sobrecarregado (503)."""
    curtos = [n.split("/")[-1] for n in nomes]
    ok = [n for n in curtos if n.startswith("gemini") and "flash" in n
          and not re.search(r"lite|preview|exp|tts|image|audio|live|thinking|embedding|omni|latest", n)]
    ok.sort(key=lambda n: (_versao(n), -len(n)), reverse=True)
    ok += [n for n in curtos if n == "gemini-flash-latest"]
    return ok


def escolher_modelo(nomes: List[str]) -> Optional[str]:
    m = escolher_modelos(nomes)
    return m[0] if m else None


_modelos_cache: Optional[List[str]] = None


def modelos() -> List[str]:
    """Ordem de tentativa. GEMINI_MODEL fixa o primeiro."""
    global _modelos_cache
    if _modelos_cache is None:
        r = requests.get(f"{BASE}/models?pageSize=200", headers=_headers(), timeout=60)
        _checar_chave(r)
        r.raise_for_status()
        nomes = [m["name"] for m in r.json().get("models", [])
                 if "generateContent" in (m.get("supportedGenerationMethods") or [])]
        # só o melhor: o usuário quer sempre a qualidade máxima (nada de cair pra Flash mais velho)
        _modelos_cache = escolher_modelos(nomes)[:1] or ["gemini-flash-latest"]
    fixo = os.environ.get("GEMINI_MODEL")
    return ([fixo] + [m for m in _modelos_cache if m != fixo]) if fixo else list(_modelos_cache)


def modelo() -> str:
    return modelos()[0]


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


class LimiteDoDia(ia_situacao.IaIndisponivel):
    """Cota do dia acabou (zera à meia-noite do Pacífico): não adianta repetir."""


def _mime(caminho: str) -> str:
    return "image/png" if caminho.lower().endswith(".png") else "image/jpeg"


LIMITE_PEDIDO = 18 * 1024 * 1024  # a API recusa pedido com mais de 20 MB de dados embutidos


def _imagens_cabendo(caminhos: List[str]) -> List[tuple]:
    """Bytes das imagens; se passar do limite do pedido, recomprime as páginas (JPEG)."""
    lidas = []
    for c in caminhos:
        with open(c, "rb") as f:
            lidas.append((_mime(c), f.read()))
    total = sum(len(d) for _, d in lidas) * 4 // 3  # base64
    if total <= LIMITE_PEDIDO:
        return lidas
    import cv2
    import numpy as np
    fator = LIMITE_PEDIDO / total
    escala = max(0.5, min(1.0, fator ** 0.5 * 1.1))
    qual = 70 if fator > 0.6 else 55
    saida = []
    for mime, d in lidas:
        if mime != "image/jpeg":
            saida.append((mime, d))
            continue
        im = cv2.imdecode(np.frombuffer(d, np.uint8), cv2.IMREAD_COLOR)
        im = cv2.resize(im, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA)
        saida.append(("image/jpeg", cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, qual])[1].tobytes()))
    return saida


class Sobrecarregado(RuntimeError):
    """503/500: o modelo está sobrecarregado agora — tenta outro modelo."""


def gerar(prompt: str, imagens: Optional[List[str]] = None, json_saida: bool = True,
          modelo_usado: Optional[str] = None) -> str:
    """UMA tentativa (quem repete é `ia._gerar_json`: 3x, uma por minuto, depois o GPT).
    Devolve o texto da resposta."""
    if not configurado():
        raise ia_situacao.IaIndisponivel(MSG_CHAVE)
    partes = [{"text": prompt}]
    for mime, dados in _imagens_cabendo(imagens or []):
        partes.append({"inline_data": {"mime_type": mime, "data": base64.b64encode(dados).decode()}})
    corpo = {"contents": [{"role": "user", "parts": partes}],
             "generationConfig": {"temperature": 0.4, "maxOutputTokens": 65536}}
    if json_saida:
        corpo["generationConfig"]["responseMimeType"] = "application/json"
    url = f"{BASE}/models/{modelo_usado or modelo()}:generateContent"
    try:
        r = requests.post(url, headers=_headers(), data=json.dumps(corpo), timeout=TIMEOUT)
    except requests.RequestException as exc:
        raise RuntimeError(f"Gemini fora do ar: {exc}")
    _checar_chave(r)
    if r.status_code == 429:
        erro = (r.json() if r.content else {}).get("error", {})
        if _limite_do_dia(erro):
            raise LimiteDoDia(MSG_LIMITE)
        raise RuntimeError(f"Gemini: limite por minuto (pede {_espera_pedida(erro):.0f}s)")
    if r.status_code >= 500:
        raise Sobrecarregado(f"Gemini ({modelo_usado or modelo()}) sobrecarregado: {r.status_code}")
    if r.status_code != 200:
        raise RuntimeError(f"Gemini respondeu {r.status_code}: {r.text[:300]}")
    dados = r.json()
    cands = dados.get("candidates") or []
    if not cands:
        raise RuntimeError(f"Gemini não respondeu nada: {json.dumps(dados.get('promptFeedback'))[:300]}")
    if cands[0].get("finishReason") == "MAX_TOKENS":
        raise RuntimeError("A resposta do Gemini foi cortada (lote grande demais).")
    return "".join(p.get("text", "") for p in (cands[0].get("content") or {}).get("parts") or [])


def extrair_json(texto: str) -> dict:
    ini, fim = texto.find("{"), texto.rfind("}")
    if ini < 0 or fim <= ini:
        raise RuntimeError(f"Resposta do Gemini sem JSON: {texto[:200]!r}")
    return json.loads(texto[ini:fim + 1])
