# -*- coding: utf-8 -*-
"""Tradução das falas com o Claude Code CLI local (`claude -p`), lendo as folhas
de leitura (recortes numerados dos balões). Mesmo esquema do `ia_situacao.py`:
assinatura do usuário, pasta temporária, sem MCP, sem sessão gravada."""
import json
import os
import subprocess
from typing import List

import ia_situacao

SCHEMA = {
    "type": "object",
    "properties": {
        "itens": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "texto": {"type": "string"},
                "estilo": {"type": "string", "enum": ["n", "s", "g", "x"]},
            },
            "required": ["id", "texto", "estilo"], "additionalProperties": False}},
        "glossario": {"type": "array", "items": {
            "type": "object",
            "properties": {"en": {"type": "string"}, "pt": {"type": "string"}},
            "required": ["en", "pt"], "additionalProperties": False}},
        "resumo": {"type": "string"},
    },
    "required": ["itens", "glossario", "resumo"],
    "additionalProperties": False,
}

PROMPT = """Você é tradutor de manhwa (scanlation) do inglês para o português do Brasil.

Obra: {titulo}
Capítulo: {capitulo}
{contexto}
Leia com a ferramenta Read TODAS estas imagens, na ordem (são recortes numerados — número vermelho no canto — dos balões do capítulo, na ordem de leitura):
{folhas}

Para CADA número que aparece nas imagens devolva um item em "itens":
- "texto": a fala traduzida para português do Brasil natural, como uma scan brasileira faria — com sentido, gírias leves quando couber, sem tradução literal. Use MAIÚSCULAS (como o original). Mantenha reticências, "?!" e gagueira ("E-ESPERA"). Onomatopeias em inglês dentro de balão viram as brasileiras (ex.: "UGH" → "ARGH").
- "estilo": "n" fala normal; "s" grito/fala em negrito-itálico; "g" grito ENORME (letras gigantes) ou fala gaguejada/desesperada; "x" NÃO é texto a traduzir (recorte que não é texto, letras coreanas, marca d'água, créditos da scan, propaganda, só pontuação tipo "......" → nesse caso repita a pontuação em "texto" e use "n").
Use o recorte vizinho para entender quem fala. Nomes próprios: mantenha a grafia do inglês, a não ser que o glossário diga outra coisa. Técnicas e títulos: traduza com o termo que as scans brasileiras usam (pesquise na internet se não souber).
Em "glossario" liste nomes/termos importantes deste capítulo (en → pt) para manter nos próximos.
Em "resumo" escreva 2 ou 3 frases sobre o que aconteceu no capítulo (servirá de contexto pro próximo)."""


def traduzir(titulo: str, capitulo: str, folhas: List[str], glossario: dict, resumo_anterior: str,
             pasta: str) -> dict:
    cmd = ia_situacao._cli()
    if not cmd:
        raise ia_situacao.IaIndisponivel("Claude Code CLI não encontrado (defina CLAUDE_CLI_PATH).")
    contexto = ""
    if resumo_anterior:
        contexto += f"Resumo do capítulo anterior: {resumo_anterior}\n"
    if glossario:
        g = "; ".join(f"{k} → {v}" for k, v in list(glossario.items())[:80])
        contexto += f"Glossário já usado nesta obra (siga): {g}\n"
    prompt = PROMPT.format(titulo=titulo, capitulo=capitulo, contexto=contexto,
                           folhas="\n".join(f"- {os.path.abspath(f)}" for f in folhas))
    args = [*cmd, "-p", prompt, "--output-format", "json", "--json-schema", json.dumps(SCHEMA),
            "--allowedTools", "Read,WebSearch,WebFetch",
            "--disallowedTools", "Bash,Edit,Write,NotebookEdit,Glob,Grep,Task",
            "--strict-mcp-config", "--no-session-persistence"]
    return _rodar(args, pasta)


def _rodar(args: list, pasta: str, entrada: str = None) -> dict:
    """Roda o `claude -p` e devolve o structured_output. `entrada` = prompt pelo stdin
    (a linha de comando do Windows não passa de ~32 mil caracteres)."""
    modelo = os.environ.get("TRADUCAO_IA_MODEL")
    if modelo:
        args = args + ["--model", modelo]
    timeout = int(os.environ.get("TRADUCAO_IA_TIMEOUT", "1500"))
    try:
        extra = {"input": entrada} if entrada is not None else {"stdin": subprocess.DEVNULL}
        proc = subprocess.run(args, cwd=pasta, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, **extra)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"A IA passou de {timeout}s traduzindo.")
    if proc.returncode != 0 and not proc.stdout.strip():
        raise ia_situacao._erro_geral(proc.stderr) or RuntimeError(
            f"Claude Code saiu com código {proc.returncode}: {proc.stderr.strip()[:300]}")
    dados = json.loads(proc.stdout)
    if isinstance(dados, list):
        dados = next((e for e in reversed(dados) if isinstance(e, dict) and e.get("type") == "result"), {})
    if dados.get("is_error"):
        texto = str(dados.get("result") or dados.get("subtype"))
        raise ia_situacao._erro_geral(texto) or RuntimeError(f"Claude Code devolveu erro: {texto[:300]}")
    out = dados.get("structured_output")
    if not isinstance(out, dict):
        texto = (dados.get("result") or "").strip()
        ini, fim = texto.find("{"), texto.rfind("}")
        if ini < 0 or fim <= ini:
            raise RuntimeError(f"Resposta sem JSON: {texto[:200]!r}")
        out = json.loads(texto[ini:fim + 1])
    return out


_ITEM = SCHEMA["properties"]["itens"]["items"]
SCHEMA_LOTE = {
    "type": "object",
    "properties": {
        "capitulos": {"type": "array", "items": {
            "type": "object",
            "properties": {"capitulo": {"type": "string"}, "itens": {"type": "array", "items": _ITEM}},
            "required": ["capitulo", "itens"], "additionalProperties": False}},
        "glossario": SCHEMA["properties"]["glossario"],
        "resumo": {"type": "string"},
    },
    "required": ["capitulos", "glossario", "resumo"],
    "additionalProperties": False,
}

PROMPT_LOTE = """Você é tradutor de manhwa (scanlation) do inglês para o português do Brasil.

Obra: {titulo}
{contexto}
Abaixo estão as falas em inglês de {n} capítulo(s) seguidos, na ordem de leitura, já lidas por OCR.
Formato de cada linha: #id [marcas] texto
- O OCR erra letras às vezes ("DROPPE" = DROPPED, "FINITELY" = DEFINITELY): corrija pelo sentido.
- [escuro] = balão/caixa escura (narração, sistema, pensamento). [grande] = letra bem maior que a normal (grito). [enorme] = gigante.
- [IMAGEM] = o OCR não leu direito: LEIA o recorte com esse número nas imagens indicadas (ferramenta Read) e traduza o que está lá. O texto ao lado é só o palpite do OCR.
{folhas}
{falas}

Para CADA #id de cada capítulo devolva um item em "itens" (dentro do capítulo certo, "capitulo" = o número que aparece no cabeçalho):
- "texto": a fala traduzida para português do Brasil natural, como uma scan brasileira faria — com sentido e coerente com o que veio antes, gírias leves quando couber, sem tradução literal. Use MAIÚSCULAS. Mantenha reticências, "?!" e gagueira ("E-ESPERA"). Onomatopeias em inglês viram as brasileiras (ex.: "UGH" → "ARGH").
- "estilo": "n" fala normal; "s" grito/fala exaltada; "g" grito ENORME ou fala gaguejada/desesperada; "x" NÃO é texto a traduzir (recorte que não é texto, créditos da scan, propaganda, marca d'água, lixo do OCR sem sentido). Só pontuação ("......") → repita em "texto" com "n".
Uma fala pode estar quebrada em dois #id seguidos (o mesmo balão): traduza cada pedaço de forma que juntos façam sentido.
Nomes próprios: mantenha a grafia do inglês, a não ser que o glossário diga outra coisa. Técnicas e títulos: use o termo que as scans brasileiras usam e mantenha igual em todos os capítulos.
Em "glossario" liste nomes/termos importantes destes capítulos (en → pt) para manter nos próximos.
Em "resumo" escreva 3 a 5 frases sobre a história até o fim do último capítulo (servirá de contexto pros próximos)."""


def _marcas(f: dict, base) -> str:
    m = []
    if f.get("escuro"):
        m.append("escuro")
    if base and f.get("alt"):
        r = f["alt"] / base
        if r >= 2.0:
            m.append("enorme")
        elif r >= 1.4:
            m.append("grande")
    if f.get("duvida"):
        m.append("IMAGEM")
    return f"[{', '.join(m)}] " if m else ""


def traduzir_lote(titulo: str, capitulos: List[dict], glossario: dict, resumo_anterior: str, pasta: str) -> dict:
    """capitulos = [{"num": "12", "falas": [ocr.ler_blocos...], "base": altura típica, "folhas": [png]}].
    Uma chamada só pra todos, com o contexto (resumo + glossário) passado adiante."""
    cmd = ia_situacao._cli()
    if not cmd:
        raise ia_situacao.IaIndisponivel("Claude Code CLI não encontrado (defina CLAUDE_CLI_PATH).")
    contexto = ""
    if resumo_anterior:
        contexto += f"História até aqui: {resumo_anterior}\n"
    if glossario:
        g = "; ".join(f"{k} → {v}" for k, v in list(glossario.items())[:120])
        contexto += f"Glossário já usado nesta obra (siga): {g}\n"
    blocos_txt, folhas = [], []
    for c in capitulos:
        blocos_txt.append(f"\n=== CAPÍTULO {c['num']} ===")
        for f in c["falas"]:
            blocos_txt.append(f"#{f['id']} {_marcas(f, c.get('base'))}{f['en']}")
        folhas += [(c["num"], p) for p in c.get("folhas") or []]
    folhas_txt = ""
    if folhas:
        folhas_txt = "Imagens dos recortes [IMAGEM] (número vermelho = #id):\n" + "\n".join(
            f"- capítulo {n}: {os.path.abspath(p)}" for n, p in folhas)
    prompt = PROMPT_LOTE.format(titulo=titulo, contexto=contexto, n=len(capitulos), folhas=folhas_txt,
                                falas="\n".join(blocos_txt))
    ferramentas = "Read" if folhas else ""
    args = [*cmd, "-p", "--output-format", "json", "--json-schema", json.dumps(SCHEMA_LOTE),
            "--disallowedTools", "Bash,Edit,Write,NotebookEdit,Glob,Grep,Task,WebSearch,WebFetch",
            "--strict-mcp-config", "--no-session-persistence"]
    if ferramentas:
        args += ["--allowedTools", ferramentas]
    return _rodar(args, pasta, entrada=prompt)


SCHEMA_SLUG = {
    "type": "object",
    "properties": {"nome_ingles": {"type": "string"}, "slug": {"type": "string"}},
    "required": ["nome_ingles", "slug"], "additionalProperties": False,
}

PROMPT_SLUG = """Preciso achar a obra (manhwa) "{titulo}" no site da Asura Scans (asurascans.com).
O título pode estar em português, em inglês, ou como "Nome em português - Nome em inglês".
Resultados da busca do site (slug = nome):
{candidatos}

Responda:
- "nome_ingles": o nome oficial em inglês da obra (pesquise na internet se precisar).
- "slug": o slug da lista acima que é EXATAMENTE essa obra, ou "" se nenhum for."""


def escolher_slug(titulo: str, candidatos: list) -> dict:
    cmd = ia_situacao._cli()
    if not cmd:
        raise ia_situacao.IaIndisponivel("Claude Code CLI não encontrado (defina CLAUDE_CLI_PATH).")
    lista = "\n".join(f"- {c['slug']} = {c['nome']}" for c in candidatos[:40]) or "(nenhum)"
    import tempfile
    args = [*cmd, "-p", PROMPT_SLUG.format(titulo=titulo, candidatos=lista), "--output-format", "json",
            "--json-schema", json.dumps(SCHEMA_SLUG), "--allowedTools", "WebSearch,WebFetch",
            "--disallowedTools", "Bash,Edit,Write,NotebookEdit,Read,Glob,Grep,Task",
            "--strict-mcp-config", "--no-session-persistence"]
    with tempfile.TemporaryDirectory(prefix="manhwa_slug_") as pasta:
        try:
            proc = subprocess.run(args, cwd=pasta, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=300, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            raise RuntimeError("A IA passou de 300s procurando a obra.")
    if proc.returncode != 0 and not proc.stdout.strip():
        raise ia_situacao._erro_geral(proc.stderr) or RuntimeError(proc.stderr.strip()[:300])
    dados = json.loads(proc.stdout)
    if isinstance(dados, list):
        dados = next((e for e in reversed(dados) if isinstance(e, dict) and e.get("type") == "result"), {})
    if dados.get("is_error"):
        texto = str(dados.get("result") or dados.get("subtype"))
        raise ia_situacao._erro_geral(texto) or RuntimeError(texto[:300])
    out = dados.get("structured_output") or {}
    return {"nome_ingles": str(out.get("nome_ingles") or ""), "slug": str(out.get("slug") or "")}
