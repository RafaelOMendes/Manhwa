# -*- coding: utf-8 -*-
"""Testes do /api/telegram/import.

Roda sem pytest e sem Telegram: `python test_telegram_import.py`.

Usa um SQLite temporário (NUNCA o banco real — a `DATABASE_URL` é sobrescrita antes
de importar `database`) e um scraper falso.

Cobre:
  1. Import normal: novos entram, existentes/duplicados no tópico são pulados,
     título limpo e andamento derivado do título original. Manhwa já cadastrado
     cuja legenda foi editada (status novo, prefixo "IA -") é reconhecido pelo
     link do tópico e NÃO vira cópia.
  2. Conexão morta depois do scraping longo (o bug do Neon): a gravação repete
     numa conexão nova e os manhwas entram mesmo assim.
  3. Erro de verdade na gravação: vira HTTP 500 e nada é salvo.
"""
import asyncio
import os
import sys

TEST_DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_test_telegram_import.db")
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{TEST_DB_FILE.replace(os.sep, '/')}"
os.environ["ERROR_LOGGING_ENABLED"] = "0"

from fastapi import HTTPException  # noqa: E402
from sqlalchemy import select  # noqa: E402

import database  # noqa: E402
import main  # noqa: E402
from models import Manhwa as ManhwaModel  # noqa: E402

falhas = []


def check(condicao, descricao):
    if condicao:
        print(f"   ✅ {descricao}")
    else:
        print(f"   ❌ {descricao}")
        falhas.append(descricao)


SCRAPED = [
    {"title": "Ja Existe", "skipped_because_exists": True},
    {"title": "Novo Um", "raw_title": "Novo Um - Finalizado", "notes": "https://t.me/c/1/2",
     "cover_url": "/covers/a.jpg", "total_chapters": 40, "medium_reaction": 12},
    {"title": "Novo Dois", "raw_title": "Novo Dois", "notes": "https://t.me/c/1/3",
     "cover_url": "/covers/b.jpg", "total_chapters": 0, "medium_reaction": 0},
    # Mesmo manhwa postado duas vezes no tópico: só pode entrar uma vez.
    {"title": "Novo Dois", "raw_title": "Novo Dois", "notes": "https://t.me/c/1/4"},
    # Existe no banco com outra capitalização (o scraper não pegou).
    {"title": "outro existente", "raw_title": "outro existente", "notes": "https://t.me/c/1/5"},
    # Legenda de um já cadastrado foi editada (o caso do "#Comic"/"(Cancelado)"):
    # título diferente, mesmo link do tópico → pula.
    {"title": "Nome Editado", "raw_title": "Nome Editado (Cancelado)", "notes": "https://t.me/c/1/9"},
    # Lixo na legenda sai do título.
    {"title": "Novo Tres", "raw_title": "IA - Novo Tres (em andamento)🔞", "notes": "https://t.me/c/1/6"},
]


class FakeScraper:
    def __init__(self):
        self.recebeu_existentes = None
        self.recebeu_links = None

    async def scrape_manhwa_topic(self, link, existing_titles=None, existing_links=None):
        self.recebeu_existentes = set(existing_titles or ())
        self.recebeu_links = set(existing_links or ())
        await asyncio.sleep(0)  # o scraping real leva minutos
        return [dict(m) for m in SCRAPED]


def instalar_scraper_falso():
    fake = FakeScraper()

    async def _get_fake_scraper():
        return fake

    main.get_telegram_scraper = _get_fake_scraper
    return fake


async def preparar_banco():
    async with database.engine.begin() as conn:
        await conn.run_sync(database.Base.metadata.drop_all)
        await conn.run_sync(database.Base.metadata.create_all)
    async with database.async_session_maker() as session:
        for titulo, link in (("Ja Existe", "https://t.me/c/1/9"), ("Outro Existente", None)):
            session.add(ManhwaModel(title=titulo, status="reading", andamento="andamento",
                                    current_chapter=0, download=False, notes=link))
        await session.commit()


async def ler_banco():
    async with database.async_session_maker() as session:
        result = await session.execute(select(ManhwaModel).order_by(ManhwaModel.id))
        return {m.title: m for m in result.scalars().all()}


def request():
    return main.TelegramImportRequest(channel_link="https://t.me/c/1/1", auto_status="plan_to_read")


class SessaoComConexaoMorta:
    """Envolve uma sessão real; o primeiro `execute` falha como conexão fechada pelo Neon."""

    def __init__(self, real, erro):
        self._real = real
        self._erro = erro

    async def __aenter__(self):
        self._sessao = await self._real.__aenter__()
        return self

    async def __aexit__(self, *exc):
        return await self._real.__aexit__(*exc)

    async def execute(self, *a, **kw):
        if self._erro is not None:
            erro, self._erro = self._erro, None
            raise erro
        return await self._sessao.execute(*a, **kw)

    def __getattr__(self, nome):
        return getattr(self._sessao, nome)


def instalar_session_maker(falhar_na_chamada: int, erro: Exception):
    """Faz a N-ésima sessão aberta por main.async_session_maker falhar no 1º execute."""
    original = database.async_session_maker
    contador = {"n": 0}

    def _maker():
        contador["n"] += 1
        real = original()
        if contador["n"] == falhar_na_chamada:
            return SessaoComConexaoMorta(real, erro)
        return real

    main.async_session_maker = _maker
    return contador


async def testar_import_normal():
    print("\n" + "=" * 60)
    print("PARTE 1 — import normal")
    await preparar_banco()
    fake = instalar_scraper_falso()
    main.async_session_maker = database.async_session_maker

    resp = await main.import_from_telegram(request())
    banco = await ler_banco()

    check(fake.recebeu_existentes == {"ja existe", "outro existente"}, "scraper recebeu os títulos existentes")
    check(fake.recebeu_links == {"https://t.me/c/1/9"}, "scraper recebeu os links existentes")
    check(resp["success"] is True, "resposta de sucesso")
    check(resp["imported"] == 3, f"3 importados (veio {resp['imported']})")
    check(resp["skipped"] == 4, f"4 ignorados (veio {resp['skipped']})")
    check(set(banco) == {"Ja Existe", "Outro Existente", "Novo Um", "Novo Dois", "Novo Tres"},
          "banco tem só os 3 novos a mais (legenda editada não duplicou)")
    if "Novo Um" in banco:
        novo = banco["Novo Um"]
        check(novo.andamento == "finalizado", "andamento derivado do título original")
        check(novo.status == "plan_to_read", "status padrão aplicado")
        check(novo.total_chapters == 40 and novo.medium_reaction == 12, "capítulos e reações gravados")
    if "Novo Dois" in banco:
        check(banco["Novo Dois"].total_chapters is None, "0 capítulos vira NULL")


async def testar_conexao_morta():
    print("\n" + "=" * 60)
    print("PARTE 2 — conexão morre durante o scraping (Neon)")
    await preparar_banco()
    instalar_scraper_falso()
    # Sessão 1 = leitura dos títulos; sessão 2 = gravação (conexão já morta).
    contador = instalar_session_maker(2, Exception("connection is closed"))

    resp = await main.import_from_telegram(request())
    banco = await ler_banco()

    check(contador["n"] == 3, f"gravação repetida numa conexão nova ({contador['n']} sessões abertas)")
    check(resp["imported"] == 3, f"3 importados mesmo assim (veio {resp['imported']})")
    check({"Novo Um", "Novo Dois"} <= set(banco), "novos estão no banco")


async def testar_erro_de_gravacao():
    print("\n" + "=" * 60)
    print("PARTE 3 — erro de verdade na gravação")
    await preparar_banco()
    instalar_scraper_falso()
    instalar_session_maker(2, RuntimeError("disco cheio"))

    antes = set(await ler_banco())
    status = None
    try:
        await main.import_from_telegram(request())
    except HTTPException as exc:
        status = exc.status_code
    depois = set(await ler_banco())

    check(status == 500, f"vira HTTP 500 (veio {status})")
    check(antes == depois, "nada foi salvo")


async def main_async():
    try:
        await testar_import_normal()
        await testar_conexao_morta()
        await testar_erro_de_gravacao()
    finally:
        main.async_session_maker = database.async_session_maker
        await database.engine.dispose()

    print("\n" + "=" * 60)
    if falhas:
        print(f"❌ {len(falhas)} verificação(ões) falharam:")
        for f in falhas:
            print(f"   • {f}")
        return 1
    print("✅ TODAS AS VERIFICAÇÕES PASSARAM")
    return 0


if __name__ == "__main__":
    codigo = asyncio.run(main_async())
    try:
        if os.path.exists(TEST_DB_FILE):
            os.remove(TEST_DB_FILE)
    except OSError:
        pass
    sys.exit(codigo)
