# -*- coding: utf-8 -*-
"""Checagens automáticas da tradução (sem IA): acham erro óbvio antes e depois da revisão.

- inglês que sobrou (palavras que não existem em português);
- fala igual ao inglês, ou vazia, quando o inglês tem texto;
- termo do glossário que aparece no inglês mas não na tradução;
- mesma tradução repetida em falas vizinhas diferentes.
Cada alerta: {"id", "tipo", "detalhe"}. Também conserta sozinho o que é mecânico (maiúsculas)."""
import re
import unicodedata
from typing import Dict, List, Tuple

INGLES = {"THE", "YOU", "YOUR", "YOU'RE", "WHAT", "THIS", "THAT", "WITH", "ARE", "IS", "IT'S", "I'M", "DON'T",
          "CAN'T", "WON'T", "WE", "THEY", "HAVE", "WAS", "WERE", "WHY", "HOW", "WHERE", "WHO", "AND", "OF", "NOT",
          "WILL", "JUST", "BUT", "FOR", "ME", "MY", "HIS", "HER", "SHE", "HE'S", "SHE'S", "THAT'S", "GET", "GOT",
          "KNOW", "THINK", "GOING", "WANT", "BE", "BEEN", "DID", "DOES", "WOULD", "COULD", "SHOULD", "THERE",
          "HERE", "NOW", "OKAY", "YEAH", "RIGHT", "WAIT", "STOP", "COME", "LOOK", "WELL", "OH", "HEY"}
# palavras que existem nas duas línguas ou são interjeição comum na scan BR
AMBIGUAS = {"OH", "HEY", "OKAY", "ME", "DID"}


def _norm(s: str) -> str:
    s = "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9' ]+", " ", s.upper())).strip()


def _tem_letra(s: str) -> bool:
    return bool(re.search(r"[A-Za-z]{2,}", s or ""))


def checar(falas: List[dict], itens: Dict[int, Tuple[str, str]], glossario: Dict[str, str] = None,
           nomes_proprios: set = None) -> List[dict]:
    """falas = [{"id", "en"}]; itens = {id: (texto, estilo)}."""
    alertas = []
    glos = []
    for en, pt in (glossario or {}).items():
        for parte in re.split(r"[/;]", en):
            p = _norm(parte)
            if len(p) >= 4 and _norm(pt):
                glos.append((p, _norm(pt), pt))
    anterior = None
    for f in falas:
        i = int(f["id"])
        en = f.get("en") or ""
        texto, estilo = itens.get(i, ("", "x"))
        if estilo == "x":
            anterior = None
            continue
        if not texto.strip():
            if _tem_letra(en):
                alertas.append({"id": i, "tipo": "vazia", "detalhe": "fala sem tradução"})
            continue
        palavras = _norm(texto).split()
        ing = [w for w in palavras if w in INGLES and w not in AMBIGUAS and w not in (nomes_proprios or set())]
        if len(ing) >= 2 or (len(ing) == 1 and len(palavras) <= 4 and len(ing[0]) > 2):
            alertas.append({"id": i, "tipo": "ingles", "detalhe": "inglês sobrando: " + " ".join(ing[:5])})
        elif _norm(texto) == _norm(en) and len(_norm(en)) > 8 and len(palavras) > 1:
            alertas.append({"id": i, "tipo": "ingles", "detalhe": "igual ao inglês"})
        alvo_en = f" {_norm(en)} "
        alvo_pt = f" {_norm(texto)} "
        for p, ptn, original in glos:
            if f" {p} " in alvo_en and f" {ptn} " not in alvo_pt and ptn.split()[0] not in alvo_pt:
                alertas.append({"id": i, "tipo": "glossario", "detalhe": f"{p.title()} devia ser \"{original}\""})
                break
        if anterior and anterior[1] == _norm(texto) and anterior[2] != _norm(en) and len(palavras) > 2:
            alertas.append({"id": i, "tipo": "repetida", "detalhe": f"mesma tradução da fala #{anterior[0]}"})
        anterior = (i, _norm(texto), _norm(en))
    return alertas


def consertar(itens: Dict[int, Tuple[str, str]]) -> Dict[int, Tuple[str, str]]:
    """Ajustes mecânicos: maiúsculas, espaços."""
    return {i: (re.sub(r"\s+", " ", t).strip().upper(), e) for i, (t, e) in itens.items()}


def resumo(alertas: List[dict]) -> str:
    return "\n".join(f"#{a['id']}: {a['detalhe']}" for a in alertas)
