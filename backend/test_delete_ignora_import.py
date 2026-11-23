# -*- coding: utf-8 -*-
"""Apagar um manhwa vindo do Telegram põe o post dele no "ignore" do import.

Roda sem pytest: `python test_delete_ignora_import.py`. Usa SQLite e um
telegram_overrides.json temporários — nunca o banco real nem o arquivo do repo.

Antes, apagar um manhwa (no site, no app ou no painel) não deixava rastro: o
próximo POST /api/telegram/import achava o post no índice e importava de novo.
"""
import asyncio
import json
import os
import shutil
import sys
import tempfile

TMP = tempfile.mkdtemp(prefix="manhwa_delete_")
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{os.path.join(TMP, 'db.sqlite').replace(os.sep, '/')}"
os.environ["DOWNLOAD_DIR"] = os.path.join(TMP, "Manhwas")
os.environ["ERROR_LOGGING_ENABLED"] = "0"

from fastapi import HTTPException  # noqa: E402

import database  # noqa: E402
import main  # noqa: E402
import title_utils  # noqa: E402
from models import Manhwa as ManhwaModel  # noqa: E402

OVR = os.path.join(TMP, "overrides.json")
title_utils.OVERRIDES_PATH = OVR
with open(OVR, "w", encoding="utf-8") as f:
    json.dump({"_leia": "x", "titles": {"10": "Nome Certo"}, "ignore": {"20": "repostagem"}}, f)

falhas = []


def check(cond, desc):
    print(f"   {'✅' if cond else '❌'} {desc}")
    if not cond:
        falhas.append(desc)


def ler():
    with open(OVR, encoding="utf-8") as f:
        return json.load(f)


async def novo(title, cover):
    async with database.async_session_maker() as s:
        m = ManhwaModel(title=title, status="plan_to_read", andamento="andamento",
                        cover_url=cover, notes="https://t.me/c/1/2")
        s.add(m)
        await s.commit()
        return m.id


async def apagar(mid, **kw):
    async with database.async_session_maker() as s:
        await main.delete_manhwa(mid, db=s, **kw)


async def existe(mid):
    async with database.async_session_maker() as s:
        return await s.get(ManhwaModel, mid) is not None


async def rodar():
    await database.create_tables()

    print("\n1. Manhwa do Telegram apagado → post entra no ignore")
    mid = await novo("Do Telegram", "/covers/cover_Do_Telegram_555.jpg")
    await apagar(mid)
    dados = ler()
    check(not await existe(mid), "manhwa saiu do banco")
    check("555" in dados["ignore"], "post 555 está no ignore")
    check("Do Telegram" in dados["ignore"].get("555", ""), "motivo cita o título")
    check(dados["ignore"].get("20") == "repostagem", "ignore antigo preservado")
    check(dados["titles"] == {"10": "Nome Certo"} and dados["_leia"] == "x", "titles e _leia intactos")
    check(555 in title_utils.load_overrides()["ignore"], "load_overrides enxerga o post (import pula)")

    print("\n2. ignorar_no_import=false → apaga sem ignorar")
    mid = await novo("Reimportável", "/covers/cover_Reimportavel_777.jpg")
    await apagar(mid, ignorar_no_import=False)
    check(not await existe(mid), "manhwa saiu do banco")
    check("777" not in ler()["ignore"], "post 777 não foi ignorado")

    print("\n3. Manhwa sem post na capa (adicionado à mão) → nada muda no arquivo")
    antes = ler()
    mid = await novo("Manual", "https://exemplo.com/capa.png")
    await apagar(mid)
    check(not await existe(mid), "manhwa saiu do banco")
    check(ler() == antes, "arquivo igual")

    print("\n4. Post já ignorado → motivo antigo mantido")
    mid = await novo("Repost", "/covers/cover_Repost_20.jpg")
    await apagar(mid)
    check(ler()["ignore"]["20"] == "repostagem", "motivo original mantido")

    print("\n5. Rotas de ignorados (listar / restaurar)")
    lista = main.listar_ignorados()
    check([i["post_id"] for i in lista] == [555, 20], "lista em ordem decrescente de post")
    r = await main.restaurar_ignorado(555)
    check(r["success"] and "555" not in ler()["ignore"], "restaurar tira o post do ignore")
    try:
        await main.restaurar_ignorado(555)
        check(False, "restaurar de novo deveria dar 404")
    except HTTPException as e:
        check(e.status_code == 404, "restaurar post que não está lá → 404")

    print("\n6. Manhwa inexistente → 404 e arquivo intacto")
    antes = ler()
    try:
        await apagar(999999)
        check(False, "deveria dar 404")
    except HTTPException as e:
        check(e.status_code == 404, "404")
    check(ler() == antes, "arquivo igual")

    await database.engine.dispose()


if __name__ == "__main__":
    try:
        asyncio.run(rodar())
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n{'❌ ' + str(len(falhas)) + ' falha(s)' if falhas else '✅ tudo certo'}")
    sys.exit(1 if falhas else 0)
