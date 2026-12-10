# -*- coding: utf-8 -*-
"""Tradução pelo Gemini no navegador (gemini.google.com), logado na conta do usuário,
pra não gastar o limite do Claude.

O Chrome usa um perfil próprio (`backend/.gemini_perfil`, fora do git). O login é
feito UMA vez pelo próprio usuário, numa janela visível:

    venv\\Scripts\\python -m traducao.gemini_web login

Depois disso a tradução roda sem janela (headless) com esse perfil. Cada pedido
abre uma conversa nova, cola o prompt, anexa as imagens de dúvida, espera a
resposta terminar e lê o JSON da última resposta.

Sem nenhum truque pra esconder a automação: se o Google bloquear (login ou uso),
levanta `GeminiIndisponivel` e a fila para."""
import json
import os
import sys
import threading
import time
from typing import List, Optional

PERFIL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".gemini_perfil")
URL = "https://gemini.google.com/app"
TIMEOUT_RESPOSTA = int(os.environ.get("GEMINI_TIMEOUT", "900"))
# Só um pedido por vez no navegador (o perfil do Chrome não abre em dois processos).
_trava = threading.Lock()

CAIXA = "rich-textarea div[contenteditable='true'], div.ql-editor[contenteditable='true']"
BOTAO_ENVIAR = "button.send-button, button[aria-label*='Send' i], button[aria-label*='Enviar' i]"
BOTAO_PARAR = "button[aria-label*='Stop' i], button[aria-label*='Parar' i], button.stop"
RESPOSTA = "model-response message-content, model-response .markdown"
ENTRAR = "a[href*='accounts.google.com/ServiceLogin'], a[href*='accounts.google.com/v3/signin']"
MARCAS_LIMITE = ("limit", "limite", "try again later", "tente novamente mais tarde", "you've reached",
                 "você atingiu", "come back", "volte")


import ia_situacao  # noqa: E402


class GeminiIndisponivel(ia_situacao.IaIndisponivel):
    """Deslogado / limite: a fila para (e retoma sozinha no limite)."""


MSG_LOGIN = ("O Gemini não está logado no navegador da tradução. No PC do backend rode: "
             "venv\\Scripts\\python -m traducao.gemini_web login")
MSG_LIMITE = "O Gemini atingiu o limite de uso agora. Tente de novo mais tarde."


def _abrir(p, headless: bool):
    return p.chromium.launch_persistent_context(
        PERFIL, channel="chrome", headless=headless, viewport={"width": 1280, "height": 900},
        accept_downloads=False)


def logado() -> Optional[bool]:
    """True/False, ou None se não deu pra saber (rede etc.)."""
    from playwright.sync_api import sync_playwright
    with _trava, sync_playwright() as p:
        ctx = _abrir(p, headless=True)
        try:
            pg = ctx.pages[0] if ctx.pages else ctx.new_page()
            pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
            return _esperar_estado(pg, 30) == "ok"
        except Exception:
            return None
        finally:
            ctx.close()


def _esperar_estado(pg, segundos: float) -> str:
    """"ok" (caixa de texto e sem botão de entrar), "login" ou "?"."""
    fim = time.time() + segundos
    while time.time() < fim:
        if "accounts.google.com" in pg.url or pg.locator(ENTRAR).count():
            return "login"
        if pg.locator(CAIXA).count():
            return "ok"
        time.sleep(1)
    return "?"


def login(minutos: int = 15) -> bool:
    """Abre o Chrome visível pro usuário entrar na conta. Fecha sozinho quando logar."""
    from playwright.sync_api import sync_playwright
    with _trava, sync_playwright() as p:
        ctx = _abrir(p, headless=False)
        pg = ctx.pages[0] if ctx.pages else ctx.new_page()
        pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
        fim = time.time() + minutos * 60
        ok = False
        while time.time() < fim:
            try:
                if "gemini.google.com" in pg.url and _esperar_estado(pg, 3) == "ok":
                    ok = True
                    break
            except Exception:
                pass
            time.sleep(2)
        time.sleep(3)  # deixa os cookies gravarem
        ctx.close()
        return ok


def _texto_resposta(pg) -> str:
    r = pg.locator(RESPOSTA)
    return r.nth(r.count() - 1).inner_text() if r.count() else ""


def perguntar(prompt: str, imagens: Optional[List[str]] = None, headless: bool = True) -> str:
    """Manda o prompt (e imagens) numa conversa nova e devolve o texto da resposta."""
    from playwright.sync_api import sync_playwright
    with _trava, sync_playwright() as p:
        ctx = _abrir(p, headless=headless)
        try:
            pg = ctx.pages[0] if ctx.pages else ctx.new_page()
            pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
            estado = _esperar_estado(pg, 40)
            if estado == "login":
                raise GeminiIndisponivel(MSG_LOGIN)
            if estado != "ok":
                raise RuntimeError("A página do Gemini não abriu a caixa de texto.")
            if imagens:
                _anexar(pg, imagens)
            caixa = pg.locator(CAIXA).first
            caixa.click()
            # Colar pelo evento de "paste" é muito mais rápido que digitar 50 mil caracteres.
            pg.evaluate("""(t) => {
                const el = document.querySelector("rich-textarea div[contenteditable='true'], div.ql-editor[contenteditable='true']");
                el.focus();
                const dt = new DataTransfer(); dt.setData('text/plain', t);
                el.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true}));
            }""", prompt)
            time.sleep(1)
            if len(caixa.inner_text().strip()) < min(len(prompt), 200) * 0.5:
                caixa.fill(prompt)  # o paste não pegou: preenche direto
            n_antes = pg.locator(RESPOSTA).count()
            enviar = pg.locator(BOTAO_ENVIAR).first
            enviar.wait_for(state="visible", timeout=30000)
            fim = time.time() + 120
            while enviar.is_disabled() and time.time() < fim:  # imagens ainda subindo
                time.sleep(1)
            enviar.click()
            return _esperar_resposta(pg, n_antes)
        finally:
            ctx.close()


def _anexar(pg, imagens: List[str]):
    entrada = pg.locator("input[type='file']")
    if not entrada.count():
        # abre o menu "+" / "Enviar arquivos" pra criar o input
        for sel in ("button[aria-label*='upload' i]", "button[aria-label*='Adicionar' i]",
                    "button[aria-label*='arquivo' i]", "button[aria-label*='file' i]"):
            b = pg.locator(sel)
            if b.count():
                b.first.click()
                time.sleep(1)
                break
        with pg.expect_file_chooser(timeout=15000) as fc:
            for sel in ("button[aria-label*='Upload files' i]", "button[aria-label*='Enviar arquivos' i]",
                        "[data-test-id='local-images-files-uploader-button']", "text=/Enviar arquivos|Upload files/i"):
                b = pg.locator(sel)
                if b.count():
                    b.first.click()
                    break
        fc.value.set_files(imagens)
    else:
        entrada.first.set_input_files(imagens)
    time.sleep(2 + len(imagens))


def _esperar_resposta(pg, n_antes: int) -> str:
    fim = time.time() + TIMEOUT_RESPOSTA
    while pg.locator(RESPOSTA).count() <= n_antes and time.time() < fim:
        time.sleep(1)
    ultimo, estavel = None, 0
    while time.time() < fim:
        gerando = pg.locator(BOTAO_PARAR).count() and pg.locator(BOTAO_PARAR).first.is_visible()
        t = _texto_resposta(pg)
        if t and t == ultimo and not gerando:
            estavel += 1
            if estavel >= 3:
                break
        else:
            estavel = 0
        ultimo = t
        time.sleep(2)
    else:
        raise RuntimeError(f"O Gemini passou de {TIMEOUT_RESPOSTA}s respondendo.")
    texto = ultimo or ""
    if len(texto) < 400 and any(m in texto.lower() for m in MARCAS_LIMITE) and "{" not in texto:
        raise GeminiIndisponivel(MSG_LIMITE)
    return texto


def extrair_json(texto: str) -> dict:
    ini, fim = texto.find("{"), texto.rfind("}")
    if ini < 0 or fim <= ini:
        raise RuntimeError(f"Resposta do Gemini sem JSON: {texto[:200]!r}")
    return json.loads(texto[ini:fim + 1])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "login":
        print("Abrindo o Chrome: entre na sua conta Google no Gemini. A janela fecha sozinha.")
        print("Logado!" if login() else "Não detectei o login (tempo esgotado).")
    elif len(sys.argv) > 1 and sys.argv[1] == "teste":
        print(perguntar('Responda só com este JSON: {"ok": true, "frase": "<traduza: I WILL KILL YOU>"}'))
    else:
        print(__doc__)
