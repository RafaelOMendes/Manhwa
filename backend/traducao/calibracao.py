# -*- coding: utf-8 -*-
"""Calibração manual (página "Calibrar tradução" do painel).

Uma SESSÃO por capítulo: baixa o inglês da Asura, detecta e lê os textos (OCR), traduz e monta,
guardando cada etapa pra você conferir na página:
  1. OCR — cada texto achado (posição, inglês, tipo): corrige o inglês, apaga o que não é texto,
     marca onde faltou texto (clicando na imagem);
  2. Tradução — inglês → nossa tradução: aprova ou corrige (as aprovadas/corrigidas viram exemplo
     com prioridade máxima nas próximas traduções da obra);
  3. Verificação — cada balão antes/depois da diagramação: marca o problema (fonte pequena,
     descentralizado, inglês sobrando, juntar/separar...) com comentário.
Tudo que você marca vai pra `calibracao/avaliacoes.jsonl` (o histórico do treino) e as traduções
aprovadas pra `calibracao/aprovados.json`. "Aplicar no capítulo" grava o .cbz com o resultado."""
import json
import os
import re
import threading
import unicodedata
from datetime import datetime, timezone
from typing import Dict, List, Optional

import cv2
import numpy as np

from . import ia, memoria, pipeline

RAIZ = os.environ.get("DOWNLOAD_DIR", "D:/Manhwas")
DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "calibracao")
AVALIACOES = os.path.join(DIR, "avaliacoes.jsonl")
APROVADOS = os.path.join(DIR, "aprovados.json")
REGRAS = os.path.join(DIR, "regras.json")
ETAPAS = ("ocr", "traducao", "verificacao", "diagramacao")
FATIA = 1800
_trava = threading.RLock()
_rodando: Dict[str, threading.Thread] = {}


def _agora() -> str:
    return datetime.now(timezone.utc).isoformat()


def chave(obra: str, cap) -> str:
    s = "".join(c for c in unicodedata.normalize("NFD", obra) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:60] + f"_{float(cap):g}"


def _dir(k: str) -> str:
    return os.path.join(DIR, "sessoes", k)


def ler_sessao(k: str) -> Optional[dict]:
    try:
        with open(os.path.join(_dir(k), "sessao.json"), encoding="utf-8") as f:
            s = json.load(f)
        s["rodando"] = k in _rodando and _rodando[k].is_alive()
        return s
    except (OSError, ValueError):
        return None


def _gravar(k: str, s: dict):
    os.makedirs(_dir(k), exist_ok=True)
    s = {kk: v for kk, v in s.items() if kk != "rodando"}
    tmp = os.path.join(_dir(k), "sessao.json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False)
    os.replace(tmp, os.path.join(_dir(k), "sessao.json"))


# ------------------------------------------------------------------ obras e capítulos

def obras() -> List[dict]:
    lista = []
    for nome in sorted(os.listdir(RAIZ)):
        pasta = os.path.join(RAIZ, nome)
        if not os.path.isfile(os.path.join(pasta, pipeline.REGISTRO)):
            continue
        reg = pipeline.ler_registro(pasta)
        caps = []
        for arq, a in reg["arquivos"].items():
            if isinstance(a, dict) and a.get("slug") and os.path.exists(os.path.join(pasta, arq)):
                k = chave(nome, a["cap"])
                s = ler_sessao(k)
                caps.append({"cap": a["cap"], "arquivo": arq, "motor": a.get("motor"), "slug": a["slug"],
                             "nota_diag": (a.get("diagramacao") or {}).get("nota"),
                             "nota_trad": ((a.get("traducao") or {}).get("nota_final")
                                           or (a.get("auditoria") or {}).get("nota_final")),
                             "sessao": bool(s), "aprovado": bool(s and s.get("aprovado"))})
        if caps:
            caps.sort(key=lambda c: float(c["cap"]))
            lista.append({"obra": nome, "caps": caps,
                          "ficha": bool((reg.get("ficha") or {}).get("personagens"))})
    return lista


def _slug(obra: str, cap: float) -> str:
    reg = pipeline.ler_registro(os.path.join(RAIZ, obra))
    melhor = None
    for a in reg["arquivos"].values():
        if isinstance(a, dict) and a.get("slug"):
            if float(a.get("cap") or 0) == float(cap):
                return a["slug"]
            melhor = a["slug"]
    if not melhor:
        raise ValueError("essa obra não tem capítulo traduzido da Asura (não sei o endereço dela)")
    return melhor


# ------------------------------------------------------------------ etapas

def _fatias(Q: np.ndarray, k: str, prefixo: str) -> List[dict]:
    H = Q.shape[0]
    out = []
    for i, y in enumerate(range(0, H, FATIA)):
        b = min(H, y + FATIA)
        cv2.imwrite(os.path.join(_dir(k), f"{prefixo}_{i:03d}.jpg"), Q[y:b], [cv2.IMWRITE_JPEG_QUALITY, 88])
        out.append({"y0": y, "y1": b, "arquivo": f"{prefixo}_{i:03d}.jpg"})
    return out


def _prep(s: dict) -> dict:
    return {"n": float(s["cap"]), "num": s["num"], "tira": os.path.join(_dir(s["chave"]), f"tira_{s['num']}.npy"),
            "limites": s["limites"], "blocos": s["blocos"], "falas": s["falas"], "base": s.get("base"),
            "folhas": [], "paginas": [os.path.join(_dir(s["chave"]), p) for p in s.get("paginas") or []]}


def _traduzir(s: dict):
    pasta = os.path.join(RAIZ, s["obra"])
    reg = pipeline.ler_registro(pasta)
    prep = _prep(s)
    if not prep["paginas"] or not all(os.path.exists(p) for p in prep["paginas"]):
        from . import deteccao
        Q = np.load(prep["tira"])
        prep["paginas"] = deteccao.paginas_contexto(Q, prep["blocos"], _dir(s["chave"]), prefixo=f"c{s['num']}_pag")
        s["paginas"] = [os.path.basename(p) for p in prep["paginas"]]
        del Q
    exemplos = pipeline.exemplos_da_scan(pasta, s["slug"])
    ctx = memoria.contexto(reg, "\n".join(f["en"] for f in s["falas"]), memoria.ultimas_falas(pasta, float(s["cap"])),
                           obra=s["obra"])
    out = ia.traduzir_lote(s["obra"], [prep], reg["glossario"], reg.get("resumo", ""), _dir(s["chave"]), exemplos,
                           contexto_obra=ctx)
    por_cap = {str(c.get("capitulo")).strip(): c.get("itens") for c in out.get("capitulos", [])}
    itens = pipeline._itens(por_cap.get(s["num"]))
    s["itens"] = {str(i): list(v) for i, v in itens.items()}
    s["revisao"] = [c for c in out.get("_revisao") or []]
    s["qualidade"] = (out.get("_qualidade") or {}).get(s["num"])
    s["motor"] = out.get("_ia")


def _montar(s: dict):
    prep = _prep(s)
    itens = {int(i): tuple(v) for i, v in (s.get("itens") or {}).items()}
    Q, log, nota = pipeline._montar(s["obra"], prep, itens)
    s["final"] = _fatias(Q, s["chave"], "final")
    s["nota_diag"] = nota
    s["log"] = log[:400]
    del Q


def _rodar(k: str, etapas: List[str]):
    s = ler_sessao(k)
    try:
        for e in etapas:
            if e == "ocr":
                s["etapa"] = "baixando o inglês da Asura e lendo os textos (OCR + IA)"
                _gravar(k, s)
                prep = pipeline.preparar(s["slug"], float(s["cap"]), _dir(k), s["obra"])
                s.update(num=prep["num"], limites=prep["limites"], blocos=prep["blocos"], falas=prep["falas"],
                         base=prep.get("base"), paginas=[os.path.basename(p) for p in prep.get("paginas") or []])
                Q = np.load(prep["tira"])
                s["original"] = _fatias(Q, k, "orig")
                s["largura"] = int(Q.shape[1])
                del Q
                s.pop("itens", None)
                s.pop("final", None)
            elif e == "traducao":
                s["etapa"] = "traduzindo (com a ficha da obra, exemplos e revisão)"
                _gravar(k, s)
                _traduzir(s)
            elif e == "montar":
                s["etapa"] = "diagramando"
                _gravar(k, s)
                _montar(s)
        s["etapa"] = ""
        s["erro"] = None
    except Exception as exc:
        s["erro"] = f"{type(exc).__name__}: {str(exc)[:300]}"
        s["etapa"] = ""
    finally:
        s["atualizado"] = _agora()
        _gravar(k, s)
        _rodando.pop(k, None)


def iniciar(obra: str, cap: float, etapas: List[str] = None, refazer: bool = False) -> dict:
    k = chave(obra, cap)
    with _trava:
        if k in _rodando and _rodando[k].is_alive():
            raise RuntimeError("essa sessão já está rodando")
        s = ler_sessao(k)
        if s is None or refazer:
            s = {"chave": k, "obra": obra, "cap": float(cap), "slug": _slug(obra, cap), "criado": _agora()}
            etapas = ["ocr", "traducao", "montar"]
        elif etapas is None:
            etapas = ["traducao", "montar"]
        s["etapa"] = "na fila"
        _gravar(k, s)
        t = threading.Thread(target=_rodar, args=(k, etapas), daemon=True, name=f"calibracao-{k}")
        _rodando[k] = t
        t.start()
    return ler_sessao(k)


# ------------------------------------------------------------------ edições

def salvar_ocr(k: str, falas: List[dict]):
    """falas = [{id, en, tipo, apagar?, box?}] — box só nos textos novos (marcados na imagem)."""
    s = ler_sessao(k)
    if not s:
        raise ValueError("sessão não existe")
    velhos = {f["id"]: f for f in s["falas"]}
    blocos, novas = [], []
    for f in falas:
        if f.get("apagar"):
            if f["id"] in velhos:
                _avaliar(s, "ocr", f["id"], "nao_e_texto", en=velhos[f["id"]]["en"])
            continue
        if f.get("box") and f.get("id") in velhos:  # quadro existente que você moveu/redimensionou
            x0, y0, x1, y1 = [int(v) for v in f["box"]]
            antigo = s["blocos"][f["id"]]
            b = [x0, y0, x1, y1, antigo[4] if len(antigo) > 4 else 0]
            _avaliar(s, "ocr", f["id"], "quadro_corrigido", en=f.get("en", ""), antes=antigo[:4], box=b[:4])
            if (f.get("en") or "").strip() != velhos[f["id"]]["en"]:
                _avaliar(s, "ocr", f["id"], "leitura_corrigida", en=velhos[f["id"]]["en"], correcao=f.get("en"))
        elif f.get("box"):
            x0, y0, x1, y1 = [int(v) for v in f["box"]]
            b = [x0, y0, x1, y1, 0]
            _avaliar(s, "ocr", None, "faltou_texto", en=f.get("en", ""), box=b[:4])
        elif f["id"] in velhos:
            b = s["blocos"][f["id"]]
            if (f.get("en") or "").strip() != velhos[f["id"]]["en"]:
                _avaliar(s, "ocr", f["id"], "leitura_corrigida", en=velhos[f["id"]]["en"], correcao=f.get("en"))
        else:
            continue
        blocos.append(b)
        base = velhos.get(f["id"], {})
        novas.append({**base, "en": (f.get("en") or "").strip(), "tipo": f.get("tipo") or base.get("tipo") or "balao",
                      "duvida": False})
    ordem = sorted(range(len(blocos)), key=lambda i: (blocos[i][1], blocos[i][0]))
    s["blocos"] = [blocos[i] for i in ordem]
    s["falas"] = [dict(novas[i], id=n) for n, i in enumerate(ordem)]
    s.pop("itens", None)
    s.pop("final", None)
    s.pop("paginas", None)
    _gravar(k, s)
    return s


def salvar_traducao(k: str, itens: Dict[str, list], aprovadas: List[int] = None):
    """itens = {id: [texto, estilo]} (o que você editou); aprovadas = ids que você aprovou como estão."""
    s = ler_sessao(k)
    if not s:
        raise ValueError("sessão não existe")
    en = {f["id"]: f["en"] for f in s["falas"]}
    atuais = s.get("itens") or {}
    for i, v in itens.items():
        antes = atuais.get(str(i))
        if antes and (antes[0] != v[0] or antes[1] != v[1]):
            _avaliar(s, "traducao", int(i), "corrigida", en=en.get(int(i)), pt=antes[0], correcao=v[0],
                     estilo=v[1])
            _aprovar(s["obra"], en.get(int(i), ""), v[0])
        atuais[str(i)] = list(v)
    for i in aprovadas or []:
        v = atuais.get(str(i))
        if v and v[1] != "x":
            _avaliar(s, "traducao", int(i), "aprovada", en=en.get(int(i)), pt=v[0])
            _aprovar(s["obra"], en.get(int(i), ""), v[0])
    s["itens"] = atuais
    _gravar(k, s)
    return s


def avaliar_balao(k: str, id_: int, categorias: List[str], comentario: str = ""):
    s = ler_sessao(k)
    if not s:
        raise ValueError("sessão não existe")
    v = (s.get("itens") or {}).get(str(id_)) or ["", ""]
    for c in categorias or ["ok"]:
        _avaliar(s, "verificacao", id_, c, pt=v[0], comentario=comentario)
    s.setdefault("avaliados", {})[str(id_)] = {"categorias": categorias, "comentario": comentario}
    _gravar(k, s)
    return s


def nota_geral(k: str, nota: int, comentario: str = "", aprovado: bool = False):
    s = ler_sessao(k)
    if not s:
        raise ValueError("sessão não existe")
    _avaliar(s, "capitulo", None, "nota", nota=nota, comentario=comentario, aprovado=aprovado)
    s["nota_usuario"], s["comentario_usuario"], s["aprovado"] = nota, comentario, aprovado
    _gravar(k, s)
    return s


def aplicar(k: str) -> str:
    """Grava o .cbz do capítulo com o resultado desta sessão (troca o arquivo atual)."""
    s = ler_sessao(k)
    if not s or not s.get("itens"):
        raise ValueError("sessão sem tradução")
    pasta = os.path.join(RAIZ, s["obra"])
    prep = _prep(s)
    itens = {int(i): tuple(v) for i, v in s["itens"].items()}
    Q, log, nota = pipeline._montar(s["obra"], prep, itens)
    info = dict(s.get("motor") or {}, diagramacao=nota)
    info["metodo"] = (info.get("metodo") or "ocr") + "+calibrado"
    if s.get("qualidade"):
        info["traducao"] = s["qualidade"]
    nome = pipeline._gravar_cbz(s["obra"], pasta, s["slug"], float(s["cap"]), Q, s["limites"], len(itens), info)
    memoria.gravar_textos(pasta, s["num"], s["falas"], itens, {"data": _agora(), "calibrado": True})
    s["aplicado"] = _agora()
    _gravar(k, s)
    return nome


# ------------------------------------------------------------------ histórico do treino

def _avaliar(s: dict, etapa: str, id_, categoria: str, **extra):
    os.makedirs(DIR, exist_ok=True)
    linha = {"data": _agora(), "obra": s["obra"], "cap": s["cap"], "etapa": etapa, "id": id_,
             "categoria": categoria, **extra}
    with _trava, open(AVALIACOES, "a", encoding="utf-8") as f:
        f.write(json.dumps(linha, ensure_ascii=False) + "\n")


def _ler_aprovados() -> dict:
    try:
        with open(APROVADOS, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _aprovar(obra: str, en: str, pt: str):
    if not en or not pt:
        return
    with _trava:
        d = _ler_aprovados()
        lst = [e for e in d.get(obra, []) if e["en"] != en]
        lst.append({"en": en, "pt": pt})
        d[obra] = lst[-400:]
        os.makedirs(DIR, exist_ok=True)
        with open(APROVADOS, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)


def aprovados(obra: str) -> List[dict]:
    """Traduções que você aprovou/corrigiu: desta obra primeiro, depois umas das outras."""
    d = _ler_aprovados()
    proprios = d.get(obra, [])
    outros = [e for o, lst in d.items() if o != obra for e in lst[-15:]]
    return proprios[-80:] + outros[-30:]


def resumo_avaliacoes() -> dict:
    cont: Dict[str, Dict[str, int]] = {}
    total = 0
    try:
        with open(AVALIACOES, encoding="utf-8") as f:
            for ln in f:
                try:
                    a = json.loads(ln)
                except ValueError:
                    continue
                total += 1
                cont.setdefault(a["etapa"], {}).setdefault(a["categoria"], 0)
                cont[a["etapa"]][a["categoria"]] += 1
    except OSError:
        pass
    return {"total": total, "por_etapa": cont, "aprovados": sum(len(v) for v in _ler_aprovados().values())}


# ------------------------------------------------------------------ regras do revisor (o que você manda mudar)

def ler_regras() -> dict:
    try:
        with open(REGRAS, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = {}
    d.setdefault("geral", {})
    d.setdefault("obras", {})
    d.setdefault("ajustes", {"geral": {}, "obras": {}})
    return d


def _gravar_regras(d: dict):
    os.makedirs(DIR, exist_ok=True)
    with _trava, open(REGRAS, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def adicionar_regra(etapa: str, texto: str, obra: str = "") -> dict:
    if etapa not in ETAPAS or not texto.strip():
        raise ValueError("etapa inválida ou regra vazia")
    with _trava:
        d = ler_regras()
        alvo = d["obras"].setdefault(obra, {}) if obra else d["geral"]
        alvo.setdefault(etapa, []).append({"texto": texto.strip(), "data": _agora()})
        _gravar_regras(d)
    return d


def remover_regra(etapa: str, indice: int, obra: str = "") -> dict:
    with _trava:
        d = ler_regras()
        alvo = d["obras"].get(obra, {}) if obra else d["geral"]
        lst = alvo.get(etapa, [])
        if 0 <= indice < len(lst):
            lst.pop(indice)
        _gravar_regras(d)
    return d


def ajustar(obra: str = "", **valores) -> dict:
    with _trava:
        d = ler_regras()
        alvo = d["ajustes"]["obras"].setdefault(obra, {}) if obra else d["ajustes"]["geral"]
        for kk, v in valores.items():
            if v is None:
                alvo.pop(kk, None)
            else:
                alvo[kk] = v
        _gravar_regras(d)
    return d


def regras_txt(obra: str, etapa: str) -> str:
    """As regras do revisor pra essa etapa (gerais + desta obra), prontas pro prompt."""
    d = ler_regras()
    lst = [r["texto"] for r in d["geral"].get(etapa, [])] + \
        [r["texto"] for r in d["obras"].get(obra, {}).get(etapa, [])]
    if not lst:
        return ""
    return ("REGRAS DO REVISOR HUMANO (prioridade máxima — valem mais que qualquer outra instrução):\n"
            + "\n".join(f"- {t}" for t in lst) + "\n")


def ajustes(obra: str) -> dict:
    d = ler_regras()["ajustes"]
    return {**d.get("geral", {}), **d.get("obras", {}).get(obra, {})}


# ------------------------------------------------------------------ suas avaliações → regras novas

PROMPT_SUGERIR = """Você ajuda a treinar um sistema que traduz manhwa do inglês pro português (OCR → tradução → diagramação → verificação).
O revisor humano avaliou capítulos e deixou estas marcações e comentários (mais recentes por último):
{avaliacoes}

Regras que já existem (não repita):
{regras}

Transforme o que o revisor quer em REGRAS curtas, claras e gerais (que valham pra outros capítulos), cada uma para a etapa certa:
- "ocr": como achar/ler/juntar/separar os textos em inglês;
- "traducao": como traduzir (tom, termos, nomes, construção, tamanho);
- "verificacao": o que o verificador final deve conferir/consertar;
- "diagramacao": como o texto deve ficar no balão (tamanho, centralização, quebra de linha).
Só proponha regra com base no que o revisor marcou. Em "obra" coloque o nome da obra se a regra só vale pra ela, ou "" se vale pra todas.

RESPONDA SÓ COM UM JSON: {{"regras": [{{"etapa": "traducao", "texto": "...", "obra": ""}}]}}"""


def sugerir_regras(obra: str = "", ultimas: int = 150) -> dict:
    linhas = []
    cont: Dict[str, int] = {}
    try:
        with open(AVALIACOES, encoding="utf-8") as f:
            for ln in f:
                try:
                    a = json.loads(ln)
                except ValueError:
                    continue
                if obra and a.get("obra") != obra:
                    continue
                if a.get("categoria") in ("ok", "aprovada"):
                    continue
                linhas.append(a)
                if a.get("etapa") == "verificacao":
                    cont[a["categoria"]] = cont.get(a["categoria"], 0) + 1
    except OSError:
        pass
    linhas = linhas[-ultimas:]
    ajuste = {}
    peq, gra = cont.get("fonte_pequena", 0), cont.get("fonte_grande", 0)
    atual = float(ajustes(obra).get("escala_fonte") or 1.0)
    if peq >= 3 and peq > 2 * gra:
        ajuste["escala_fonte"] = round(min(1.8, atual + 0.1), 2)
    elif gra >= 3 and gra > 2 * peq:
        ajuste["escala_fonte"] = round(max(0.7, atual - 0.1), 2)
    if not linhas:
        return {"regras": [], "ajustes": ajuste, "contagem": cont}

    def fmt(a):
        partes = [f"[{a['obra']} cap {a['cap']:g}] {a['etapa']}/{a['categoria']}"]
        for k in ("en", "pt", "correcao", "comentario"):
            if a.get(k):
                partes.append(f"{k}: {str(a[k])[:160]}")
        return " | ".join(partes)
    d = ler_regras()
    existentes = [f"{e}: {r['texto']}" for e, lst in d["geral"].items() for r in lst] + \
        [f"{e} ({o}): {r['texto']}" for o, m in d["obras"].items() for e, lst in m.items() for r in lst]

    def validar(out):
        rs = [r for r in (out or {}).get("regras") or [] if r.get("etapa") in ETAPAS and str(r.get("texto") or "").strip()]
        return {"regras": [{"etapa": r["etapa"], "texto": str(r["texto"]).strip(), "obra": str(r.get("obra") or "")}
                           for r in rs]}
    out = ia._gerar_json(PROMPT_SUGERIR.format(avaliacoes="\n".join(fmt(a) for a in linhas),
                                               regras="\n".join(existentes) or "(nenhuma)"), [], validar)
    return {"regras": out["regras"], "ajustes": ajuste, "contagem": cont}


# um pedido de "gerar regras" por vez, em segundo plano (a página consulta o andamento)
SUGESTAO = {"rodando": False, "obra": None, "resultado": None, "erro": None, "inicio": None}
_trava_sugestao = threading.Lock()


def iniciar_sugestao(obra: str = "") -> dict:
    with _trava_sugestao:
        if SUGESTAO["rodando"]:
            return dict(SUGESTAO)
        SUGESTAO.update(rodando=True, obra=obra, resultado=None, erro=None, inicio=_agora())

    def rodar():
        try:
            SUGESTAO["resultado"] = sugerir_regras(obra)
        except Exception as exc:
            SUGESTAO["erro"] = f"{type(exc).__name__}: {str(exc)[:300]}"
        finally:
            SUGESTAO["rodando"] = False
    threading.Thread(target=rodar, daemon=True, name="calibracao-sugestao").start()
    return dict(SUGESTAO)
