# -*- coding: utf-8 -*-
"""Teste: no Sincronizar, status Lendo ↔ Completos. "completed" só fica se a obra está
finalizada/cancelada/em hiato e não sobrou capítulo sem ler — senão volta pra "reading".

Roda contra SQLite em memória, com um diretório temporário no lugar de D:\\Manhwas.

    cd backend && venv/Scripts/python.exe test_reabrir_completo.py
"""
import asyncio
import os
import sys
import tempfile

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

import main
from database import Base
from models import Manhwa as ManhwaModel

CONTEUDO_CBZ = b"x" * (main.MIN_CBZ_SIZE_BYTES + 1)
falhas = []


def check(condicao: bool, descricao: str):
    print(f"  [{'OK  ' if condicao else 'FALHA'}] {descricao}")
    if not condicao:
        falhas.append(descricao)


def criar_pasta(tmp: str, titulo: str, n: int):
    pasta = os.path.join(tmp, titulo)
    os.makedirs(pasta, exist_ok=True)
    for i in range(1, n + 1):
        with open(os.path.join(pasta, f"Cap {i:02d}.cbz"), "wb") as f:
            f.write(CONTEUDO_CBZ)


async def status_de(session_maker, mid: int) -> str:
    async with session_maker() as s:
        r = await s.execute(select(ManhwaModel.status).where(ManhwaModel.id == mid))
        return r.scalar_one()


async def sincronizar(session_maker) -> dict:
    async with session_maker() as s:
        return await main.download_all_manhwas(s)


async def rodar():
    tmp = tempfile.mkdtemp(prefix="manhwas_reabrir_")
    main.DOWNLOAD_DIR = tmp

    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    main.async_session_maker = session_maker
    # O sync dispara a tradução da Asura em segundo plano — fora do escopo aqui.
    main._iniciar_traducao_pos_sync = lambda: None

    casos = {
        # título: (status, andamento, current_chapter, caps em disco)
        "Finalizado Lido": ("completed", "finalizado", 5, 5),
        "Hiato Lido": ("completed", "hiato", 3, 3),
        "Cancelado Lido": ("completed", "cancelado", 2, 2),
        "Finalizado Cap Novo": ("completed", "finalizado", 5, 6),
        "Em Andamento Lido": ("completed", "andamento", 4, 4),
        "Sem Andamento": ("completed", None, 4, 4),
        "Finalizado Sem Pasta": ("completed", "finalizado", 1, 0),
        "Lendo Andamento": ("reading", "andamento", 1, 4),
        "Plan": ("plan_to_read", "andamento", 0, 4),
        "Lendo Finalizado Lido": ("reading", "finalizado", 4, 4),
        "Lendo Finalizado Faltando": ("reading", "finalizado", 3, 4),
        "Lendo Hiato Lido": ("reading", "hiato", 4, 4),
        "Lendo Finalizado Sem Pasta": ("reading", "finalizado", 2, 0),
        "Plan Finalizado Lido": ("plan_to_read", "finalizado", 4, 4),
    }
    ids = {}
    async with session_maker() as s:
        for titulo, (status, andamento, atual, caps) in casos.items():
            if caps:
                criar_pasta(tmp, titulo, caps)
            m = ManhwaModel(title=titulo, status=status, current_chapter=atual, total_chapters=caps or None)
            m.andamento = andamento
            s.add(m)
            await s.flush()
            ids[titulo] = m.id
        await s.commit()

    print("\n1) Sincronizar (sem manhwas elegíveis pro Telegram) reconcilia os status")
    resp = await sincronizar(session_maker)
    print(f"   mensagem: {resp['message']}")
    esperado = {
        "Finalizado Lido": "completed",
        "Hiato Lido": "completed",
        "Cancelado Lido": "completed",
        "Finalizado Cap Novo": "reading",
        "Em Andamento Lido": "reading",
        "Sem Andamento": "reading",
        "Finalizado Sem Pasta": "completed",
        "Lendo Andamento": "reading",
        "Plan": "plan_to_read",
        "Lendo Finalizado Lido": "completed",
        "Lendo Finalizado Faltando": "reading",
        "Lendo Hiato Lido": "reading",
        "Lendo Finalizado Sem Pasta": "reading",
        "Plan Finalizado Lido": "plan_to_read",
    }
    for titulo, st in esperado.items():
        obtido = await status_de(session_maker, ids[titulo])
        check(obtido == st, f"{titulo}: {obtido} (esperado {st})")
    mudou = {r["title"]: r["para"] for r in resp["status_alterados"]}
    check(mudou == {"Finalizado Cap Novo": "reading", "Em Andamento Lido": "reading",
                    "Sem Andamento": "reading", "Lendo Finalizado Lido": "completed"},
          f"status_alterados na resposta ({mudou})")
    check("3 voltaram pra Lendo, 1 foram pra Completos" in resp["message"], "mensagem resume as mudanças")

    print("\n2) Terminou de ler o finalizado → vai pra completed no próximo sync")
    for titulo, cap in (("Finalizado Cap Novo", 6), ("Lendo Finalizado Faltando", 4)):
        async with session_maker() as s:
            await main.update_current_chapter(ids[titulo], main.UpdateCurrentChapter(current_chapter=cap), s)
    resp = await sincronizar(session_maker)
    check(await status_de(session_maker, ids["Finalizado Cap Novo"]) == "completed",
          "Finalizado Cap Novo lido até o 6 → completed")
    check(await status_de(session_maker, ids["Lendo Finalizado Faltando"]) == "completed",
          "Lendo Finalizado Faltando lido até o 4 → completed")
    resp = await sincronizar(session_maker)
    check(resp["status_alterados"] == [], "nada muda no 2º sync")

    print("\n3) Status só muda no Sincronizar: GET /api/manhwas não mexe")
    async with session_maker() as s:
        m = await s.get(ManhwaModel, ids["Em Andamento Lido"])
        m.status = "completed"
        await s.commit()
    async with session_maker() as s:
        await main.get_manhwas(None, s)
        await s.commit()
    check(await status_de(session_maker, ids["Em Andamento Lido"]) == "completed",
          "listagem não altera status")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(rodar())
    print(f"\n{'TUDO OK' if not falhas else f'{len(falhas)} FALHA(S)'}")
    sys.exit(1 if falhas else 0)
