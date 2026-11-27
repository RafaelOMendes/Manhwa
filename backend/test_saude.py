# -*- coding: utf-8 -*-
"""Verificação de fontes (saude.py) e re-vínculo de tópico morto no import.

Roda sem pytest: `python test_saude.py`. SQLite temporário, Telegram e IA
falsos — nunca o banco real, o Telegram nem o Claude Code.
"""
import asyncio
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timedelta, timezone

TMP = tempfile.mkdtemp(prefix="manhwa_saude_")
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{os.path.join(TMP, 'db.sqlite').replace(os.sep, '/')}"
os.environ["DOWNLOAD_DIR"] = os.path.join(TMP, "Manhwas")
os.environ["ERROR_LOGGING_ENABLED"] = "0"

import database  # noqa: E402
import ia_situacao  # noqa: E402
import main  # noqa: E402
import saude  # noqa: E402
from models import Manhwa as ManhwaModel, ManhwaSaude  # noqa: E402

falhas = []
AGORA = datetime.now(timezone.utc)


def check(cond, desc):
    print(f"   {'✅' if cond else '❌'} {desc}")
    if not cond:
        falhas.append(desc)


def dias(n):
    return AGORA - timedelta(days=n)


class FakeScraper:
    def __init__(self, respostas):
        self.respostas = respostas
        self.chamadas = []

    async def topic_health(self, link):
        self.chamadas.append(link)
        r = self.respostas[link]
        return r.pop(0) if isinstance(r, list) else r


def ok(d):
    return {"status": "ok", "ultimo_post_at": d, "total": 50, "error_type": None, "error_message": None}


MORTO = {"status": "morto", "ultimo_post_at": None, "total": None, "error_type": "entity_not_found",
         "error_message": "apagado"}
ERRO = {"status": "erro", "ultimo_post_at": None, "total": None, "error_type": "network", "error_message": "caiu"}


async def novo(title, notes, andamento="andamento", status="plan_to_read", download=False, cover=None):
    async with database.async_session_maker() as s:
        m = ManhwaModel(title=title, notes=notes, andamento=andamento, status=status, download=download,
                        cover_url=cover)
        s.add(m)
        await s.commit()
        return m.id


async def ler(mid):
    async with database.async_session_maker() as s:
        m = await s.get(ManhwaModel, mid)
        r = await s.get(ManhwaSaude, mid)
        return m, r


async def contar_manhwas():
    async with database.async_session_maker() as s:
        from sqlalchemy import func, select
        return (await s.execute(select(func.count()).select_from(ManhwaModel))).scalar()


def parte_pura():
    print("\n1. Regras puras")
    check(saude.classificar(ok(dias(3)), AGORA) == "ok", "postou há 3 dias → ok")
    check(saude.classificar(ok(dias(15)), AGORA) == "parado", "15 dias sem postar → parado")
    check(saude.classificar(MORTO, AGORA) == "morto", "erro definitivo → morto")
    check(saude.classificar(ERRO, AGORA) is None, "erro temporário → None (mantém o anterior)")
    check(saude.precisa_ia("parado", "andamento", None, AGORA), "parado em andamento sem veredito → IA")
    check(not saude.precisa_ia("parado", "finalizado", None, AGORA), "parado e já finalizado → sem IA")
    check(not saude.precisa_ia("parado", "hiato", dias(5), AGORA), "veredito de 5 dias ainda vale")
    check(saude.precisa_ia("parado", "hiato", dias(40), AGORA), "veredito de 40 dias vence → IA de novo")
    check(not saude.precisa_ia("morto", "andamento", None, AGORA), "tópico morto não vai pra IA")
    check(saude.rotulo_pela_ia("andamento", {"situacao": "hiato", "confianca": "media"}) == "hiato",
          "hiato com confiança média troca o rótulo")
    check(saude.rotulo_pela_ia("andamento", {"situacao": "hiato", "confianca": "baixa"}) is None,
          "confiança baixa não troca")
    check(saude.rotulo_pela_ia("andamento", {"situacao": "desconhecido", "confianca": "alta"}) is None,
          "desconhecido não troca")
    parado = {"fonte_status": "parado", "ultimo_post_at": dias(20).isoformat()}
    check("falta verificar" in saude.motivo_atencao(parado, "andamento", "t.me/x"), "parado sem IA → atenção")
    check(saude.motivo_atencao({**parado, "ia_situacao": "hiato", "ia_confianca": "alta"}, "hiato", "t.me/x") is None,
          "hiato confirmado → sem atenção")
    check("segue saindo" in saude.motivo_atencao({**parado, "ia_situacao": "andamento", "ia_confianca": "alta"},
                                                  "andamento", "t.me/x"), "obra segue saindo → atenção")
    check("não existe" in saude.motivo_atencao({"fonte_status": "morto"}, "andamento", "t.me/x"), "morto → atenção")
    check(saude.motivo_atencao(None, "andamento", "") == "Sem fonte cadastrada", "sem link → atenção")

    print("\n2. Leitura da saída do Claude Code")
    saida = json.dumps({"type": "result", "is_error": False, "result": "",
                        "structured_output": {"situacao": "finalizado", "confianca": "alta", "resumo": "Acabou.",
                                              "fontes": ["https://a.com", "lixo"]}})
    v = ia_situacao.interpretar_saida(saida)
    check(v["situacao"] == "finalizado" and v["fontes"] == ["https://a.com"], "structured_output lido, URL inválida fora")
    v = ia_situacao.interpretar_saida(json.dumps({"type": "result", "result":
                                                  'Pronto: {"situacao": "xx", "confianca": "?", "resumo": "r", "fontes": []}'}))
    check(v["situacao"] == "desconhecido" and v["confianca"] == "baixa", "JSON no texto, enums inválidos → desconhecido/baixa")
    try:
        ia_situacao.interpretar_saida(json.dumps({"type": "result", "is_error": True, "result": "limite"}))
        check(False, "is_error deveria lançar")
    except RuntimeError:
        check(True, "is_error → RuntimeError")


async def parte_job():
    print("\n3. Job completo (Telegram e IA falsos)")
    a = await novo("Em Dia", "https://t.me/c/1/10")
    b = await novo("Parou - Stopped", "https://t.me/c/1/20", status="reading")
    c = await novo("Morreu", "https://t.me/c/1/30")
    d = await novo("Voltou", "https://t.me/c/1/40", andamento="hiato")
    e = await novo("Acabou Faz Tempo", "https://t.me/c/1/50", andamento="finalizado")
    f = await novo("Sem Link", "")
    g = await novo("Outro Site", "https://exemplo.com/obra")
    h = await novo("Rede Caiu", "https://t.me/c/1/80")
    i = await novo("Ninguem Sabe", "https://t.me/c/1/90")
    async with database.async_session_maker() as s:  # H já era parado antes
        s.add(ManhwaSaude(manhwa_id=h, fonte_status="parado", ultimo_post_at=dias(30)))
        await s.commit()

    fake = FakeScraper({
        "https://t.me/c/1/10": ok(dias(2)), "https://t.me/c/1/20": ok(dias(25)), "https://t.me/c/1/30": MORTO,
        "https://t.me/c/1/40": ok(dias(1)), "https://t.me/c/1/50": ok(dias(300)),
        "https://t.me/c/1/80": [ERRO, ERRO], "https://t.me/c/1/90": ok(dias(18)),
    })
    perguntados = []

    def ia_falsa(titulo, ultimo, agora):
        perguntados.append(titulo)
        if titulo.startswith("Parou"):
            return {"situacao": "hiato", "confianca": "alta", "resumo": "Em hiato.", "fontes": ["https://x.com"]}
        return {"situacao": "desconhecido", "confianca": "baixa", "resumo": "?", "fontes": []}

    async def get_fake():
        return fake

    check(saude.iniciar(database.async_session_maker, get_fake, usar_ia=True, ia_max=10, verificador_ia=ia_falsa),
          "job iniciou")
    check(not saude.iniciar(database.async_session_maker, get_fake), "segundo job recusado enquanto roda")
    await saude.esperar()
    est = saude.ESTADO
    check(not est["rodando"] and est["checados"] == 9, f"9 manhwas checados ({est['checados']})")

    ma, ra = await ler(a)
    check(ra.fonte_status == "ok" and ra.fonte_tipo == "telegram", "A ok, tipo telegram")
    mb, rb = await ler(b)
    check(rb.fonte_status == "parado" and mb.andamento == "hiato", "B parado → IA disse hiato → rótulo hiato")
    check(json.loads(rb.ia_fontes) == ["https://x.com"] and rb.ia_resumo == "Em hiato.", "B veredito gravado")
    mc, rc = await ler(c)
    check(rc.fonte_status == "morto" and rc.erro_tipo == "entity_not_found", "C morto")
    md, rd = await ler(d)
    check(rd.fonte_status == "ok" and md.andamento == "andamento", "D voltou a postar → hiato vira andamento")
    me, re_ = await ler(e)
    check(re_.fonte_status == "parado" and me.andamento == "finalizado" and re_.ia_situacao is None,
          "E parado mas finalizado → sem IA, rótulo mantido")
    _, rf = await ler(f)
    check(rf.fonte_status == "sem_fonte", "F sem fonte")
    _, rg = await ler(g)
    check(rg.fonte_status == "nao_suportada" and rg.fonte_tipo is None, "G fonte não suportada")
    _, rh = await ler(h)
    check(rh.fonte_status == "parado" and rh.erro_tipo == "network", "H erro temporário mantém 'parado' e registra o erro")
    check(fake.chamadas.count("https://t.me/c/1/80") == 2, "erro temporário teve 1 retry")
    mi, ri = await ler(i)
    check(ri.ia_situacao == "desconhecido" and mi.andamento == "andamento", "I IA sem certeza → rótulo mantido")
    check(set(perguntados) == {"Parou - Stopped", "Ninguem Sabe", "Rede Caiu"},
          f"IA só nos parados em andamento/hiato ({sorted(perguntados)})")
    check(perguntados[0] == "Parou - Stopped", "quem eu leio vem primeiro na fila da IA")
    alt = {(x["id"], x["para"]) for x in est["rotulos_alterados"]}
    check(alt == {(b, "hiato"), (d, "andamento")}, "rótulos alterados reportados")

    async with database.async_session_maker() as s:
        lista = {x["manhwa_id"]: x for x in await main.saude_listar(db=s)}
    check(lista[b]["atencao"] is None, "B (hiato confirmado) sai da atenção")
    check("não existe" in (lista[c]["atencao"] or ""), "C (morto) em atenção")
    check("não teve certeza" in (lista[i]["atencao"] or ""), "I (IA incerta) em atenção")
    check(lista[a]["atencao"] is None and lista[e]["atencao"] is None, "A e E sem atenção")

    print("\n4. Limite da IA por rodada")
    perguntados.clear()
    async with database.async_session_maker() as s:
        for mid in (b, i, h):
            r = await s.get(ManhwaSaude, mid)
            r.ia_checado_at = None
        await s.commit()
    fake.respostas["https://t.me/c/1/80"] = ok(dias(40))
    saude.iniciar(database.async_session_maker, get_fake, usar_ia=True, ia_max=1, verificador_ia=ia_falsa)
    await saude.esperar()
    check(len(perguntados) == 1 and saude.ESTADO["ia_total"] == 1, "ia_max=1 → só 1 pesquisa")

    print("\n5. Trocar a fonte no PUT apaga a saúde antiga")
    async with database.async_session_maker() as s:
        atual = await main.get_manhwa(c, db=s)
        dados = {k: atual[k] for k in main.ManhwaUpdate.model_fields if k in atual}
        dados["notes"] = "https://t.me/c/1/31"
        await main.update_manhwa(c, main.ManhwaUpdate(**dados), db=s)
    _, rc = await ler(c)
    check(rc is None, "saúde de C sumiu (próxima verificação checa o link novo)")
    return c


async def parte_import():
    print("\n6. Import re-vincula manhwa de tópico morto")
    x = await novo("Ilha Perdida - Lost Island", "https://t.me/c/1/700", cover="/covers/cover_Ilha_100.jpg")
    y = await novo("Outro Morto", "https://t.me/c/1/800", cover="/covers/cover_Outro_200.jpg")
    async with database.async_session_maker() as s:
        s.add(ManhwaSaude(manhwa_id=x, fonte_status="morto"))
        s.add(ManhwaSaude(manhwa_id=y, fonte_status="vazio"))  # vazio também conta como morto
        await s.commit()
    antes = await contar_manhwas()
    async with database.async_session_maker() as s:
        titulos, links, posts = await main._ler_existentes(s)
        mortos = await main._ler_mortos(s)
    check(100 not in posts and "t.me/c/1/700" not in links, "morto fica fora dos existentes (scraper relê o post)")
    lote = [
        # mesmo post, tópico novo → re-vincula
        {"title": "Ilha Perdida - Lost Island", "raw_title": "Ilha Perdida - Lost Island", "post_id": 100,
         "notes": "https://t.me/c/1/701", "cover_url": "/covers/cover_Ilha_100.jpg"},
        # o outro morto reaparece com o MESMO link morto → não duplica
        {"title": "Outro Morto", "raw_title": "Outro Morto", "post_id": 200, "notes": "https://t.me/c/1/800",
         "cover_url": "/covers/cover_Outro_200.jpg"},
    ]
    sim = main._resumo_simulacao(lote, titulos, links, posts, mortos=mortos, banco=[])
    check([r["id"] for r in sim["would_relink"]] == [x] and sim["would_import_count"] == 0,
          "simulação: 1 re-vínculo, 0 novos")
    rel = {}
    imp, pul = await main._persist_telegram_import(lote, "plan_to_read", {"titles": {}, "ignore": {}}, relatorio=rel)
    mx, rx = await ler(x)
    check(mx.notes == "https://t.me/c/1/701" and rx is None, "X ganhou o tópico novo e a saúde voltou a pendente")
    my, ry = await ler(y)
    check(my.notes == "https://t.me/c/1/800" and ry.fonte_status == "vazio", "Y (vazio) continua igual, sem cópia")
    check(imp == 0 and await contar_manhwas() == antes, "nenhuma cópia criada")
    check([r["id"] for r in rel.get("revinculados", [])] == [x], "relatório lista o re-vinculado")


async def parte_ia_fora():
    print("\n7. IA deslogada para a rodada inteira; modo só-IA")
    ids = [await novo(f"Parado {n}", f"https://t.me/c/9/{n}") for n in range(6)]
    fake = FakeScraper({f"https://t.me/c/9/{n}": ok(dias(30)) for n in range(6)})

    async def get_fake():
        return fake

    chamadas = []

    def ia_deslogada(titulo, ultimo, agora):
        chamadas.append(titulo)
        raise ia_situacao.IaIndisponivel(ia_situacao.MSG_LOGIN)

    saude.iniciar(database.async_session_maker, get_fake, usar_ia=True, ia_max=6, ids=ids, verificador_ia=ia_deslogada)
    await saude.esperar()
    est = saude.ESTADO
    check(len(chamadas) <= saude.IA_PARALELO, f"parou cedo ({len(chamadas)} chamadas, não 6)")
    check(est["ia_bloqueio"] == ia_situacao.MSG_LOGIN and not est["erros_ia"], "bloqueio único, sem 6 erros repetidos")
    check("A IA parou" in est["mensagem"] and "deslogado" in est["mensagem"], "mensagem final explica o login")
    _, r = await ler(ids[0])
    check(r.ia_checado_at is None, "nada marcado como pesquisado (entra na próxima rodada)")

    chamadas.clear()
    fake.chamadas.clear()

    def ia_ok(titulo, ultimo, agora):
        chamadas.append(titulo)
        return {"situacao": "finalizado", "confianca": "alta", "resumo": "Acabou.", "fontes": []}

    saude.iniciar(database.async_session_maker, get_fake, usar_ia=False, ia_max=6, ids=ids,
                  verificador_ia=ia_ok, so_ia=True)
    await saude.esperar()
    est = saude.ESTADO
    check(not fake.chamadas, "só-IA não chama o Telegram")
    check(len(chamadas) == 6 and est["ia_ok"] == 6, "só-IA pesquisou os 6 parados (status gravado)")
    m, _ = await ler(ids[0])
    check(m.andamento == "finalizado", "rótulo trocado no modo só-IA")
    check("fontes checadas" not in est["mensagem"] and "6 pesquisados" in est["mensagem"], f"mensagem só da IA: {est['mensagem']}")
    check(isinstance(ia_situacao._erro_geral("You've hit your usage limit"), ia_situacao.IaIndisponivel),
          "limite de uso também para a rodada")
    check(ia_situacao._erro_geral("timeout lendo página") is None, "erro comum não para a rodada")


async def rodar():
    await database.create_tables()
    parte_pura()
    await parte_job()
    await parte_import()
    await parte_ia_fora()
    await database.engine.dispose()


if __name__ == "__main__":
    try:
        asyncio.run(rodar())
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n{'❌ ' + str(len(falhas)) + ' falha(s)' if falhas else '✅ tudo certo'}")
    sys.exit(1 if falhas else 0)
