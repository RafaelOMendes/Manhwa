# -*- coding: utf-8 -*-
"""Normaliza os títulos JÁ gravados no banco com `title_utils.normalize_title`.

    python normalize_titles.py                 # só mostra o que mudaria (dry-run)
    python normalize_titles.py --apply         # grava
    python normalize_titles.py --apply --merge-duplicates
        # também apaga as CÓPIAS criadas pelo import antigo (mesmo link de tópico),
        # mantendo o registro mais antigo — só apaga cópia sem nenhum uso
        # (plan_to_read, capítulo 0, sem download, sem progresso salvo).

Além do título:
- `andamento` passa pra "finalizado" se o título antigo dizia isso;
- a pasta dos .cbz em DOWNLOAD_DIR é renomeada junto (o nome da pasta sai do
  título), senão o manhwa "perderia" os capítulos baixados;
- os títulos antigos vão pra backups/titles_<data>.json (pra desfazer).
"""
import argparse
import asyncio
import json
import os
import sys
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

from sqlalchemy import delete, func, select  # noqa: E402

import database  # noqa: E402
from models import ChapterProgress, Manhwa  # noqa: E402
from title_utils import derive_andamento, normalize_title  # noqa: E402

DOWNLOAD_DIR = os.environ.get("DOWNLOAD_DIR", r"D:\Manhwas")


def _pasta(title: str) -> str:
    # Mesmo saneamento de main._manhwa_download_dir / scraper.download_cbz_from_topic
    safe = "".join(c for c in title if c.isalnum() or c in " _-().").strip()
    return os.path.join(DOWNLOAD_DIR, safe or "Manhwa_Desconhecido")


async def run(apply: bool, merge: bool) -> int:
    database.engine.echo = False
    async with database.async_session_maker() as s:
        manhwas = (await s.execute(select(Manhwa).order_by(Manhwa.id))).scalars().all()
        progresso = dict((await s.execute(
            select(ChapterProgress.manhwa_id, func.count()).group_by(ChapterProgress.manhwa_id)
        )).all())

        backup, mudancas = [], 0
        for m in manhwas:
            novo = normalize_title(m.title)
            novo_andamento = "finalizado" if derive_andamento(m.title) == "finalizado" else m.andamento
            if novo == m.title and novo_andamento == m.andamento:
                continue
            mudancas += 1
            print(f"{m.id:>5} | {m.title!r}\n      -> {novo!r}" +
                  (f"  [andamento: {m.andamento} -> {novo_andamento}]" if novo_andamento != m.andamento else ""))
            velha, nova = _pasta(m.title), _pasta(novo)
            renomear = velha != nova and os.path.isdir(velha)
            if renomear:
                if os.path.exists(nova):
                    print(f"      ⚠️  pasta destino já existe, título NÃO alterado: {nova}")
                    continue
                print(f"      📁 {velha} -> {nova}")
            backup.append({"id": m.id, "title": m.title, "andamento": m.andamento})
            if apply:
                if renomear:
                    os.rename(velha, nova)
                m.title, m.andamento = novo, novo_andamento

        # Cópias do import antigo: mesmo link de tópico (notes).
        por_link = {}
        for m in manhwas:
            if m.notes and m.notes.strip():
                por_link.setdefault(m.notes.strip(), []).append(m)
        apagar = []
        for grupo in por_link.values():
            if len(grupo) < 2:
                continue
            manter, *copias = sorted(grupo, key=lambda x: x.id)
            for c in copias:
                sem_uso = (c.status == "plan_to_read" and not c.current_chapter and not c.download
                           and not progresso.get(c.id) and c.rating is None)
                print(f"DUP  {manter.id} {manter.title!r} <- cópia {c.id} {c.title!r}"
                      + ("" if sem_uso else "  ⚠️ cópia tem uso, NÃO apaga"))
                if sem_uso:
                    apagar.append(c)

        print(f"\n{mudancas} título(s) a normalizar, {len(apagar)} cópia(s) duplicada(s)"
              + ("" if merge else " (use --merge-duplicates pra apagar)"))
        if not apply:
            print("dry-run: nada gravado (use --apply)")
            return 0

        if merge:
            for c in apagar:
                backup.append({"id": c.id, "deleted": c.to_dict()})
                await s.delete(c)
        if backup:
            os.makedirs("backups", exist_ok=True)
            arq = os.path.join("backups", f"titles_{datetime.now():%Y-%m-%d_%H%M%S}.json")
            with open(arq, "w", encoding="utf-8") as f:
                json.dump(backup, f, ensure_ascii=False, indent=1)
            print(f"backup: {arq}")
        await s.commit()
        print("✅ gravado")
    await database.engine.dispose()
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--merge-duplicates", action="store_true")
    a = ap.parse_args()
    sys.exit(asyncio.run(run(a.apply, a.merge_duplicates)))
