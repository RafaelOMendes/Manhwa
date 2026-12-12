# -*- coding: utf-8 -*-
"""Memória da obra: o contexto que vai junto em toda tradução.

Fica no registro da pasta (`.traducao_claude.json`):
- "ficha": {"sinopse": história inteira até aqui (cresce, não é apagada),
            "recentes": o que aconteceu nos últimos capítulos,
            "personagens": [{"nome", "genero", "quem", "fala"}]}  (gênero pra concordância,
            quem é, como fala e como trata/é tratado: VOCÊ/SENHOR/MESTRE)
- "glossario": {en: pt} — nomes e termos (não perde os antigos; vai pro prompt só o que
  aparece no lote, mais os nomes dos personagens).
E em `.traducao_textos.json`: o inglês e o português de cada fala de cada capítulo traduzido
(pra continuidade — as últimas falas do capítulo anterior — e pra auditar depois)."""
import json
import os
import re
import threading
import unicodedata
from typing import Dict, List, Optional

TEXTOS = ".traducao_textos.json"
MAX_GLOSSARIO = 1500          # guardado
MAX_GLOSSARIO_PROMPT = 160    # mandado por lote (os que aparecem nas falas primeiro)
MAX_PERSONAGENS = 60
_trava = threading.RLock()


def _sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn").upper()


# ------------------------------------------------------------------ ficha

def ficha(reg: dict) -> dict:
    f = reg.get("ficha") or {}
    return {"sinopse": f.get("sinopse") or reg.get("resumo") or "", "recentes": f.get("recentes") or "",
            "personagens": list(f.get("personagens") or [])}


def _glossario_relevante(glos: Dict[str, str], texto_lote: str, nomes: List[str]) -> List[tuple]:
    alvo = " " + re.sub(r"[^A-Z0-9']+", " ", texto_lote.upper()) + " "
    dentro, fora = [], []
    for en, pt in glos.items():
        partes = [p.strip() for p in re.split(r"[/;]", en) if p.strip()]
        achou = any((" " + re.sub(r"[^A-Z0-9']+", " ", p.upper()).strip() + " ") in alvo for p in partes)
        (dentro if achou else fora).append((en, pt))
    nomes_up = {_sem_acento(n) for n in nomes}
    fixos = [g for g in fora if _sem_acento(g[0]) in nomes_up or _sem_acento(g[1]) in nomes_up]
    return (dentro + fixos)[:MAX_GLOSSARIO_PROMPT]


def contexto(reg: dict, texto_lote: str, ultimas: List[dict] = None, aprovados: List[dict] = None,
             obra: str = None) -> str:
    """O bloco de contexto do prompt: regras do revisor + ficha + glossário do lote + traduções aprovadas
    pelo revisor + como o capítulo anterior terminou."""
    f = ficha(reg)
    partes = []
    if obra:
        try:
            from . import calibracao
            r = calibracao.regras_txt(obra, "traducao")
            if r:
                partes.append(r.rstrip())
            if aprovados is None:
                aprovados = calibracao.aprovados(obra)
        except Exception:
            pass
    if f["sinopse"]:
        partes.append(f"HISTÓRIA ATÉ AQUI: {f['sinopse']}")
    if f["recentes"]:
        partes.append(f"ÚLTIMOS CAPÍTULOS: {f['recentes']}")
    if f["personagens"]:
        linhas = []
        for p in f["personagens"][:MAX_PERSONAGENS]:
            g = {"m": "homem", "f": "mulher"}.get((p.get("genero") or "").lower()[:1], p.get("genero") or "?")
            extra = "; ".join(x for x in (p.get("quem"), p.get("fala")) if x)
            linhas.append(f"- {p.get('nome')} ({g}){': ' + extra if extra else ''}")
        partes.append("PERSONAGENS (use pra concordância de gênero, tratamento e jeito de falar):\n" + "\n".join(linhas))
    glos = _glossario_relevante(reg.get("glossario") or {}, texto_lote,
                                [p.get("nome", "") for p in f["personagens"]])
    if glos:
        partes.append("GLOSSÁRIO DA OBRA (use EXATAMENTE estas formas): " + "; ".join(f"{a} → {b}" for a, b in glos))
    if aprovados:
        partes.append("TRADUÇÕES APROVADAS PELO REVISOR HUMANO (o jeito certo — siga esse padrão de tom, termos e construção):\n"
                      + "\n".join(f"- {e['en']} → {e['pt']}" for e in aprovados[-60:]))
    if ultimas:
        partes.append("COMO O CAPÍTULO ANTERIOR TERMINOU (inglês → como traduzimos; mantenha a continuidade):\n"
                      + "\n".join(f"- {u['en']} → {u['pt']}" for u in ultimas))
    return ("\n".join(partes) + "\n") if partes else ""


def atualizar(reg: dict, out: dict):
    """Junta ao registro o que a IA devolveu: glossário, personagens, sinopse e resumo recente."""
    glos = reg.setdefault("glossario", {})
    for g in out.get("glossario") or []:
        if g.get("en") and g.get("pt"):
            glos.pop(g["en"], None)
            glos[g["en"]] = g["pt"]  # vai pro fim (mais recente)
    if len(glos) > MAX_GLOSSARIO:
        reg["glossario"] = dict(list(glos.items())[-MAX_GLOSSARIO:])
    f = reg.setdefault("ficha", {})
    if not f.get("sinopse") and reg.get("resumo"):
        f["sinopse"] = reg["resumo"]
    if out.get("sinopse"):
        f["sinopse"] = out["sinopse"]
    if out.get("resumo"):
        f["recentes"] = out["resumo"]
        reg["resumo"] = out["resumo"]  # compatibilidade
    pers = {(_sem_acento(p.get("nome"))): p for p in f.get("personagens") or [] if p.get("nome")}
    for p in out.get("personagens") or []:
        if not isinstance(p, dict) or not p.get("nome"):
            continue
        chave = _sem_acento(p["nome"])
        velho = pers.get(chave, {})
        pers[chave] = {k: (p.get(k) or velho.get(k) or "") for k in ("nome", "genero", "quem", "fala")}
        if velho.get("nome"):
            pers[chave]["nome"] = velho["nome"]  # mantém a grafia que já estava
    f["personagens"] = list(pers.values())[-MAX_PERSONAGENS:]


SCHEMA_FICHA = {
    "type": "object",
    "properties": {
        "sinopse": {"type": "string"},
        "personagens": {"type": "array", "items": {"type": "object", "properties": {
            "nome": {"type": "string"}, "genero": {"type": "string"}, "quem": {"type": "string"},
            "fala": {"type": "string"}}, "required": ["nome", "genero", "quem", "fala"]}},
        "glossario": {"type": "array", "items": {"type": "object", "properties": {
            "en": {"type": "string"}, "pt": {"type": "string"}}, "required": ["en", "pt"]}},
    },
    "required": ["sinopse", "personagens", "glossario"],
}

PROMPT_FICHA = """Vou traduzir o manhwa "{titulo}" do inglês para o português do Brasil e preciso de uma FICHA da obra para o tradutor manter tudo coerente.
{dados}
Monte a ficha usando o que você sabe da obra (se a conhece) e os dados acima. Só escreva o que tem certeza; na dúvida, deixe de fora.
- "sinopse": 6 a 12 frases com a premissa e a história até o ponto do resumo acima (em português).
- "personagens": os principais (até 25). "nome" como aparece no glossário/scan BR; "genero": "m" ou "f"; "quem": quem é em poucas palavras (papel, relação com o protagonista); "fala": como fala e trata os outros (formal/informal, chama alguém de SENHOR/MESTRE/IRMÃO, arrogante, tímida...).
- "glossario": nomes, lugares, técnicas, títulos e termos recorrentes (en → como as scans BR escrevem). Não repita os que já estão no glossário acima.

RESPONDA SÓ COM UM JSON (sem texto antes ou depois, sem markdown):
{{"sinopse": "...", "personagens": [{{"nome": "...", "genero": "m", "quem": "...", "fala": "..."}}], "glossario": [{{"en": "...", "pt": "..."}}]}}"""


def _validar_ficha(out: dict) -> dict:
    pers = [{k: str(p.get(k) or "") for k in ("nome", "genero", "quem", "fala")}
            for p in (out or {}).get("personagens") or [] if isinstance(p, dict) and p.get("nome")]
    glos = [{"en": str(g.get("en")), "pt": str(g.get("pt"))} for g in (out or {}).get("glossario") or []
            if isinstance(g, dict) and g.get("en") and g.get("pt")]
    if not (out or {}).get("sinopse") and not pers:
        raise ValueError("ficha vazia")
    return {"sinopse": str(out.get("sinopse") or ""), "personagens": pers, "glossario": glos}


def criar_ficha(titulo: str, reg: dict, exemplos: List[dict] = None) -> bool:
    """Monta a ficha (sinopse + personagens + termos) quando a obra ainda não tem. True se criou."""
    if (reg.get("ficha") or {}).get("personagens"):
        return False
    from . import ia
    dados = []
    if reg.get("resumo"):
        dados.append(f"Resumo dos capítulos mais recentes já traduzidos: {reg['resumo']}")
    if reg.get("glossario"):
        dados.append("Glossário já usado: " + "; ".join(f"{a} → {b}" for a, b in list(reg["glossario"].items())[-200:]))
    if exemplos:
        dados.append("Trechos de como a scan BR traduziu (inglês → scan BR):\n"
                     + "\n".join(f"- {e['en']} → {e['pt']}" for e in exemplos[:60]))
    try:
        out = ia._gerar_json(PROMPT_FICHA.format(titulo=titulo, dados="\n".join(dados)), None, _validar_ficha)
    except Exception as exc:
        print(f"⚠️ ficha da obra não foi criada ({str(exc)[:120]})")
        return False
    atualizar(reg, {"sinopse": out["sinopse"], "personagens": out["personagens"], "glossario": out["glossario"]})
    print(f"📒 ficha de {titulo}: {len(out['personagens'])} personagens, {len(out['glossario'])} termos")
    return True


# ------------------------------------------------------------------ textos traduzidos

def ler_textos(pasta: str) -> dict:
    try:
        with open(os.path.join(pasta, TEXTOS), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def gravar_textos(pasta: str, num: str, falas: List[dict], itens: dict, extra: Optional[dict] = None):
    """Guarda inglês + português de cada fala do capítulo `num` (itens = {id: (texto, estilo)})."""
    linhas = []
    for f in falas:
        t, e = itens.get(int(f["id"]), ("", "x"))
        linhas.append({"id": int(f["id"]), "en": f.get("en", ""), "pt": t, "estilo": e})
    with _trava:
        tudo = ler_textos(pasta)
        tudo[str(num)] = dict(extra or {}, falas=linhas)
        tmp = os.path.join(pasta, TEXTOS + ".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(tudo, f, ensure_ascii=False, indent=0)
        os.replace(tmp, os.path.join(pasta, TEXTOS))


def ultimas_falas(pasta: str, antes_de: float, n: int = 12) -> List[dict]:
    """As últimas falas traduzidas do capítulo anterior a `antes_de` (o mais próximo que existir)."""
    tudo = ler_textos(pasta)
    anteriores = []
    for k in tudo:
        try:
            if float(k) < float(antes_de):
                anteriores.append(float(k))
        except ValueError:
            continue
    if not anteriores:
        return []
    cap = tudo[f"{max(anteriores):g}"] if f"{max(anteriores):g}" in tudo else None
    if cap is None:
        return []
    ok = [f for f in cap.get("falas", []) if f.get("estilo") != "x" and f.get("pt") and len(f.get("en", "")) > 3]
    return ok[-n:]
