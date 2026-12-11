# -*- coding: utf-8 -*-
"""Revisão por IA, com o mesmo motor da tradução (`ia._gerar_json`: hoje o Gemini web e, se
ele falhar, o Gemini pela API). Duas revisões:

- `revisar_pares`: pares inglês → scan BR casados automaticamente (referencia.extrair). A IA
  descarta os que casaram errado e corrige SÓ os erros de leitura do OCR no texto da scan (não
  retraduz). Melhora os exemplos que vão pro prompt e a régua das medições.
- `revisar_traducao`: segunda passada no lote traduzido — sentido, nomes/termos do glossário,
  inglês que sobrou, gênero/tratamento pela cena, frases cortadas, estilo. Devolve só o que muda.

Se a revisão falhar (limite, erro, resposta ruim), fica o que já existia: nunca piora o resultado."""
import os
from typing import List, Tuple

from . import ia

REVISAR = os.environ.get("TRADUCAO_REVISAO", "1") != "0"
LOTE_PARES = 60

SCHEMA_PARES = {
    "type": "object",
    "properties": {"pares": {"type": "array", "items": {
        "type": "object",
        "properties": {"i": {"type": "integer"}, "ok": {"type": "boolean"}, "pt": {"type": "string"}},
        "required": ["i", "ok", "pt"], "additionalProperties": False}}},
    "required": ["pares"], "additionalProperties": False,
}

PROMPT_PARES = """Estou montando exemplos de como uma scan brasileira traduziu um manhwa. Um programa leu por OCR o capítulo em inglês e o mesmo capítulo da scan BR e casou as falas pela posição na página. O OCR erra letras e o casamento às vezes pega o balão errado.
{obra}
Pares (#i INGLÊS || SCAN BR):
{pares}

Para CADA #i devolva um item em "pares":
- "ok": false se o português NÃO é a tradução daquela fala em inglês (casou com o balão vizinho, é só um pedaço de outra fala, é lixo de OCR, créditos/propaganda). Na dúvida razoável, false.
- "pt": o texto da scan BR com SÓ os erros de leitura do OCR corrigidos (letra trocada, acento que faltou, palavra colada ou partida, pontuação lida errado). NÃO retraduza, NÃO melhore o estilo, NÃO troque palavras que a scan escolheu: tem que ser exatamente o que a scan escreveu. Em MAIÚSCULAS. Se "ok" for false, repita o texto como veio.

RESPONDA SÓ COM UM JSON (sem texto antes ou depois, sem markdown): {{"pares": [{{"i": 0, "ok": true, "pt": "..."}}]}}"""


def _validar_pares(out: dict) -> dict:
    itens = []
    for p in (out or {}).get("pares") or []:
        if isinstance(p, dict):
            try:
                itens.append({"i": int(p["i"]), "ok": bool(p.get("ok")), "pt": str(p.get("pt") or "")})
            except (KeyError, TypeError, ValueError):
                continue
    return {"pares": itens}


def disponivel() -> bool:
    """Só revisa quando a tradução está na API (Gemini). Com o Claude escolhido no painel, não
    gasta o limite dele com revisão."""
    return REVISAR and ia.motor() == "api"


def revisar_pares(pares: List[dict], obra: str = "") -> List[dict]:
    """Devolve os pares revisados (os descartados saem), cada um com "revisado": True e
    "pt_ocr" (o texto original do OCR) quando a IA corrigiu algo. Pedaço que falhar fica como veio."""
    if not pares or not disponivel():
        return pares
    saida = []
    for ini in range(0, len(pares), LOTE_PARES):
        bloco = pares[ini:ini + LOTE_PARES]
        linhas = "\n".join(f"#{i} {p['en']} || {p['pt']}" for i, p in enumerate(bloco))
        prompt = PROMPT_PARES.format(obra=f"Obra: {obra}\n" if obra else "", pares=linhas)
        try:
            r = ia._gerar_json(prompt, None, _validar_pares)
        except Exception as exc:
            print(f"⚠️ revisão dos pares falhou ({str(exc)[:120]}); ficam como vieram.")
            saida += bloco
            continue
        veredito = {p["i"]: p for p in r["pares"]}
        for i, p in enumerate(bloco):
            v = veredito.get(i)
            if v is None:  # a IA pulou esse: fica como veio
                saida.append(p)
                continue
            if not v["ok"]:
                continue
            novo = dict(p, revisado=True)
            pt = v["pt"].strip().upper()
            if pt and pt != p["pt"]:
                novo["pt_ocr"], novo["pt"] = p["pt"], pt
            saida.append(novo)
    return saida


SCHEMA_REVISAO = {
    "type": "object",
    "properties": {"correcoes": {"type": "array", "items": {
        "type": "object",
        "properties": {"capitulo": {"type": "string"}, "id": {"type": "integer"}, "texto": {"type": "string"},
                       "estilo": {"type": "string", "enum": ["n", "s", "g", "x"]}, "motivo": {"type": "string"}},
        "required": ["capitulo", "id", "texto", "estilo", "motivo"], "additionalProperties": False}}},
    "required": ["correcoes"], "additionalProperties": False,
}

PROMPT_REVISAO = """Você é o REVISOR de uma scan brasileira de manhwa. Outro tradutor fez o rascunho abaixo (inglês → português do Brasil, no estilo das scans BR). Sua tarefa é achar e corrigir ERROS, não reescrever o que está bom.

Obra: {titulo}
{contexto}{exemplos}
{folhas}

Falas (#id [estilo] INGLÊS => RASCUNHO):
{falas}

Procure, fala por fala e olhando a cena nas páginas:
1. Sentido errado, trecho do inglês que faltou ou informação inventada.
2. Nome, termo ou técnica diferente do glossário/dos exemplos da scan, ou escrito de jeitos diferentes no mesmo capítulo.
3. Inglês que ficou sem traduzir (fora nomes próprios e onomatopeias no padrão das scans).
4. Gênero ou tratamento errado pela cena (OBRIGADO/OBRIGADA, ELE/ELA, VOCÊ/SENHOR/MESTRE).
5. Fala quebrada em dois #id do mesmo balão que, juntos, não fazem sentido ou repetem palavra.
6. "Traduzês" ou literal demais que soa estranho em português (veja o jeito da scan nos exemplos).
7. Estilo errado: "x" em texto que é fala de verdade, ou fala normal marcada como grito.
Mantenha MAIÚSCULAS, reticências, "?!", gagueira e cortes no meio da frase.

Em "correcoes" devolva SÓ as falas que precisam mudar, com o texto final completo ("texto"), o estilo final ("estilo"), o capítulo do cabeçalho ("capitulo") e, em "motivo", poucas palavras do porquê. Se estiver tudo certo, devolva "correcoes": [].

RESPONDA SÓ COM UM JSON (sem texto antes ou depois, sem markdown): {{"correcoes": [{{"capitulo": "12", "id": 3, "texto": "...", "estilo": "n", "motivo": "..."}}]}}"""


def _validar_revisao(out: dict) -> dict:
    corr = []
    for c in (out or {}).get("correcoes") or []:
        if not isinstance(c, dict):
            continue
        try:
            corr.append({"capitulo": str(c.get("capitulo")), "id": int(c["id"]), "texto": str(c.get("texto") or ""),
                         "estilo": c.get("estilo") if c.get("estilo") in ("n", "s", "g", "x") else None,
                         "motivo": str(c.get("motivo") or "")})
        except (KeyError, TypeError, ValueError):
            continue
    return {"correcoes": corr}


def revisar_traducao(titulo: str, capitulos: List[dict], out: dict, contexto: str, exemplos: str,
                     folhas_txt: str, imagens: List[str]) -> Tuple[dict, List[dict]]:
    """Aplica as correções do revisor em `out` (o resultado de traduzir_lote). Devolve (out, correções)."""
    if not disponivel():
        return out, []
    rascunho = {(str(c["capitulo"]), int(i["id"])): i for c in out.get("capitulos") or [] for i in c["itens"]}
    linhas = []
    for c in capitulos:
        linhas.append(f"\n=== CAPÍTULO {c['num']} ===")
        for f in c["falas"]:
            it = rascunho.get((str(c["num"]), int(f["id"])))
            if it is None:
                continue
            linhas.append(f"#{f['id']} [{it['estilo']}] {f['en']} => {it['texto']}")
    glos = "; ".join(f"{g['en']} → {g['pt']}" for g in out.get("glossario") or [] if g.get("en"))
    ctx = contexto + (f"Glossário deste lote: {glos}\n" if glos else "")
    prompt = PROMPT_REVISAO.format(titulo=titulo, contexto=ctx, exemplos=exemplos, folhas=folhas_txt,
                                   falas="\n".join(linhas))
    try:
        r = ia._gerar_json(prompt, imagens, _validar_revisao)
    except Exception as exc:
        print(f"⚠️ revisão da tradução falhou ({str(exc)[:120]}); fica o rascunho.")
        return out, []
    feitas = []
    for c in r["correcoes"]:
        it = rascunho.get((c["capitulo"], c["id"]))
        if it is None or not c["texto"].strip():
            continue
        novo_texto = c["texto"].strip()
        novo_estilo = c["estilo"] or it["estilo"]
        if novo_texto == it["texto"] and novo_estilo == it["estilo"]:
            continue
        feitas.append({"capitulo": c["capitulo"], "id": c["id"], "antes": it["texto"], "depois": novo_texto,
                       "motivo": c["motivo"]})
        it["texto"], it["estilo"] = novo_texto, novo_estilo
    return out, feitas
