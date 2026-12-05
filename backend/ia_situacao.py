# -*- coding: utf-8 -*-
"""Pergunta a uma IA, com busca na web, se um manhwa está em hiato, acabou ou
segue saindo.

Usa o Claude Code CLI local (`claude -p`, o mesmo da automação do Trello) em modo
headless: roda com a assinatura do usuário, sem chave de API. Só as ferramentas
WebSearch/WebFetch ficam liberadas, numa pasta temporária vazia (sem CLAUDE.md
nem arquivos do projeto), sem MCP e sem gravar sessão. A resposta sai em JSON
validado por `--json-schema`.

Variáveis de ambiente (opcionais):
- `CLAUDE_CLI_PATH`: caminho do executável (padrão: `claude` no PATH)
- `SAUDE_IA_MODEL`: modelo (padrão: o configurado no Claude Code)
- `SAUDE_IA_TIMEOUT`: segundos por manhwa (padrão 300)
"""
import json
import os
import shutil
import subprocess
import tempfile
from datetime import datetime
from typing import Optional

MSG_LOGIN = ("O Claude Code deste PC está deslogado (sessão expirada). No PC do backend, abra um terminal, "
             "rode `claude` e use /login (ou `claude auth login`); depois clique em \"Só IA nos parados\".")
MSG_LIMITE = "A assinatura do Claude atingiu o limite de uso agora. Tente de novo mais tarde."


class IaIndisponivel(RuntimeError):
    """A IA não roda para NINGUÉM agora (deslogado, limite de uso): a rodada para
    em vez de repetir a mesma falha em cada manhwa."""


def _erro_geral(texto: str):
    """IaIndisponivel com a mensagem certa se o erro é de login/limite; senão None."""
    t = (texto or "").lower()
    if any(m in t for m in ("authenticate", "oauth", "not logged in", "/login", "invalid api key",
                            "please run /login", "unauthorized")):
        return IaIndisponivel(MSG_LOGIN)
    if any(m in t for m in ("usage limit", "limit reached", "rate limit", "credit balance", "session limit",
                            "hit your limit", "you've hit your")):
        return IaIndisponivel(MSG_LIMITE)
    return None


SITUACOES = ("andamento", "hiato", "finalizado", "cancelado", "desconhecido")
CONFIANCAS = ("alta", "media", "baixa")

SCHEMA = {
    "type": "object",
    "properties": {
        "situacao": {"type": "string", "enum": list(SITUACOES)},
        "confianca": {"type": "string", "enum": list(CONFIANCAS)},
        "resumo": {"type": "string"},
        "fontes": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["situacao", "confianca", "resumo", "fontes"],
    "additionalProperties": False,
}

PROMPT = """Pesquise na internet a situação de lançamento ORIGINAL (na Coreia, China ou Japão) desta obra:

Título: {titulo}
O título costuma vir como "Nome em português - Nome em inglês"; pesquise principalmente pelo nome em inglês e pelo nome original.

Contexto: um canal brasileiro de tradução postava os capítulos num tópico do Telegram, mas o último capítulo foi postado em {ultimo_post} ({dias} dias atrás). Isso pode ser atraso da tradução, não da obra.

Decida qual é a situação da OBRA ORIGINAL hoje ({hoje}):
- "andamento": ainda sai capítulo novo regularmente (o atraso é só da tradução)
- "hiato": a obra original está pausada / em hiato / em pausa de temporada
- "finalizado": a obra original terminou (história concluída)
- "cancelado": a obra foi cancelada / descontinuada sem final
- "desconhecido": não achou informação confiável

Use fontes como MangaUpdates, Webtoon, Naver, Kakao, Ridi, Bilibili, Novel Updates, Reddit ou wikis. Em "confianca" diga "alta" só se uma fonte confiável e recente confirma. Em "resumo", escreva 1 ou 2 frases em português do Brasil, citando o último capítulo original e a data se encontrar. Em "fontes", liste as URLs que usou."""


def _cli() -> Optional[list]:
    caminho = os.environ.get("CLAUDE_CLI_PATH") or shutil.which("claude")
    if not caminho:
        return None
    # .cmd/.bat (npm no Windows) precisa passar pelo cmd.
    if caminho.lower().endswith((".cmd", ".bat")):
        return ["cmd", "/c", caminho]
    return [caminho]


def cli_disponivel() -> bool:
    return _cli() is not None


def esta_logado() -> Optional[bool]:
    """`claude auth status` (não gasta uso): True/False, ou None se não deu pra saber."""
    cmd = _cli()
    if not cmd:
        return False
    try:
        proc = subprocess.run([*cmd, "auth", "status"], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=30, stdin=subprocess.DEVNULL)
        return bool(json.loads(proc.stdout).get("loggedIn"))
    except Exception:
        return None


def montar_prompt(titulo: str, ultimo_post: Optional[datetime], agora: datetime) -> str:
    if ultimo_post:
        dias = (agora - ultimo_post).days
        quando = ultimo_post.strftime("%d/%m/%Y")
    else:
        dias, quando = "?", "data desconhecida"
    return PROMPT.format(titulo=titulo, ultimo_post=quando, dias=dias, hoje=agora.strftime("%d/%m/%Y"))


def interpretar_saida(stdout: str) -> dict:
    """Extrai o veredito da saída do `--output-format json`.

    Com `--json-schema`, o objeto vem em `structured_output`; se faltar, tenta o
    texto de `result` como JSON. Valida os enums — o que vier fora vira
    `desconhecido`/`baixa`."""
    dados = json.loads(stdout)
    if isinstance(dados, list):  # algumas versões devolvem a lista de eventos
        dados = next((e for e in reversed(dados) if isinstance(e, dict) and e.get("type") == "result"), {})
    if dados.get("is_error"):
        texto = str(dados.get('result') or dados.get('subtype'))
        raise _erro_geral(texto) or RuntimeError(f"Claude Code devolveu erro: {texto}")
    veredito = dados.get("structured_output")
    if not isinstance(veredito, dict):
        texto = (dados.get("result") or "").strip()
        ini, fim = texto.find("{"), texto.rfind("}")
        if ini < 0 or fim <= ini:
            raise RuntimeError(f"Resposta sem JSON: {texto[:200]!r}")
        veredito = json.loads(texto[ini:fim + 1])
    situacao = veredito.get("situacao")
    confianca = veredito.get("confianca")
    fontes = veredito.get("fontes") or []
    return {
        "situacao": situacao if situacao in SITUACOES else "desconhecido",
        "confianca": confianca if confianca in CONFIANCAS else "baixa",
        "resumo": str(veredito.get("resumo") or "").strip()[:1000],
        "fontes": [str(u) for u in fontes if isinstance(u, str) and u.startswith("http")][:8],
    }


def verificar(titulo: str, ultimo_post: Optional[datetime], agora: datetime) -> dict:
    """Roda o Claude Code e devolve `{situacao, confianca, resumo, fontes}`.

    Bloqueante (subprocess): chame via `asyncio.to_thread`. Lança RuntimeError
    se o CLI não existe, estoura o tempo ou responde algo ilegível."""
    cmd = _cli()
    if not cmd:
        raise RuntimeError("Claude Code CLI não encontrado (defina CLAUDE_CLI_PATH).")
    args = [
        *cmd, "-p", montar_prompt(titulo, ultimo_post, agora),
        "--output-format", "json",
        "--json-schema", json.dumps(SCHEMA),
        "--allowedTools", "WebSearch,WebFetch",
        "--disallowedTools", "Bash,Edit,Write,NotebookEdit,Read,Glob,Grep,Task",
        "--strict-mcp-config",
        "--no-session-persistence",
    ]
    modelo = os.environ.get("SAUDE_IA_MODEL")
    if modelo:
        args += ["--model", modelo]
    timeout = int(os.environ.get("SAUDE_IA_TIMEOUT", "300"))
    with tempfile.TemporaryDirectory(prefix="manhwa_ia_") as pasta:
        try:
            proc = subprocess.run(args, cwd=pasta, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=timeout, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"A IA passou de {timeout}s sem responder.")
    if proc.returncode != 0 and not proc.stdout.strip():
        raise _erro_geral(proc.stderr) or RuntimeError(
            f"Claude Code saiu com código {proc.returncode}: {proc.stderr.strip()[:300]}")
    return interpretar_saida(proc.stdout)
