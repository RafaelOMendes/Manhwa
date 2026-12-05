# -*- coding: utf-8 -*-
"""Acesso ao site da Asura Scans (tradução em inglês): busca de obra, lista de
capítulos e download das páginas. Só leitura, com cabeçalhos de navegador
(sem eles a Cloudflare devolve 403)."""
import re
import urllib.parse
import urllib.request
from typing import List, Optional

BASE = "https://asurascans.com"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")


def _get(url: str, referer: str = BASE + "/", accept: str = "text/html", timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept, "Referer": referer})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def buscar(termo: str) -> List[dict]:
    """[{slug, nome}] dos resultados da busca do site."""
    html = _get(f"{BASE}/browse?search={urllib.parse.quote(termo)}").decode("utf-8", "replace")
    vistos, saida = set(), []
    for slug in re.findall(r'href="/comics/([a-z0-9-]+)"', html):
        if slug in vistos:
            continue
        vistos.add(slug)
        nome = re.sub(r"-[0-9a-f]{8}$", "", slug).replace("-", " ")
        saida.append({"slug": slug, "nome": nome})
    return saida


def capitulos(slug: str) -> List[float]:
    """Números dos capítulos publicados (ordenados)."""
    html = _get(f"{BASE}/comics/{slug}").decode("utf-8", "replace")
    nums = set()
    for n in re.findall(r'/comics/' + re.escape(slug) + r'/chapter/(\d+(?:\.\d+)?)', html):
        nums.add(float(n))
    return sorted(nums)


def paginas(slug: str, cap: float) -> List[str]:
    """URLs das imagens do capítulo, na ordem."""
    num = str(int(cap)) if float(cap).is_integer() else str(cap)
    html = _get(f"{BASE}/comics/{slug}/chapter/{num}", referer=f"{BASE}/comics/{slug}")
    html = html.decode("utf-8", "replace").replace("&quot;", '"')
    pasta = re.escape(f"/asura-images/chapters/")
    urls = []
    for u in re.findall(r'"url":\[0,"(https://cdn\.asurascans\.com' + pasta + r'[^"]+)"\]', html):
        if u not in urls:
            urls.append(u)
    return urls


def baixar_imagem(url: str) -> bytes:
    return _get(url, accept="image/avif,image/webp,*/*", timeout=120)
