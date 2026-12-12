# -*- coding: utf-8 -*-
"""Verificação final: a IA olha as PÁGINAS PRONTAS (já em português, cada balão marcado com o #id)
como um leitor e aponta o que está errado — de tradução e de diagramação (texto cortado ou fora do
balão, inglês aparecendo, letra ilegível, balão que ficou vazio). O que dá pra consertar volta com
a correção (ex.: versão mais curta da fala que não coube) e o capítulo é montado de novo.

Também serve pra AUDITAR capítulos antigos (`transcrever=True`): aí a IA lê o português de cada
balão nas páginas, já que o texto daquela época não ficou salvo."""
import os
from typing import Dict, List, Optional, Tuple

import numpy as np

from . import deteccao, ia

PROMPT = """Você é o CONTROLE DE QUALIDADE de uma scan brasileira de manhwa. As imagens anexadas são as páginas FINAIS de um capítulo já traduzido e diagramado (em ordem de leitura). Cada balão/caixa de texto está marcado com um retângulo vermelho e o seu #id — o retângulo e o número são só marcação, NÃO são problema.

Obra: {titulo} — capítulo {cap}
{contexto}
Texto original em inglês de cada balão{com_pt}:
{falas}

Confira CADA balão nas imagens, como um leitor brasileiro exigente:
DIAGRAMAÇÃO: texto cortado ou saindo do balão; inglês (ou restos de letra em inglês) ainda aparecendo; letra pequena demais/ilegível ou enorme sem motivo; texto em cima da arte fora do balão; balão que devia ter texto e ficou vazio; texto torto ou mal centralizado a ponto de incomodar.
(Gagueira como "C-COMO", "E-ESPERA" é proposital: não é texto cortado.)
TRADUÇÃO: sentido errado ou faltando; nome/termo diferente do glossário; gênero ou tratamento errado pela cena e pelos personagens; "traduzês"; erro de português; inglês sem traduzir.
{instr}
"nota_traducao" e "nota_diagramacao": 0–100 do capítulo como está nas imagens (100 = parece uma boa scan BR).

RESPONDA SÓ COM UM JSON (sem texto antes ou depois, sem markdown):
{formato}"""

INSTR_PROBLEMAS = """Em "baloes" liste SÓ os balões com problema: "id"; "tipo": "traducao" ou "diagramacao"; "problema" (poucas palavras); "correcao": o texto final que deve ir no balão (tradução corrigida; se o problema é não caber, uma versão MAIS CURTA com o mesmo sentido; se não há o que mudar no texto, repita o texto atual); "estilo": "n" normal, "s" grito, "g" grito enorme, "x" não é texto a traduzir. Se tudo estiver certo, "baloes": []."""

INSTR_TRANSCREVER = """Em "baloes" devolva TODOS os #id: "id"; "lido": o texto em português que aparece no balão, EXATAMENTE como está escrito (MAIÚSCULAS, mesma pontuação; "" se não tem texto em português — ex.: ficou o original ou é efeito sonoro); "estilo": "n" normal, "s" grito, "g" grito enorme, "x" não tem tradução / não é texto; "ok": false se tem problema; "tipo": "traducao", "diagramacao" ou ""; "problema": poucas palavras ou ""; "correcao": se ok=false, o texto final certo para o balão (mais curto se não coube); senão "".
Cuidado pra transcrever a letra certa: esse texto pode ser usado pra remontar o balão."""

FORMATO_PROBLEMAS = """{"baloes": [{"id": 3, "tipo": "traducao", "problema": "...", "correcao": "...", "estilo": "n"}], "nota_traducao": 90, "nota_diagramacao": 95}"""
FORMATO_TRANSCREVER = """{"baloes": [{"id": 0, "lido": "...", "estilo": "n", "ok": true, "tipo": "", "problema": "", "correcao": ""}], "nota_traducao": 90, "nota_diagramacao": 95}"""


def _validar(out: dict) -> dict:
    bal = []
    for b in (out or {}).get("baloes") or []:
        if not isinstance(b, dict):
            continue
        try:
            bal.append({"id": int(b["id"]), "lido": str(b.get("lido") or ""), "ok": bool(b.get("ok", False)),
                        "tipo": str(b.get("tipo") or ""), "problema": str(b.get("problema") or ""),
                        "correcao": " ".join(str(b.get("correcao") or "").split()).upper(),
                        "estilo": b.get("estilo") if b.get("estilo") in ("n", "s", "g", "x") else None})
        except (KeyError, TypeError, ValueError):
            continue

    def nota(k):
        try:
            return max(0, min(100, int(out.get(k))))
        except (TypeError, ValueError):
            return None
    if not bal and nota("nota_traducao") is None:
        raise ValueError("verificação sem resposta útil")
    return {"baloes": bal, "nota_traducao": nota("nota_traducao"), "nota_diagramacao": nota("nota_diagramacao")}


def verificar(titulo: str, cap: str, Q_final: np.ndarray, blocos: List[list], falas: List[dict], tmp: str,
              itens: Optional[Dict[int, Tuple[str, str]]] = None, contexto: str = "",
              transcrever: bool = False) -> Optional[dict]:
    """Olha as páginas prontas. `itens` = o que foi traduzido (se souber). Devolve
    {"baloes": [...], "nota_traducao", "nota_diagramacao"} ou None se a IA falhar."""
    if not blocos:
        return None
    paginas = deteccao.paginas_contexto(Q_final, blocos, tmp, prefixo=f"verif_{cap}_")
    linhas = []
    for f in falas:
        i = int(f["id"])
        if itens is not None and not transcrever:
            t, e = itens.get(i, ("", "x"))
            linhas.append(f"#{i} [{e}] {f.get('en', '')} => {t if e != 'x' else '(não traduzido: x)'}")
        else:
            linhas.append(f"#{i} {f.get('en', '')}")
    prompt = PROMPT.format(
        titulo=titulo, cap=cap, contexto=contexto,
        com_pt=" (=> o que devia estar escrito em português)" if itens is not None and not transcrever else "",
        falas="\n".join(linhas), instr=INSTR_TRANSCREVER if transcrever else INSTR_PROBLEMAS,
        formato=FORMATO_TRANSCREVER if transcrever else FORMATO_PROBLEMAS)
    try:
        return ia._gerar_json(prompt, [os.path.abspath(p) for p in paginas], _validar)
    except Exception as exc:
        print(f"⚠️ verificação final do cap. {cap} falhou ({str(exc)[:120]})")
        return None
    finally:
        for p in paginas:
            try:
                os.remove(p)
            except OSError:
                pass


def aplicar(itens: Dict[int, Tuple[str, str]], resultado: dict) -> Tuple[Dict[int, Tuple[str, str]], List[dict]]:
    """Aplica as correções da verificação. Devolve (novos itens, correções feitas)."""
    novos, feitas = dict(itens), []
    ids = set(itens)
    for b in (resultado or {}).get("baloes") or []:
        if b["id"] not in ids or not b["correcao"]:
            continue
        if transcrito_ok(b):
            continue
        t, e = novos[b["id"]]
        e2 = b["estilo"] or e
        if b["correcao"] == t and e2 == e:
            continue
        feitas.append({"id": b["id"], "tipo": b["tipo"], "problema": b["problema"], "antes": t, "depois": b["correcao"]})
        novos[b["id"]] = (b["correcao"], e2)
    return novos, feitas


def transcrito_ok(b: dict) -> bool:
    return b.get("ok") is True and not b.get("problema")


PROMPT_CURTO = """Estas falas de um manhwa traduzido NÃO COUBERAM no balão. Reescreva cada uma MAIS CURTA (uns 60% das letras), com o mesmo sentido e o mesmo tom, no estilo das scans brasileiras (MAIÚSCULAS, mantendo "!", "?", reticências e gagueira).
Obra: {titulo}
{falas}

RESPONDA SÓ COM UM JSON (sem texto antes ou depois, sem markdown): {{"falas": [{{"id": 3, "texto": "..."}}]}}"""


def _validar_curto(out: dict) -> dict:
    r = {}
    for f in (out or {}).get("falas") or []:
        try:
            t = " ".join(str(f.get("texto") or "").split()).upper()
            if t:
                r[int(f["id"])] = t
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    if not r:
        raise ValueError("nenhuma fala encurtada")
    return {"falas": r}


def encurtar(titulo: str, falas: List[dict], itens: Dict[int, Tuple[str, str]], ids: List[int]) -> Dict[int, str]:
    """Versões mais curtas das falas `ids` (as que não couberam). {} se a IA falhar."""
    en = {int(f["id"]): f.get("en", "") for f in falas}
    linhas = "\n".join(f"#{i} (inglês: {en.get(i, '')}) => {itens[i][0]}" for i in ids if i in itens)
    if not linhas:
        return {}
    try:
        return ia._gerar_json(PROMPT_CURTO.format(titulo=titulo, falas=linhas), None, _validar_curto)["falas"]
    except Exception as exc:
        print(f"⚠️ não deu pra encurtar as falas ({str(exc)[:120]})")
        return {}
