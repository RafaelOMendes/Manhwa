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
    "properties": {
        "correcoes": {"type": "array", "items": {
            "type": "object",
            "properties": {"capitulo": {"type": "string"}, "id": {"type": "integer"}, "texto": {"type": "string"},
                           "estilo": {"type": "string", "enum": ["n", "s", "g", "x"]}, "motivo": {"type": "string"}},
            "required": ["capitulo", "id", "texto", "estilo", "motivo"], "additionalProperties": False}},
        "notas": {"type": "array", "items": {
            "type": "object", "properties": {"capitulo": {"type": "string"}, "nota": {"type": "integer"}},
            "required": ["capitulo", "nota"], "additionalProperties": False}},
    },
    "required": ["correcoes", "notas"], "additionalProperties": False,
}

PROMPT_REVISAO = """Você é o REVISOR-CHEFE de uma scan brasileira de manhwa. Outro tradutor fez o rascunho abaixo (inglês → português do Brasil, no estilo das scans BR). Sua tarefa é achar e corrigir TODOS os erros — o leitor não pode perceber que foi máquina — sem reescrever o que já está bom.

Obra: {titulo}
{contexto}{exemplos}
{folhas}

Falas (#id [estilo] INGLÊS => RASCUNHO):
{falas}
{alertas}
Leia o capítulo inteiro em português, do começo ao fim, como um leitor brasileiro, e confira fala por fala olhando a cena nas páginas:
1. Sentido errado, trecho do inglês que faltou ou informação inventada; frase que não faz sentido com a anterior/seguinte.
2. Nome, termo ou técnica diferente do glossário/da ficha/dos exemplos, ou escrito de jeitos diferentes.
3. Inglês que ficou sem traduzir (fora nomes próprios e onomatopeias no padrão das scans).
4. Gênero ou tratamento errado (veja os PERSONAGENS e a cena: OBRIGADO/OBRIGADA, ELE/ELA, VOCÊ/SENHOR/MESTRE).
5. Personagem falando fora do jeito dele (o nobre falando gíria, o arrogante educado demais...).
6. Fala quebrada em dois #id do mesmo balão que, juntos, não fazem sentido ou repetem palavra.
7. "Traduzês" ou literal demais ("O PLANO SE MOSTROU UM SUCESSO" → "O PLANO DEU CERTO"); erro de português (concordância, crase, ortografia).
8. Estilo errado: "x" em texto que é fala de verdade, ou fala normal marcada como grito.
Mantenha MAIÚSCULAS, reticências, "?!", gagueira e cortes no meio da frase.

Em "correcoes" devolva SÓ as falas que precisam mudar, com o texto final completo ("texto"), o estilo final ("estilo"), o capítulo do cabeçalho ("capitulo") e, em "motivo", a categoria e poucas palavras (ex.: "gênero: Kibier é mulher").
Em "notas" dê, para cada capítulo, a nota 0–100 da tradução JÁ COM as suas correções (100 = indistinguível de uma boa scan BR; tire pontos por cada problema que ainda sobrar, por menor que seja).

RESPONDA SÓ COM UM JSON (sem texto antes ou depois, sem markdown): {{"correcoes": [{{"capitulo": "12", "id": 3, "texto": "...", "estilo": "n", "motivo": "..."}}], "notas": [{{"capitulo": "12", "nota": 90}}]}}"""

RODADAS = int(os.environ.get("TRADUCAO_REVISAO_RODADAS", "2"))
NOTA_BOA = int(os.environ.get("TRADUCAO_NOTA_BOA", "88"))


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
    notas = {}
    for n in (out or {}).get("notas") or []:
        try:
            notas[str(n.get("capitulo")).strip()] = max(0, min(100, int(n["nota"])))
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    return {"correcoes": corr, "notas": notas}


def _alertas(capitulos: List[dict], rascunho: dict, glossario: dict) -> dict:
    from . import checagens
    por_cap = {}
    for c in capitulos:
        itens = {int(f["id"]): (rascunho[(str(c["num"]), int(f["id"]))]["texto"],
                                rascunho[(str(c["num"]), int(f["id"]))]["estilo"])
                 for f in c["falas"] if (str(c["num"]), int(f["id"])) in rascunho}
        por_cap[str(c["num"])] = checagens.checar(c["falas"], itens, glossario)
    return por_cap


def revisar_traducao(titulo: str, capitulos: List[dict], out: dict, contexto: str, exemplos: str,
                     folhas_txt: str, imagens: List[str], glossario: dict = None) -> Tuple[dict, List[dict]]:
    """Revisa o lote (até RODADAS vezes, enquanto a nota ficar abaixo de NOTA_BOA ou sobrar alerta
    automático) e aplica as correções em `out`. Devolve (out, correções); a nota de cada capítulo
    e os alertas que sobraram ficam em out["_qualidade"][capitulo]."""
    if not disponivel():
        return out, []
    rascunho = {(str(c["capitulo"]), int(i["id"])): i for c in out.get("capitulos") or [] for i in c["itens"]}
    for it in rascunho.values():  # conserto mecânico
        it["texto"] = " ".join(it["texto"].split()).upper()
    glos_lote = {g["en"]: g["pt"] for g in out.get("glossario") or [] if g.get("en") and g.get("pt")}
    glos = dict(glossario or {}, **glos_lote)
    ctx = contexto + (("Glossário novo deste lote: " + "; ".join(f"{a} → {b}" for a, b in glos_lote.items()) + "\n")
                      if glos_lote else "")
    feitas, notas = [], {}
    for rodada in range(1, RODADAS + 1):
        alertas = _alertas(capitulos, rascunho, glos)
        if rodada > 1 and all(notas.get(k, 0) >= NOTA_BOA for k in alertas) and not any(alertas.values()):
            break
        linhas = []
        for c in capitulos:
            linhas.append(f"\n=== CAPÍTULO {c['num']} ===")
            for f in c["falas"]:
                it = rascunho.get((str(c["num"]), int(f["id"])))
                if it is not None:
                    linhas.append(f"#{f['id']} [{it['estilo']}] {f['en']} => {it['texto']}")
        txt_alertas = ""
        if any(alertas.values()):
            txt_alertas = "\nALERTAS DA CHECAGEM AUTOMÁTICA (confira cada um e corrija se for erro mesmo):\n" + "\n".join(
                f"cap. {k} #{a['id']}: {a['detalhe']}" for k, lst in alertas.items() for a in lst) + "\n"
        prompt = PROMPT_REVISAO.format(titulo=titulo, contexto=ctx, exemplos=exemplos, folhas=folhas_txt,
                                       falas="\n".join(linhas), alertas=txt_alertas)
        try:
            r = ia._gerar_json(prompt, imagens, _validar_revisao)
        except Exception as exc:
            print(f"⚠️ revisão da tradução (rodada {rodada}) falhou ({str(exc)[:120]}); fica o que já tem.")
            break
        notas.update(r["notas"])
        mudou = 0
        for c in r["correcoes"]:
            it = rascunho.get((c["capitulo"].strip(), c["id"]))
            if it is None or not c["texto"].strip():
                continue
            novo_texto = " ".join(c["texto"].split()).upper()
            novo_estilo = c["estilo"] or it["estilo"]
            if novo_texto == it["texto"] and novo_estilo == it["estilo"]:
                continue
            feitas.append({"capitulo": c["capitulo"], "id": c["id"], "antes": it["texto"], "depois": novo_texto,
                           "motivo": c["motivo"], "rodada": rodada})
            it["texto"], it["estilo"] = novo_texto, novo_estilo
            mudou += 1
        print(f"🔎 revisão rodada {rodada}: {mudou} correção(ões), notas {r['notas']}")
        if mudou == 0:
            break
    sobrou = _alertas(capitulos, rascunho, glos)
    out["_qualidade"] = {}
    for c in capitulos:
        k = str(c["num"])
        nota = notas.get(k)
        if nota is not None:  # alerta automático que sobrou também tira ponto
            nota = max(0, nota - 3 * len(sobrou.get(k, [])))
        out["_qualidade"][k] = {"nota": nota, "corrigidas": sum(1 for f in feitas if f["capitulo"].strip() == k),
                                "alertas": sobrou.get(k, [])[:20]}
    return out, feitas
