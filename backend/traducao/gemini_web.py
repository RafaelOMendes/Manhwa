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

Renovação automática: depois da 1ª conexão de sucesso, o jar inteiro de cookies (com o
1PSIDTS já renovado) fica salvo em backend\\gemini_web_cookies.json (GEMINI_WEB_STORE) e é
usado como base nas próximas vezes — não precisa mais recopiar nada. Se a sessão morrer
(deslogou, 1PSID expirou), o módulo abre um Chrome de automação dedicado (perfil próprio
em %LOCALAPPDATA%\\ManhwaChromeCDP, GEMINI_WEB_CHROME_PORT 9222), captura os cookies de
dentro dele e fecha o navegador em seguida (Browser.close): logando na conta nessa janela
uma vez (só na primeira configuração), o resgate é automático pra sempre — a sessão fica
guardada no perfil e a conta dele é a fonte da verdade (não logue outra conta lá). A
cópia manual do header só é necessária na primeira configuração, se preferir não usar
o Chrome de automação."""
import asyncio
import concurrent.futures
import json
import os
import re
import subprocess
import threading
import time
import urllib.request
from pathlib import Path
from typing import List, Optional

import ia_situacao

TIMEOUT = int(os.environ.get("GEMINI_TIMEOUT", "900"))
MSG_CHAVE = ("Os cookies do Gemini web não funcionaram. Logue em https://gemini.google.com com a conta da "
             "assinatura — de preferência na janela do Chrome de automação que abre sozinha (perfil "
             "ManhwaChromeCDP): logando lá uma vez, a sessão passa a ser renovada e resgatada sozinha pra sempre. "
             "Alternativa: copie no F12 → Network → recarregue a página → clique no pedido da página → Request "
             "Headers → a linha \"Cookie:\" inteira, e coloque GEMINI_WEB_COOKIE_HEADER=... no backend/.env "
             "(depois reinicie o backend).")
MSG_LIMITE = "O Gemini (web, com a sua assinatura) atingiu o limite de uso agora. Tente de novo mais tarde."


class LimiteDoDia(ia_situacao.IaIndisponivel):
    """Limite de uso da conta no Gemini web: cai pra chave de API / Mistral / GPT."""


def chave() -> str:
    return _cookies_base().get("__Secure-1PSID", "")


def _parse_header() -> dict:
    """GEMINI_WEB_COOKIE_HEADER = a linha `Cookie:` inteira copiada do gemini.google.com
    (F12 → Network → clique no pedido da página → Request Headers). Mais confiável que copiar
    cookies um a um: vem o par certo e os extras (__Secure-1PSIDCC, SAPISID...) que o Google
    às vezes exige. Devolve todos os pares nome=valor do header."""
    bruto = os.environ.get("GEMINI_WEB_COOKIE_HEADER", "").strip()
    if not bruto:
        return {}
    bruto = " ".join(bruto.split()).strip().removeprefix("Cookie:").strip()
    pares = {}
    for pedaco in bruto.split(";"):
        if "=" in pedaco:
            nome, valor = pedaco.split("=", 1)
            nome, valor = nome.strip(), valor.strip()
            if nome:
                pares.setdefault(nome, valor)
    return pares


def _armazem_caminho() -> str:
    """Arquivo com o jar de cookies renovado (sobrevive à limpeza do %TEMP%)."""
    return os.environ.get("GEMINI_WEB_STORE", "").strip() or str(
        Path(__file__).resolve().parent.parent / "gemini_web_cookies.json")


def _armazem_carregar() -> dict:
    try:
        dados = json.loads(Path(_armazem_caminho()).read_text(encoding="utf-8"))
        pares = dados.get("pares") if isinstance(dados, dict) else None
        if isinstance(pares, dict) and pares:
            return {str(k): str(v) for k, v in pares.items()}
    except Exception:
        pass
    return {}


def _armazem_salvar(pares: dict):
    """Grava o jar vivo (com o 1PSIDTS renovado) pra próxima conexão não depender do .env."""
    try:
        caminho = Path(_armazem_caminho())
        caminho.parent.mkdir(parents=True, exist_ok=True)
        dados = {"psid": pares.get("__Secure-1PSID", ""),
                 "salvo_em": time.strftime("%Y-%m-%dT%H:%M:%S"), "pares": pares}
        temp = caminho.with_suffix(".json.tmp")
        temp.write_text(json.dumps(dados, ensure_ascii=True, indent=1), encoding="utf-8")
        temp.replace(caminho)
    except Exception:
        pass


def _cookies_base() -> dict:
    """Monta o jar base. O header do .env serve pra primeira conexão; depois que existe um
    store, ele vence (é o jar da última sessão que autenticou de verdade, com o 1PSIDTS já
    renovado). Pra trocar de conta de vez, troque o header no .env e apague o store."""
    base = dict(_parse_header())
    if not base.get("__Secure-1PSID") and os.environ.get("GEMINI_1PSID", "").strip():
        base["__Secure-1PSID"] = os.environ["GEMINI_1PSID"].strip()
        ts = os.environ.get("GEMINI_1PSIDTS", "").strip()
        if ts:
            base.setdefault("__Secure-1PSIDTS", ts)
    loja = _armazem_carregar()
    if loja.get("__Secure-1PSID"):
        base = {**base, **loja}
    return base


def configurado() -> bool:
    return bool(chave())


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


_CHROME = (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
           r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
           os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"))


def _porta_cdp_viva(porta: str) -> bool:
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{porta}/json/version", timeout=2).read(64)
        return True
    except Exception:
        return False


def _abrir_chrome_cdp(porta: str) -> bool:
    """Abre um Chrome de automação dedicado (perfil próprio, não é o navegador do usuário;
    Chrome 136+ não aceita debug no perfil padrão) já na página do Gemini. Se a pessoa logar
    nessa janela uma vez, o perfil guarda a sessão e as próximas capturas são silenciosas."""
    exe = next((c for c in _CHROME if os.path.exists(c)), "")
    if not exe:
        return False
    perfil = os.environ.get("GEMINI_WEB_CHROME_PROFILE", "").strip() \
        or os.path.join(os.environ.get("LOCALAPPDATA", ""), "ManhwaChromeCDP")
    try:
        os.makedirs(perfil, exist_ok=True)
        subprocess.Popen([exe, f"--user-data-dir={perfil}", f"--remote-debugging-port={porta}",
                          "--no-first-run", "--no-default-browser-check",
                          "https://gemini.google.com/app"], creationflags=0x00000008)
        for _ in range(40):
            if _porta_cdp_viva(porta):
                return True
            time.sleep(0.5)
    except Exception:
        pass
    return False


async def _capturar_cdp() -> dict:
    """Captura os cookies direto do Chrome de automação via CDP (o navegador decifra os
    cookies ele mesmo — contorna o App-Bound Encryption que travou o browser-cookie3).
    Depois de pegar os cookies, fecha o navegador (Browser.close, desligada limpa, sem
    ficar parado gastando recursos); a sessão continua guardada no perfil dele pra
    próxima captura. Só fica aberto na primeira configuração, esperando o login.
    Devolve os pares nome=valor dos cookies do Google, ou {} se não conseguiu."""
    porta = os.environ.get("GEMINI_WEB_CHROME_PORT", "9222").strip() or "9222"
    if not _porta_cdp_viva(porta) and not _abrir_chrome_cdp(porta):
        return {}
    try:
        alvo = json.loads(urllib.request.urlopen(
            f"http://127.0.0.1:{porta}/json/version", timeout=3).read().decode("utf-8"))
        ws_url = alvo.get("webSocketDebuggerUrl", "")
        if not ws_url:
            return {}
        import websockets
        async with websockets.connect(ws_url, max_size=None, open_timeout=5) as ws:
            await ws.send(json.dumps({"id": 1, "method": "Storage.getCookies"}))
            resposta = json.loads(await asyncio.wait_for(ws.recv(), 10))
            cookies = (resposta.get("result") or {}).get("cookies") or []
            pares = {c["name"]: c["value"] for c in cookies
                     if c.get("name") and c.get("value") and str(c.get("domain", "")).endswith("google.com")}
            if pares.get("__Secure-1PSID"):
                # já tem sessão: fecha o navegador de forma limpa (Browser.close) pra não
                # ficar aberto parado; a sessão continua guardada no perfil dele
                try:
                    await ws.send(json.dumps({"id": 2, "method": "Browser.close"}))
                    await asyncio.wait_for(ws.recv(), 10)
                except Exception:
                    pass  # o Chrome encerra e derruba a conexão no meio do recv: normal
            return pares
    except Exception:
        return {}


async def _iniciar(lib, base: dict):
    """GeminiClient com o jar base completo (o par principal vai no construtor, os extras
    no jar do cliente)."""
    cliente = lib.GeminiClient(base.get("__Secure-1PSID", ""),
                               base.get("__Secure-1PSIDTS", "") or None,
                               proxy=proxy() or None)
    extras = {k: v for k, v in base.items() if k not in ("__Secure-1PSID", "__Secure-1PSIDTS")}
    if extras:
        cliente.cookies = extras
    await cliente.init(timeout=TIMEOUT, auto_refresh=True, refresh_interval=600)
    return cliente


def _guardar_jar(cliente):
    """Persiste o jar vivo (com o 1PSIDTS renovado) no store durável."""
    pares = {}
    try:
        for cookie in cliente.cookies.jar:
            if cookie.value:
                pares[str(cookie.name)] = str(cookie.value)
    except Exception:
        return
    if pares.get("__Secure-1PSID"):
        _armazem_salvar(pares)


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
        from gemini_webapi.constants import AccountStatus
        base = _cookies_base()
        cliente = await _iniciar(lib, base)
        if cliente.account_status == AccountStatus.UNAUTHENTICATED:
            # cookies vencidos: antes de desistir, captura a sessão do Chrome de automação
            capturados = await _capturar_cdp()
            try:
                await asyncio.wait_for(cliente.close(), 30)
            except Exception:
                pass
            if capturados.get("__Secure-1PSID"):
                cliente = await _iniciar(lib, {**base, **capturados})
                if cliente.account_status == AccountStatus.UNAUTHENTICATED:
                    try:
                        await asyncio.wait_for(cliente.close(), 30)
                    except Exception:
                        pass
                    raise ia_situacao.IaIndisponivel(MSG_CHAVE)
            else:
                raise ia_situacao.IaIndisponivel(MSG_CHAVE)
        _cliente = cliente
        _guardar_jar(cliente)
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
