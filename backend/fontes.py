# -*- coding: utf-8 -*-
"""Tipos de fonte de capítulos de um manhwa (o link guardado em `Manhwa.notes`).

Hoje só existe o Telegram. Para ligar uma fonte nova (um site, outro canal...):
1. Crie uma classe com `tipo`, `nome`, `aceita(link)` e `async checar(link)`.
   `checar` devolve o mesmo dict de `TelegramFonte.checar`: `status`
   (`ok`/`vazio`/`morto`/`erro`), `ultimo_post_at` (datetime com fuso ou None),
   `total`, `error_type`, `error_message`.
2. Registre em `FONTES` abaixo.

A verificação de fontes (`saude.py`) e o painel usam só esta interface: um
manhwa cuja fonte não é reconhecida fica como `nao_suportada` no painel, sem
cair em erro. Baixar capítulos (`download-all`) continua sendo só do Telegram.
"""
from typing import Awaitable, Callable, Optional


class TelegramFonte:
    tipo = "telegram"
    nome = "Telegram"

    def __init__(self, get_scraper: Callable[[], Awaitable]):
        self._get_scraper = get_scraper

    @staticmethod
    def aceita(link: str) -> bool:
        return "t.me/" in (link or "")

    async def checar(self, link: str) -> dict:
        scraper = await self._get_scraper()
        resultado = await scraper.topic_health(link)
        if resultado["status"] == "erro":  # temporário: vale uma segunda tentativa
            resultado = await scraper.topic_health(link)
        return resultado


def detectar_tipo(link: Optional[str]) -> Optional[str]:
    """Tipo de fonte do link, sem precisar de instância (usado na listagem)."""
    link = (link or "").strip()
    if not link:
        return None
    if TelegramFonte.aceita(link):
        return TelegramFonte.tipo
    return None


def criar_fontes(get_scraper) -> list:
    """Instâncias das fontes suportadas, na ordem em que são testadas."""
    return [TelegramFonte(get_scraper)]


def escolher_fonte(fontes: list, link: Optional[str]):
    for f in fontes:
        if f.aceita(link or ""):
            return f
    return None
