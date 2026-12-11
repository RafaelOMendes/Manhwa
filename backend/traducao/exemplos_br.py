# -*- coding: utf-8 -*-
"""Exemplos sob medida pra cada lote: em vez de mandar sempre os mesmos pares do guia de
estilo, busca nas traduções de scans BR as frases em inglês mais PARECIDAS com as falas do
lote (e as que têm os mesmos termos raros — nomes, técnicas, tratamentos) e mostra como a scan
traduziu. Mais relevância = a IA copia melhor o jeito da scan (o guia fixo com 80 pares não
rendeu mais que com 25; o que conta é o exemplo certo pra fala certa).

Corpus: `traducao/corpus_br.json` (pares EN → scan BR de Nano Machine, Myst Might Mayhem e
Infinite Mage) + os exemplos da scan BR da própria obra (prioridade). Busca por similaridade de
trigramas de letras (TF-IDF, cosseno) — não precisa de biblioteca nem de IA."""
import json
import math
import os
import re
from collections import Counter, defaultdict
from typing import Dict, List, Optional

ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "corpus_br.json")
POR_FALA = int(os.environ.get("TRADUCAO_EXEMPLOS_POR_FALA", "2"))
MAXIMO = int(os.environ.get("TRADUCAO_EXEMPLOS_MAX", "90"))
SIM_MIN = 0.32
_PALAVRA = re.compile(r"[A-Z][A-Z'\-]{3,}")
_COMUNS = set("""THAT THIS WITH WHAT HAVE YOUR WILL FROM THEY THEM THERE THEIR WERE BEEN JUST DON'T
CAN'T IT'S I'M YOU'RE THAT'S WHAT'S HERE KNOW LIKE THINK WOULD COULD SHOULD ABOUT WHEN WHERE WHY
REALLY RIGHT ONLY EVEN STILL THEN THAN SOME MORE VERY MUCH MAKE TAKE COME GOING WANT TIME SAID
DOES DIDN'T WON'T ISN'T AREN'T WASN'T OVER INTO BACK AGAIN WELL LET'S NEED GOOD SEEMS ANYTHING
SOMETHING NOTHING EVERYTHING BECAUSE BEFORE AFTER OTHER ANOTHER THOSE THESE MYSELF YOURSELF""".split())

_corpus: Optional[List[dict]] = None


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9' ]", " ", s.upper())).strip()


def _tri(s: str) -> Counter:
    s = f" {_norm(s)} "
    return Counter(s[i:i + 3] for i in range(len(s) - 2))


def corpus() -> List[dict]:
    global _corpus
    if _corpus is None:
        try:
            with open(ARQ, encoding="utf-8") as f:
                _corpus = json.load(f).get("pares", [])
        except (OSError, ValueError):
            _corpus = []
    return _corpus


class Indice:
    """Índice invertido de trigramas (TF-IDF) + palavras raras."""

    def __init__(self, pares: List[dict]):
        self.pares = [p for p in pares if p.get("en") and p.get("pt")]
        self.vet, self.por_tri, self.por_pal = [], defaultdict(list), defaultdict(list)
        df = Counter()
        tris = [_tri(p["en"]) for p in self.pares]
        for t in tris:
            df.update(t.keys())
        n = max(1, len(self.pares))
        self.idf = {k: math.log(n / v) + 1 for k, v in df.items()}
        for i, t in enumerate(tris):
            v = {k: c * self.idf[k] for k, c in t.items()}
            nrm = math.sqrt(sum(x * x for x in v.values())) or 1
            self.vet.append({k: x / nrm for k, x in v.items()})
            for k in v:
                self.por_tri[k].append(i)
            for w in set(_PALAVRA.findall(self.pares[i]["en"].upper())):
                self.por_pal[w].append(i)

    def parecidos(self, en: str, k: int) -> List[tuple]:
        t = _tri(en)
        v = {g: c * self.idf.get(g, 0) for g, c in t.items() if g in self.idf}
        nrm = math.sqrt(sum(x * x for x in v.values())) or 1
        pont = defaultdict(float)
        for g, x in v.items():
            if len(self.por_tri[g]) > len(self.pares) * 0.3:  # trigrama comum demais: não discrimina
                continue
            for i in self.por_tri[g]:
                pont[i] += x / nrm * self.vet[i][g]
        return sorted(((s, i) for i, s in pont.items() if s >= SIM_MIN), reverse=True)[:k]

    def com_termo(self, en: str, max_df: int = 6) -> List[int]:
        """Pares com as mesmas palavras raras (nomes, técnicas, títulos): mostra o termo da scan."""
        achados = []
        for w in set(_PALAVRA.findall(en.upper())) - _COMUNS:
            ids = self.por_pal.get(w, [])
            if 0 < len(ids) <= max_df:
                achados += ids[:2]
        return achados


def buscar(falas_en: List[str], proprios: Optional[List[dict]] = None, obra: str = "",
           maximo: int = MAXIMO, por_fala: int = POR_FALA, base: Optional[List[dict]] = None) -> List[dict]:
    """Pares (en, pt, obra) mais úteis pras falas do lote. `proprios` = exemplos da scan BR desta
    obra (ganham prioridade); `base` substitui o corpus (testes/avaliação)."""
    pares = [dict(p, obra=obra or "esta obra", _proprio=True) for p in (proprios or [])] + \
        [dict(p, _proprio=False) for p in (corpus() if base is None else base)]
    if not pares or not falas_en:
        return []
    ind = Indice(pares)
    pont: Dict[int, float] = {}
    for en in falas_en:
        if len(_norm(en)) < 4:
            continue
        for s, i in ind.parecidos(en, por_fala):
            s *= 1.15 if ind.pares[i]["_proprio"] else 1.0
            pont[i] = max(pont.get(i, 0), s)
        for i in ind.com_termo(en):
            pont[i] = max(pont.get(i, 0), 0.5 if ind.pares[i]["_proprio"] else 0.4)
    escolhidos, vistos = [], set()
    for i, _ in sorted(pont.items(), key=lambda x: -x[1]):
        p = ind.pares[i]
        chave = _norm(p["en"])
        if chave in vistos:
            continue
        vistos.add(chave)
        escolhidos.append({"en": p["en"], "pt": p["pt"], "obra": p.get("obra", "")})
        if len(escolhidos) >= maximo:
            break
    return escolhidos
