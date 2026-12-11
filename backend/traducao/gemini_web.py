# -*- coding: utf-8 -*-
"""Tradução pelo Gemini web (gemini.google.com) usando a sessão da conta do usuário —
a mesma da assinatura (Google AI Pro/Ultra), com limites bem maiores que a API grátis.

Não usa chave de API: usa os cookies __Secure-1PSID e __Secure-1PSIDTS de um navegador
logado no gemini.google.com. A biblioteca `gemini-webapi` finge ser o Chrome (impersonação
TLS), busca o token da sessão do mesmo jeito que o site faz e renova sozinha o cookie
1PSIDTS — é assim que burla a verificação de bots do Google. Se mesmo assim o Google
marcar o IP, defina GEMINI_WEB_PROXY no backend/.env.

Configuração (backend/.env) — o jeito mais confiável é colar o header Cookie inteiro:
    GEMINI_WEB_COOKIE_HEADER=...   # F12 → Network → recarregue → clique no pedido da página
                                   # → Request Headers → copie a linha "Cookie:" inteira
    GEMINI_WEB_MODEL=...           # opcional; ex.: gemini-2.5-flash (padrão: o melhor Flash da conta)
    GEMINI_WEB_PROXY=...           # opcional; ex.: http://127.0.0.1:7890
Ou, manualmente, só os dois cookies principais:
    GEMINI_1PSID=...        # cookie __Secure-1PSID
    GEMINI_1PSIDTS=...      # cookie __Secure-1PSIDTS (depois é renovado sozinho)

Como pegar os cookies: logue em https://gemini.google.com, aperte F12 → Application
(Aplicativo) → Cookies → https://gemini.google.com → copie os valores de __Secure-1PSID
e __Secure-1PSIDTS. A biblioteca guarda os cookies renovados em %TEMP%\\gemini_webapi e
mantém a sessão viva sozinha (o 1PSID só troca se você deslogar a conta no navegador).
"""
import asyncio
import concurrent.futures
import os
import re
import threading
import time
from typing import List, Optional

import ia_situacao

TIMEOUT = int(os.environ.get("GEMINI_TIMEOUT", "900"))
MSG_CHAVE = ("Os cookies do Gemini web estão faltando, incompletos ou expiraram. Logado em https://gemini.google.com "
             "(com a sua assinatura), copie no F12 → Network → recarregue a página → clique no pedido da página → "
             "Request Headers → a linha \"Cookie:\" inteira, e coloque GEMINI_WEB_COOKIE_HEADER=... no backend/.env "
             "(depois reinicie o backend). Ou, no Application → Cookies, duplo clique na célula Value e copie o valor "
             "INTEIRO de __Secure-1PSID e __Secure-1PSIDTS (linhas com Domain .google.com) em GEMINI_1PSID/GEMINI_1PSIDTS.")
MSG_LIMITE = "O Gemini (web, com a sua assinatura) atingiu o limite de uso agora. Tente de novo mais tarde."


class LimiteDoDia(ia_situacao.IaIndisponivel):
    """Limite de uso da conta no Gemini web: cai pra chave de API / Mistral / GPT."""


def chave() -> str:
    psid, _ = _cookies_do_cabecalho()
    return psid or os.environ.get("GEMINI_1PSID", "").strip()


def _cookies_do_cabecalho() -> tuple:
    """GEMINI_WEB_COOKIE_HEADER = a linha `Cookie:` inteira copiada do gemini.google.com
    (F12 → Network → clique no pedido da página → Request Headers). Mais confiável que copiar
    cookies um a um: vem o par certo e os extras (__Secure-1PSIDCC, SAPISID...) que o Google
    às vezes exige. Devolve (1PSID, 1PSIDTS)."""
    bruto = os.environ.get("GEMINI_WEB_COOKIE_HEADER", "").strip()
    if not bruto:
        return "", ""
    bruto = " ".join(bruto.split()).strip().removeprefix("Cookie:").strip()
    pares = {}
    for pedaco in bruto.split(";"):
        if "=" in pedaco:
            nome, valor = pedaco.split("=", 1)
            nome, valor = nome.strip(), valor.strip()
            if nome:
                pares.setdefault(nome, valor)
    return pares.get("__Secure-1PSID", ""), pares.get("__Secure-1PSIDTS", "")


def _extras_do_cabecalho() -> dict:
    """Os outros cookies do header (sem os dois principais) pra sessão completar."""
    bruto = os.environ.get("GEMINI_WEB_COOKIE_HEADER", "").strip()
    if not bruto:
        return {}
    bruto = " ".join(bruto.split()).strip().removeprefix("Cookie:").strip()
    extras = {}
    for pedaco in bruto.split(";"):
        if "=" in pedaco:
            nome, valor = pedaco.split("=", 1)
            nome, valor = nome.strip(), valor.strip()
            if nome and nome not in ("__Secure-1PSID", "__Secure-1PSIDTS"):
                extras.setdefault(nome, valor)
    return extras


def configurado() -> bool:
    return bool(chave()) or bool(os.environ.get("GEMINI_WEB_COOKIE_HEADER", "").strip())


def proxy() -> str:
    return os.environ.get("GEMINI_WEB_PROXY", "").strip()


def _versao(nome: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", nome)[:2]) or (0,)


def escolher_modelos(nomes: List[str]) -> List[str]:
    """Flash primeiro (limites maiores), do mais novo pro mais velho; depois o Pro.
    Fora: lite/thinking/exp/preview/áudio/imagem/deep research."""
    ok = [n for n in nomes if n and not re.search(
        r"lite|thinking|exp|preview|image|audio|tts|embedding|omni|latest|deep|live|learn|personal", n)]

    def prio(n):
        return (0 if "flash" in n else 1, tuple(-x for x in _versao(n)), len(n))

    return sorted(ok, key=prio)


def _lib():
    try:
        import gemini_webapi
    except ImportError as exc:
        raise ia_situacao.IaIndisponivel(
            "Falta a biblioteca gemini-webapi: rode `backend\\venv\\Scripts\\pip install gemini-webapi`.") from exc
    return gemini_webapi


_loop: Optional[asyncio.AbstractEventLoop] = None
_trava = threading.Lock()
_cliente = None  # GeminiClient vivo no loop da thread
_modelos: List[str] = []  # nomes dos modelos da conta, na ordem de preferência
_ultimo_modelo = {"nome": ""}


def _spawn_loop():
    global _loop
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    _loop = loop
    loop.run_forever()


def _loop_da_thread():
    """O GeminiClient é async e mantém tarefas de fundo (renovação de cookies): mora
    num event loop próprio, numa thread viva o tempo todo."""
    global _loop
    with _trava:
        if _loop is None or _loop.is_closed():
            threading.Thread(target=_spawn_loop, daemon=True, name="gemini-web").start()
            while _loop is None or not _loop.is_running():
                time.sleep(0.01)
        return _loop


_con_trava = None


async def _conectar():
    global _cliente, _con_trava, _modelos
    if _cliente is not None:
        return _cliente
    if _con_trava is None:
        _con_trava = asyncio.Lock()
    async with _con_trava:
        if _cliente is not None:
            return _cliente
        lib = _lib()
        lib.set_log_level("WARNING")
        psid, psidts = _cookies_do_cabecalho()
        cliente = lib.GeminiClient(psid or chave(), psidts or os.environ.get("GEMINI_1PSIDTS", "").strip() or None,
                                   proxy=proxy() or None)
        extras = _extras_do_cabecalho()
        if extras:
            cliente.cookies = extras
        await cliente.init(timeout=TIMEOUT, auto_refresh=True, refresh_interval=600)
        from gemini_webapi.constants import AccountStatus
        if cliente.account_status == AccountStatus.UNAUTHENTICATED:
            # cookies vencidos ou copiados incompletos: não vale a pena traduzir com o gemini-auto
            await cliente.close()
            raise ia_situacao.IaIndisponivel(MSG_CHAVE)
        _cliente = cliente
        nomes = []
        try:
            nomes = [m.model_name for m in (cliente.list_models() or []) if m.is_available]
        except Exception:
            nomes = []
        _modelos = escolher_modelos(nomes)
        return cliente


def _fechar():
    """Fecha o cliente (a sessão fica inválida depois de erro) pra reconectar limpo."""
    global _cliente
    cliente, _cliente = _cliente, None
    if cliente is not None and _loop is not None and _loop.is_running():
        async def _fechar_agora():
            try:
                await cliente.close()
            except Exception:
                pass
        try:
            asyncio.run_coroutine_threadsafe(_fechar_agora(), _loop).result(30)
        except Exception:
            pass


def _rodar(coro, espera: float):
    """Roda a corotina no loop da thread e traduz os erros da lib pro padrão do projeto."""
    lib = _lib()
    fut = asyncio.run_coroutine_threadsafe(coro, _loop_da_thread())
    try:
        return fut.result(espera)
    except concurrent.futures.TimeoutError as exc:
        _fechar()
        raise RuntimeError(f"O Gemini web passou de {espera:.0f}s.") from exc
    except lib.AuthError as exc:
        _fechar()
        raise ia_situacao.IaIndisponivel(MSG_CHAVE) from exc
    except lib.UsageLimitExceededError as exc:
        _fechar()
        raise LimiteDoDia(MSG_LIMITE) from exc
    except lib.TemporarilyBlockedError as exc:
        _fechar()
        raise RuntimeError("O Google marcou este IP por um tempo (suspeita de bot no Gemini web). "
                           "Espere um pouco, ou defina GEMINI_WEB_PROXY no backend/.env.") from exc
    except (lib.TimeoutError, lib.APIError, lib.GeminiError) as exc:
        _fechar()
        raise RuntimeError(f"Gemini web: {exc}") from exc
    except Exception:
        _fechar()
        raise


async def _gerar(prompt: str, imagens: Optional[List[str]], modelo_usado: Optional[str]) -> str:
    cliente = await _conectar()
    modelo = None
    preferido = modelo_usado or os.environ.get("GEMINI_WEB_MODEL", "").strip()
    if not preferido and _modelos:
        preferido = _modelos[0]
    if preferido:
        try:
            modelo = cliente.resolve_model(preferido)
        except ValueError:
            modelo = None
    out = await cliente.generate_content(prompt, files=list(imagens or []) or None,
                                         model=modelo, temporary=True)
    _ultimo_modelo["nome"] = (modelo.model_name if modelo is not None else "") or ""
    return out.text


def modelos() -> List[str]:
    """Ordem de preferência dos modelos da conta. Força a conexão (que lê a lista)."""
    global _modelos
    if not _modelos:
        if not configurado():
            raise ia_situacao.IaIndisponivel(MSG_CHAVE)
        _rodar(_conectar(), float(TIMEOUT))
    return list(_modelos) or ["gemini-2.5-flash"]


def modelo() -> str:
    return modelos()[0]


def ultimo_modelo() -> str:
    return _ultimo_modelo["nome"]


def gerar(prompt: str, imagens: Optional[List[str]] = None, json_saida: bool = True,
          modelo_usado: Optional[str] = None) -> str:
    """UMA tentativa (a lib repete sozinha até 5x em falha de stream; quem decide trocar
    de IA é `ia._gerar_json`). Devolve o texto da resposta."""
    if not configurado():
        raise ia_situacao.IaIndisponivel(MSG_CHAVE)
    return _rodar(_gerar(prompt, imagens, modelo_usado), float(TIMEOUT) * 2 + 300)


def extrair_json(texto: str) -> dict:
    ini, fim = texto.find("{"), texto.rfind("}")
    if ini < 0 or fim <= ini:
        raise RuntimeError(f"Resposta do Gemini sem JSON: {texto[:200]!r}")
    import json
    return json.loads(texto[ini:fim + 1])
