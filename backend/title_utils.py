# -*- coding: utf-8 -*-
"""Normalização dos títulos de manhwa vindos das legendas do Telegram.

As legendas do canal trazem lixo junto do nome: hashtags de gênero na primeira
linha (`#Comic`, `#Shoujo`), número de indexação (`Nº 20`, `N°580`), marcador de
tradução por IA (`IA - ...`), status (`(em andamento)`, `(Finalizado) 🔞`,
`(finalizado/cancelado)`), links e espaços estranhos. Este módulo é a ÚNICA fonte
dessa limpeza — scraper, import e o script de migração do banco usam ele.
"""
import re

# Posts do índice com id <= este ficam de fora do import por padrão (as mensagens
# mais antigas do tópico nunca tinham sido importadas). `0` = o tópico inteiro.
DEFAULT_MIN_MESSAGE_ID = 1741

# Palavras de status que aparecem coladas no título.
_STATUS = (
    r"(?:em\s*[.,]?\s*andamento|andamento|finalizad[oa]|complet[oa]|conclu[ií]d[oa]|"
    r"em\s+hiato|hiato|haito|pausad[oa]|cancelad[oa]|dropped|incomplet[oa])"
)
# Grupo de status entre parênteses/colchetes, com combinações ("finalizado/cancelado")
# e sujeira ("( em andamento)", "(,em andamento)", "(em.andamento)"). Pode estar sem
# o fechamento (legenda cortada: "(em andamento", "(em"). Tudo que vem DEPOIS do
# status (🔞, "+18", "Preto e Branco", "GL"...) é anotação e cai junto.
_STATUS_GROUP = re.compile(
    rf"\s*[\(\[]\s*[,.]?\s*{_STATUS}(?:\s*[/,&e]+\s*{_STATUS})*\s*(?:[\)\]].*)?$",
    re.IGNORECASE,
)
_STATUS_CUT = re.compile(r"\s*[\(\[]\s*em\s*$", re.IGNORECASE)  # "(em" no fim
# Sem parênteses o risco de comer parte do nome é maior ("Amor Incompleto"), então
# aqui só entram as palavras que o canal realmente usa como status solto.
_STATUS_LOOSE = r"(?:em\s+andamento|finalizad[oa]|complet[oa]|hiato|dropped|cancelad[oa])"
_STATUS_DASH = re.compile(rf"\s*[-–—|/]\s*{_STATUS_LOOSE}\s*$", re.IGNORECASE)
_STATUS_BARE = re.compile(rf"\s+{_STATUS_LOOSE}\s*$", re.IGNORECASE)

_HASHTAG_LINE = re.compile(r"^(?:#\w+[\s,]*)+$", re.UNICODE)
_INDEX_LINE = re.compile(r"^(?:n[oº°]?\.?\s*[\d.]+|#\s*\d+|\d+)$", re.IGNORECASE)
_CREDIT_LINE = re.compile(r"^(?:cr[ée]dito|cr[ée]ditos|tradu[çc][ãa]o|scan)\b.*@", re.IGNORECASE)

_INDEX_PREFIX = re.compile(r"^n[oº°]\.?\s*[\d.]+\s*[-–—:]?\s*", re.IGNORECASE)
_IA_PREFIX = re.compile(r"^[\(\[]?\s*IA\s*[\)\]]?\s*[-–—:|]\s*")
_URL = re.compile(r"https?://\S+")
_TRAILING_NOISE = re.compile(r"[\s\-–—_~|/,;:+]+$")
_TRAILING_EMOJI_TAGS = re.compile(r"(?:\s*(?:🔞|\+18|18\+))+\s*$")

_CHAR_FIX = {
    " ": " ", " ": " ", " ": " ", "​": "", "﻿": "",
    "꞉": ":",  # "꞉" (modifier colon) → ":"
    "‐": "-", "‑": "-",  # hífens Unicode → "-"
    "•": " ",  # "•" de lista copiado junto ("- • Mr. Kim ...")
}


def _fix_chars(s: str) -> str:
    for a, b in _CHAR_FIX.items():
        s = s.replace(a, b)
    return s


def is_noise_line(line: str) -> bool:
    """Linha da legenda que NÃO é o nome: só hashtags, só índice, ou crédito."""
    s = _fix_chars(line).strip()
    return bool(_HASHTAG_LINE.match(s) or _INDEX_LINE.match(s) or _CREDIT_LINE.match(s))


def pick_title_line(text: str) -> str | None:
    """Primeira linha da legenda que é de fato um nome (pula hashtags/índice/crédito)."""
    linhas = [l.strip() for l in (text or "").split("\n") if l.strip()]
    for linha in linhas:
        if not is_noise_line(linha):
            return linha
    return None


def derive_andamento(raw_title: str) -> str:
    """`finalizado` se a legenda diz que terminou; senão `andamento`."""
    if re.search(r"finalizad[oa]|complet[oa]|conclu[ií]d[oa]", raw_title or "", re.IGNORECASE):
        return "finalizado"
    return "andamento"


def normalize_title(raw: str) -> str:
    """Nome limpo do manhwa (sem status, tags, índice, link nem espaço sobrando)."""
    s = _fix_chars(raw or "")
    s = _URL.sub(" ", s)
    # Formatação do Telegram copiada junto: **negrito**, __itálico__, `código`.
    s = re.sub(r"\*\*|__|`", "", s)
    s = re.sub(r"\s+", " ", s).strip()

    # Prefixos: "# Nome", "IA - Nome", "N°580 Nome"
    s = re.sub(r"^#\s+", "", s)
    s = _IA_PREFIX.sub("", s)
    s = _INDEX_PREFIX.sub("", s)

    # Sufixos de status/tags — repete porque podem vir empilhados
    for _ in range(4):
        before = s
        s = _TRAILING_EMOJI_TAGS.sub("", s)
        s = _STATUS_GROUP.sub("", s)
        s = _STATUS_CUT.sub("", s)
        s = _STATUS_DASH.sub("", s)
        s = _STATUS_BARE.sub("", s)
        s = _TRAILING_NOISE.sub("", s).strip()
        if s == before:
            break

    # Separador PT/EN: " -The" → " - The"; espaços duplos já colapsados acima
    s = re.sub(r"\s-(?=[^\s\d-])", " - ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s or (raw or "").strip()


def post_id_from_cover(cover_url: str):
    """Id do post do Telegram de onde o manhwa veio, gravado no nome da capa
    (`/covers/cover_<nome>_<id>.jpg`, ver scraper). None se não der pra saber.

    É a identidade mais estável do manhwa: não muda quando o canal edita a
    legenda nem quando o nome é corrigido no banco."""
    m = re.search(r"_(\d+)\.jpg$", cover_url or "")
    return int(m.group(1)) if m else None


def link_key(link: str) -> str:
    """Chave de comparação do link do tópico (`notes`): ignora http/https, www,
    barra/pontuação no fim e caixa. "" se não há link."""
    s = (link or "").strip().lower()
    s = re.sub(r"^https?://(www\.)?", "", s)
    return s.rstrip("/.,;:)>]\"'")


def title_key(title: str) -> str:
    """Chave de comparação (dedup): normalizado + minúsculo."""
    return normalize_title(title).casefold()


# ---------------------------------------------------------------------------
# Correções por post (telegram_overrides.json)
#
# O que está errado NA LEGENDA do canal (erro de digitação, nome trocado,
# repostagem do mesmo manhwa) voltaria a cada sincronização. O arquivo guarda,
# por id do post do índice:
#   "titles": {"<post_id>": "Nome certo"}   → usado no lugar do nome da legenda
#   "ignore": {"<post_id>": "motivo"}       → o post nunca é importado
# ---------------------------------------------------------------------------
import json as _json
import os as _os

OVERRIDES_PATH = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "telegram_overrides.json")


def load_overrides(path: str = None) -> dict:
    """`{"titles": {int: str}, "ignore": {int: str}}` — vazio se o arquivo não existe."""
    try:
        with open(path or OVERRIDES_PATH, encoding="utf-8") as f:
            data = _json.load(f)
    except FileNotFoundError:
        data = {}
    return {
        "titles": {int(k): v for k, v in (data.get("titles") or {}).items()},
        "ignore": {int(k): v for k, v in (data.get("ignore") or {}).items()},
    }


import threading as _threading

_overrides_lock = _threading.Lock()


def _alterar_ignore(mudar, path: str = None):
    """Lê o arquivo cru, aplica `mudar(ignore_dict)` e grava de volta (atômico:
    arquivo temporário + `os.replace`). Preserva `_leia`, `titles` e a ordem das
    chaves. Retorna o que `mudar` retornar."""
    path = path or OVERRIDES_PATH
    with _overrides_lock:
        try:
            with open(path, encoding="utf-8") as f:
                data = _json.load(f)
        except FileNotFoundError:
            data = {}
        ignore = data.setdefault("ignore", {})
        resultado = mudar(ignore)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            _json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        _os.replace(tmp, path)
        return resultado


def add_ignore(post_id: int, motivo: str, path: str = None) -> bool:
    """Põe o post em "ignore" (o import nunca mais traz ele). True se entrou
    agora, False se já estava lá (o motivo antigo é mantido)."""
    chave = str(int(post_id))

    def mudar(ignore):
        if chave in ignore:
            return False
        ignore[chave] = motivo
        return True

    return _alterar_ignore(mudar, path)


def remove_ignore(post_id: int, path: str = None) -> bool:
    """Tira o post de "ignore" (volta a ser importado). True se estava lá."""
    chave = str(int(post_id))
    return _alterar_ignore(lambda ignore: ignore.pop(chave, None) is not None, path)


def title_parts_keys(title: str) -> set:
    """Chaves de cada parte do nome ("PT - EN" → {pt, en}), pra achar repostagem
    com o nome escrito de outro jeito. Partes curtas demais não contam."""
    import re as _re
    keys = set()
    for parte in _re.split(r"\s+-\s+", normalize_title(title)):
        k = _re.sub(r"[^\w]", "", parte.casefold())
        if len(k) >= 8:
            keys.add(k)
    return keys
