# -*- coding: utf-8 -*-
"""Renomear um manhwa (PUT /api/manhwas/{id}) leva a pasta dos .cbz junto.

Roda sem pytest: `python test_rename_manhwa.py`. Usa SQLite e DOWNLOAD_DIR
temporários — nunca o banco real nem D:\\Manhwas.

Antes, renomear um manhwa baixado no app separava ele da pasta: os capítulos
"sumiam" e o download-all baixava tudo de novo numa pasta com o nome novo.
"""
import asyncio
import os
import shutil
import sys
import tempfile
import zipfile

TMP = tempfile.mkdtemp(prefix="manhwa_rename_")
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{os.path.join(TMP, 'db.sqlite').replace(os.sep, '/')}"
os.environ["DOWNLOAD_DIR"] = os.path.join(TMP, "Manhwas")
os.environ["ERROR_LOGGING_ENABLED"] = "0"

from fastapi import HTTPException  # noqa: E402

import database  # noqa: E402
import main  # noqa: E402
from models import Manhwa as ManhwaModel  # noqa: E402

falhas = []


def check(cond, desc):
    print(f"   {'✅' if cond else '❌'} {desc}")
    if not cond:
        falhas.append(desc)


def pasta(nome):
    return os.path.join(os.environ["DOWNLOAD_DIR"], nome)


def criar_pasta(nome, capitulos=("Capítulo 1.cbz", "Capítulo 2.cbz")):
    os.makedirs(pasta(nome), exist_ok=True)
    for c in capitulos:  # .cbz de verdade: o /files ignora arquivo pequeno (quebrado)
        with zipfile.ZipFile(os.path.join(pasta(nome), c), "w") as z:
            z.writestr("001.jpg", os.urandom(main.MIN_CBZ_SIZE_BYTES + 1024))  # acima do mínimo


async def novo_manhwa(title):
    async with database.async_session_maker() as s:
        m = ManhwaModel(title=title, status="reading", andamento="andamento",
                        current_chapter=3, download=True, notes="https://t.me/c/1/2")
        s.add(m)
        await s.commit()
        return m.id


async def renomear(mid, novo):
    async with database.async_session_maker() as s:
        atual = await main.get_manhwa(mid, db=s)
        dados = {k: atual[k] for k in main.ManhwaUpdate.model_fields if k in atual}
        dados["title"] = novo
        return await main.update_manhwa(mid, main.ManhwaUpdate(**dados), db=s)


async def titulo(mid):
    async with database.async_session_maker() as s:
        return (await s.get(ManhwaModel, mid)).title


async def rodar():
    async with database.engine.begin() as conn:
        await conn.run_sync(database.Base.metadata.create_all)

    print("1. renomear manhwa baixado → pasta vai junto")
    criar_pasta("Beginning After The End (em")
    mid = await novo_manhwa("Beginning After The End (em")
    resp = await renomear(mid, "  The Beginning After The End  ")
    check(resp["title"] == "The Beginning After The End", "título salvo (sem espaço sobrando)")
    check(not os.path.exists(pasta("Beginning After The End (em")), "pasta antiga não existe mais")
    check(sorted(os.listdir(pasta("The Beginning After The End"))) == ["Capítulo 1.cbz", "Capítulo 2.cbz"],
          "capítulos estão na pasta nova")
    check(resp["current_chapter"] == 3, "resto do manhwa intacto")

    print("2. pasta destino já existe → 409 e nada muda")
    criar_pasta("Outro Nome", ("Capítulo 9.cbz",))
    status = None
    try:
        await renomear(mid, "Outro Nome")
    except HTTPException as exc:
        status = exc.status_code
    check(status == 409, f"recusa com 409 (veio {status})")
    check(await titulo(mid) == "The Beginning After The End", "título não mudou")
    check(os.path.isdir(pasta("The Beginning After The End")), "pasta original continua lá")
    check(os.listdir(pasta("Outro Nome")) == ["Capítulo 9.cbz"], "pasta do outro intacta")

    print("3. manhwa sem pasta (nunca baixado) → renomeia normal")
    mid2 = await novo_manhwa("Sem Download")
    resp = await renomear(mid2, "Sem Download Novo")
    check(resp["title"] == "Sem Download Novo", "título salvo")
    check(not os.path.exists(pasta("Sem Download Novo")), "não cria pasta à toa")

    print("4. só muda caixa → mesma pasta, renomeia sem 409")
    resp = await renomear(mid, "the beginning after the end")
    check(resp["title"] == "the beginning after the end", "título salvo")
    check(os.listdir(os.environ["DOWNLOAD_DIR"]).count("the beginning after the end") == 1,
          "pasta com a caixa nova")

    print("5. título igual (editou outro campo) → nada acontece com a pasta")
    resp = await renomear(mid, "the beginning after the end")
    check(os.path.isdir(pasta("the beginning after the end")), "pasta continua")

    print("6. /files enxerga os capítulos depois do rename")
    async with database.async_session_maker() as s:
        files = await main.list_manhwa_files(mid, db=s)
    nomes = files["files"]
    check(len(nomes) == 2, f"2 capítulos listados (veio {len(nomes)})")

    print("7. título mudado DIRETO no banco (sem PUT) → acha a pasta e o sync cura")
    criar_pasta("De Goblin a Deus Goblin (em")
    mid3 = await novo_manhwa("De Goblin a Deus Goblin")  # título já limpo, pasta não
    async with database.async_session_maker() as s:
        files = await main.list_manhwa_files(mid3, db=s)
    check(len(files["files"]) == 2, f"/files acha os capítulos na pasta antiga (veio {len(files['files'])})")
    check(main._cbz_path("De Goblin a Deus Goblin", "Capítulo 1.cbz").endswith(
        os.path.join("De Goblin a Deus Goblin (em", "Capítulo 1.cbz")), "leitura do .cbz usa a pasta antiga")
    main._curar_pasta_download("De Goblin a Deus Goblin")
    check(os.path.isdir(pasta("De Goblin a Deus Goblin")) and not os.path.exists(pasta("De Goblin a Deus Goblin (em")),
          "download-all renomeia a pasta antes de baixar (não baixa tudo de novo)")

    print("8. duas pastas candidatas → não chuta")
    criar_pasta("Hidden Love (em andamento)")
    criar_pasta("Hidden Love (Finalizado)")
    check(main._pasta_existente("Hidden Love") is None, "ambíguo devolve None")
    main._curar_pasta_download("Hidden Love")
    check(os.path.isdir(pasta("Hidden Love (em andamento)")) and os.path.isdir(pasta("Hidden Love (Finalizado)")),
          "nenhuma pasta foi mexida")

    await database.engine.dispose()


if __name__ == "__main__":
    try:
        asyncio.run(rodar())
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print("\n" + ("✅ TODAS AS VERIFICAÇÕES PASSARAM" if not falhas else f"❌ {len(falhas)} falha(s)"))
    sys.exit(1 if falhas else 0)
