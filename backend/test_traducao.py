# -*- coding: utf-8 -*-
"""Tradução automática (traducao/): quem entra na fila, nome dos arquivos e a
troca pelo capítulo do Telegram. Roda sem pytest: `python test_traducao.py`.
Sem rede, sem IA (pastas temporárias e imagens sintéticas)."""
import os
import shutil
import sys
import tempfile
import zipfile
from datetime import datetime, timedelta, timezone

import cv2
import numpy as np

import ia_situacao

from traducao import deteccao, diagramacao, job, pipeline

falhas = []
AGORA = datetime.now(timezone.utc)


def check(cond, desc):
    print(("  ok  " if cond else "  FALHOU ") + desc)
    if not cond:
        falhas.append(desc)


def cbz(pasta, nome, conteudo=b"x"):
    with zipfile.ZipFile(os.path.join(pasta, nome), "w") as z:
        z.writestr("001.jpg", conteudo)


print("elegível")
check(job.elegivel(True, True, None, AGORA), "forçar Asura entra mesmo sem saúde")
check(not job.elegivel(False, True, None, AGORA), "sem download não entra")
check(job.elegivel(True, False, {"fonte_status": "morto"}, AGORA), "tópico morto entra")
check(job.elegivel(True, False, {"fonte_status": "parado", "ultimo_post_at": AGORA - timedelta(days=31)}, AGORA),
      "31 dias sem capítulo entra")
check(not job.elegivel(True, False, {"fonte_status": "parado", "ultimo_post_at": AGORA - timedelta(days=20)}, AGORA),
      "20 dias sem capítulo não entra")
check(not job.elegivel(True, False, {"fonte_status": "ok", "ultimo_post_at": None}, AGORA), "sem data não entra")

check(job.limite_por_manhwa(True) >= job.limite_por_manhwa(False), "forçar Asura traduz pelo menos o mesmo por rodada")

print("números e nomes")
check(pipeline.numero_capitulo("Capítulo 252.cbz") == 252, "Capítulo N")
check(pipeline.numero_capitulo("Chapter 160.cbz") == 160, "Chapter N")
check(pipeline.numero_capitulo("Cap. 10.5.cbz") == 10.5, "capítulo fracionado")
tmp = tempfile.mkdtemp(prefix="manhwa_trad_")
try:
    p1 = os.path.join(tmp, "a")
    os.makedirs(p1)
    cbz(p1, "Chapter 1.cbz")
    cbz(p1, "Chapter 2.cbz")
    check(pipeline.nome_arquivo(p1, 3) == "Chapter 3.cbz", "segue o padrão em inglês da pasta")
    p2 = os.path.join(tmp, "b")
    os.makedirs(p2)
    cbz(p2, "Capítulo 1.cbz")
    check(pipeline.nome_arquivo(p2, 2) == "Capítulo 2.cbz", "padrão em português")

    print("troca pelo Telegram")
    cbz(p2, "Capítulo 2.cbz", b"claude")
    cbz(p2, "Capítulo 3.cbz", b"claude3")
    reg = pipeline.ler_registro(p2)
    for n in ("Capítulo 2.cbz", "Capítulo 3.cbz"):
        reg["arquivos"][n] = {"cap": float(n.split()[1][:-4]), "tamanho": os.path.getsize(os.path.join(p2, n))}
    pipeline.gravar_registro(p2, reg)
    # Telegram postou o 2 com outro nome e sobrescreveu o 3 (tamanho diferente)
    cbz(p2, "Cap 02 - Telegram.cbz", b"telegram")
    cbz(p2, "Capítulo 3.cbz", b"telegram-3-maior")
    removidos = pipeline.limpar_apos_telegram(p2)
    check(not os.path.exists(os.path.join(p2, "Capítulo 2.cbz")), "o do Claude sai quando o Telegram tem o mesmo capítulo")
    check(os.path.exists(os.path.join(p2, "Cap 02 - Telegram.cbz")), "o do Telegram fica")
    check(os.path.exists(os.path.join(p2, "Capítulo 3.cbz")), "sobrescrito pelo Telegram continua lá")
    check(pipeline.ler_registro(p2)["arquivos"] == {}, "registro esvaziado")
    check(sorted(removidos) == ["Capítulo 2.cbz", "Capítulo 3.cbz"], "lista dos trocados")

    print("detecção e diagramação (imagem sintética)")
    import cv2
    Q = np.full((900, 900, 3), 120, np.uint8)
    cv2.ellipse(Q, (450, 300), (260, 150), 0, 0, 360, (255, 255, 255), -1)
    cv2.ellipse(Q, (450, 300), (260, 150), 0, 0, 360, (0, 0, 0), 4)
    cv2.putText(Q, "HELLO THERE", (300, 290), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 0), 3)
    cv2.putText(Q, "FRIEND", (370, 322), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 0), 3)
    blocos = deteccao.detectar_blocos(Q)
    check(len(blocos) == 1, f"acha 1 bloco no balão ({len(blocos)})")
    if blocos:
        log = diagramacao.diagramar(Q, blocos, {0: ("OLÁ, AMIGO", "n")})
        check(log and "px" in log[0], f"escreve o português ({log})")
        folhas = deteccao.folhas_de_leitura(Q, blocos, tmp)
        check(len(folhas) == 1 and os.path.exists(folhas[0]), "gera a folha de leitura")
        folhas = deteccao.folhas_de_leitura(Q, blocos, tmp, prefixo="d", ids=[])
        check(folhas == [], "folha só das falas duvidosas: nenhuma duvidosa, nenhuma folha")

    print("tradução em lote (OCR)")
    from traducao import ia, ocr
    check(ocr._parece_lixo("AF DoE to M= JUST ue"), "OCR com minúsculas no meio = lixo")
    check(not ocr._parece_lixo("COME ON! DON'T JUST RUN AWAY!"), "fala normal não é lixo")
    check(not ocr._parece_lixo("......"), "só reticências é fala válida")
    m = ia._marcas({"escuro": True, "alt": 30, "duvida": True}, 15)
    check(m == "[escuro, enorme, IMAGEM] ", f"marcas pro Claude ({m})")
    preps = [{"falas": [0] * n} for n in (300, 300, 300, 50)]
    lotes = list(pipeline._lotes(iter(preps), 700, 5))
    check([len(l) for l in lotes] == [2, 2], f"lotes respeitam o máximo de falas ({[len(l) for l in lotes]})")
    lotes = list(pipeline._lotes(iter([{"falas": [0]}] * 7), 700, 3))
    check([len(l) for l in lotes] == [3, 3, 1], "lotes respeitam o máximo de capítulos")
    print("exemplos da scan BR")
    from traducao import referencia
    en = [{"en": f"LINE {i}", "y": 0.1 + i * 0.1} for i in range(8)]
    pt = [{"en": "CREDITOS", "y": 0.02}] + [{"en": f"FALA {i}", "y": 0.05 + 0.1 + i * 0.1 * 0.95} for i in range(8)]
    par = referencia.alinhar(en, pt)
    check([p["pt"] for p in par][:3] == ["FALA 0", "FALA 1", "FALA 2"] and len(par) >= 7,
          f"casa as falas mesmo com página de crédito a mais ({len(par)} pares)")
    check(referencia.par_limpo({"en": "WHERE ARE YOU GOING?", "pt": "PRA ONDE VOCÊ VAI?"}), "par bom fica")
    check(not referencia.par_limpo({"en": "WHERE ARE YOU GOING NOW, SIR?", "pt": "ER."}), "par com OCR ruim sai")
    locais = {248.0: "248.cbz", 249.0: "249.cbz", 250.0: "Capítulo 250.cbz", 251.0: "Capítulo 251.cbz"}
    check(referencia.capitulos_br(locais, {"Capítulo 251.cbz"}, [248.0, 249.0, 250.0, 251.0]) == [250.0, 249.0],
          "aprende dos 2 últimos capítulos BR (não dos do Claude)")
    if ocr.disponivel() and blocos:
        lidas = ocr.ler_blocos(Q, deteccao.detectar_blocos(Q) or blocos)  # texto agora vai pro centro do balão
        check("AMIG" in lidas[0]["en"].upper(), f"OCR lê o balão já diagramado ({lidas[0]['en']!r})")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("Gemini pela API")
from traducao import gemini_api
check(gemini_api.escolher_modelo(["models/gemini-2.5-flash", "models/gemini-3.0-flash", "models/gemini-3.0-flash-lite",
                                   "models/gemini-3.5-flash-preview", "models/gemini-2.5-pro"]) == "gemini-3.0-flash",
      "escolhe o flash estável mais novo")
dia = {"details": [{"violations": [{"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier"}]}]}
minuto = {"details": [{"violations": [{"quotaId": "GenerateRequestsPerMinutePerProjectPerModel-FreeTier"}]},
                      {"retryDelay": "17s"}]}
check(gemini_api._limite_do_dia(dia) and not gemini_api._limite_do_dia(minuto), "separa limite do dia x do minuto")
check(gemini_api._espera_pedida(minuto) == 17.0, "respeita o retryDelay da API")
_chave = os.environ.pop("GEMINI_API_KEY", None)
_chave_m = os.environ.pop("MISTRAL_API_KEY", None)
_chave_o = os.environ.pop("OPENAI_API_KEY", None)
_chave_w = os.environ.pop("GEMINI_1PSID", None)
_cab_w = os.environ.pop("GEMINI_WEB_COOKIE_HEADER", None)
from traducao import ia as _ia
check(_ia.motor() == "claude", "sem chave do Gemini traduz com o Claude")
os.environ["GEMINI_API_KEY"] = "x"
check(_ia.motor() == "api", "com chave do Gemini traduz pela API")
os.environ.pop("GEMINI_API_KEY")
for _k, _v in (("GEMINI_API_KEY", _chave), ("MISTRAL_API_KEY", _chave_m), ("OPENAI_API_KEY", _chave_o),
               ("GEMINI_1PSID", _chave_w), ("GEMINI_WEB_COOKIE_HEADER", _cab_w)):
    if _v:
        os.environ[_k] = _v

print("Gemini pela sessão web (assinatura)")
from traducao import gemini_web
check(gemini_web.escolher_modelos(["gemini-2.5-pro", "gemini-2.5-flash", "gemini-2.0-flash",
                                   "gemini-2.5-flash-lite", "gemini-3.0-flash-thinking", "gemini-3.0-flash"])
      == ["gemini-3.0-flash", "gemini-2.5-flash", "gemini-2.0-flash", "gemini-2.5-pro"],
      "web: flash mais novo primeiro (limites maiores), depois o pro")
check(gemini_web.escolher_modelos(["gemini-flash-latest", "gemini-2.5-flash-exp"]) == [],
      "web: fora lite/exp/preview/latest (a conta escolhe sozinha)")
_1psid = os.environ.pop("GEMINI_1PSID", None)
_cab_w = os.environ.pop("GEMINI_WEB_COOKIE_HEADER", None)
check(not gemini_web.configurado(), "web: sem cookie não está configurado")
os.environ["GEMINI_1PSID"] = "x"
check(_ia.motor() == "api" and gemini_web.configurado(), "web: com cookie traduz pela sessão da assinatura")
if _cab_w:
    os.environ["GEMINI_WEB_COOKIE_HEADER"] = _cab_w
else:
    os.environ.pop("GEMINI_WEB_COOKIE_HEADER", None)
if _1psid:
    os.environ["GEMINI_1PSID"] = _1psid
else:
    os.environ.pop("GEMINI_1PSID", None)

print("reserva GPT: Gemini 3x, depois GPT")
from traducao import gpt_api, mistral_api
check(mistral_api.escolher_modelo([{"id": "mistral-large-latest", "capabilities": {"vision": False}},
                                   {"id": "mistral-medium-latest", "capabilities": {"vision": True, "completion_chat": True}},
                                   {"id": "mistral-small-latest", "capabilities": {"vision": True}}])
      == "mistral-medium-latest", "Mistral: o mais forte que lê imagem")
_mis_conf = mistral_api.configurado
mistral_api.configurado = lambda: False
check(gpt_api.escolher_modelo(["gpt-4o", "gpt-5", "gpt-5.2", "gpt-5.2-mini", "gpt-5-nano", "o3"]) == "gpt-5.2",
      "GPT: escolhe o principal mais novo")
check(gemini_api.escolher_modelos(["models/gemini-3.8-flash", "models/gemini-3.7-flash", "models/gemini-3.8-flash-lite",
                                    "models/gemini-flash-latest", "models/gemini-omni-1.2-flash"])
      == ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-flash-latest"], "ordem dos modelos Flash")
_orig = (gemini_api.gerar, gpt_api.gerar, gemini_api.configurado, gpt_api.configurado, _ia.ESPERA_GEMINI,
         gemini_api.modelos, gemini_web.configurado, gemini_web.gerar)
gemini_web.configurado = lambda: False
gemini_api.modelos = lambda: ["m1", "m2"]
chamadas = []
def _gem_falha(prompt, imagens=None, json_saida=True, modelo_usado=None):
    chamadas.append("gemini"); raise RuntimeError("Gemini: limite por minuto")
def _gpt_ok(prompt, imagens=None, json_saida=True):
    chamadas.append("gpt"); return '{"ok": 1}'
gemini_api.gerar, gpt_api.gerar = _gem_falha, _gpt_ok
gemini_api.configurado = gpt_api.configurado = lambda: True
_ia.ESPERA_GEMINI = 0
try:
    check(_ia._gerar_json("x") == {"ok": 1} and chamadas == ["gemini"] * 3 + ["gpt"],
          f"tenta o Gemini 3x e passa pro GPT ({chamadas})")
    chamadas.clear()
    def _web_falha(prompt, imagens=None, json_saida=True, modelo_usado=None):
        chamadas.append("web"); raise RuntimeError("web fora do ar")
    gemini_web.configurado, gemini_web.gerar = (lambda: True), _web_falha
    check(_ia._gerar_json("x") == {"ok": 1} and chamadas == ["web"] + ["gemini"] * 3 + ["gpt"],
          f"web falha: cai pra chave de API e depois pro GPT ({chamadas})")
    gemini_web.configurado = lambda: False
    chamadas.clear()
    def _gem_dia(prompt, imagens=None, json_saida=True, modelo_usado=None):
        chamadas.append(modelo_usado); raise gemini_api.LimiteDoDia(gemini_api.MSG_LIMITE)
    gemini_api.gerar = _gem_dia
    _ia._gerar_json("x")
    check(chamadas == ["m1", "m2", "gpt"], f"cota do dia: tenta o outro modelo e vai pro GPT ({chamadas})")
    chamadas.clear()
    def _gem_503(prompt, imagens=None, json_saida=True, modelo_usado=None):
        chamadas.append(modelo_usado)
        if modelo_usado == "m1":
            raise gemini_api.Sobrecarregado("503")
        return '{"ok": 2}'
    gemini_api.gerar = _gem_503
    check(_ia._gerar_json("x") == {"ok": 2} and chamadas == ["m1", "m2"], "sobrecarregado: troca de modelo")
    gpt_api.configurado = lambda: False
    gemini_api.gerar = _gem_dia
    try:
        _ia._gerar_json("x"); check(False, "sem GPT devia parar")
    except ia_situacao.IaIndisponivel as e:
        check("limite" in str(e).lower(), "sem GPT: para no limite (e a fila retoma sozinha)")
    chamadas.clear()
    _mis_ger, _mis_mod = mistral_api.gerar, mistral_api.modelo
    def _mis_ok(prompt, imagens=None, json_saida=True):
        chamadas.append("mistral"); return '{"ok": 3}'
    mistral_api.gerar, mistral_api.modelo, mistral_api.configurado = _mis_ok, (lambda: "mistral-x"), (lambda: True)
    gpt_api.configurado = lambda: True
    check(_ia._gerar_json("x") == {"ok": 3} and chamadas == ["m1", "m2", "mistral"]
          and _ia.ultimo_uso()["motor"] == "Mistral AI", f"cota do dia do Gemini: vai pra Mistral antes do GPT ({chamadas})")
    chamadas.clear()
    def _mis_lim(prompt, imagens=None, json_saida=True):
        chamadas.append("mistral"); raise ia_situacao.IaIndisponivel(mistral_api.MSG_LIMITE)
    mistral_api.gerar = _mis_lim
    check(_ia._gerar_json("x") == {"ok": 1} and chamadas[-2:] == ["mistral", "gpt"], "Mistral no limite: vai pro GPT")
    gpt_api.configurado = lambda: False
    try:
        _ia._gerar_json("x"); check(False, "sem reserva devia parar")
    except ia_situacao.IaIndisponivel as e:
        check("limite" in str(e).lower(), "Gemini e Mistral no limite: fila para e retoma")
    mistral_api.gerar, mistral_api.modelo = _mis_ger, _mis_mod
finally:
    mistral_api.configurado = _mis_conf
    (gemini_api.gerar, gpt_api.gerar, gemini_api.configurado, gpt_api.configurado, _ia.ESPERA_GEMINI,
     gemini_api.modelos, gemini_web.configurado, gemini_web.gerar) = _orig

print("páginas com os balões numerados")
_tmpp = tempfile.mkdtemp()
try:
    Qp = np.full((7000, 900, 3), 255, np.uint8)
    blp = [[100, 2500, 400, 2700, False], [100, 5000, 400, 5100, False]]
    pags = deteccao.paginas_contexto(Qp, blp, _tmpp, altura=2600)
    alturas = [cv2.imread(p).shape[0] for p in pags]
    check(len(pags) >= 2 and all(cv2.imread(p).shape[1] == 560 for p in pags), f"{len(pags)} páginas de 560px")
finally:
    shutil.rmtree(_tmpp, ignore_errors=True)

print("exemplos parecidos e botão do Claude")
from traducao import exemplos_br
_base = [{"en": "YOU BASTARD!", "pt": "SEU DESGRAÇADO!", "obra": "A"},
         {"en": "YOUNG MASTER, ARE YOU HURT?", "pt": "JOVEM MESTRE, O SENHOR SE FERIU?", "obra": "A"},
         {"en": "THE WEATHER IS NICE TODAY.", "pt": "O DIA TÁ BONITO HOJE.", "obra": "B"},
         {"en": "I WILL USE THE HEAVENLY DEMON DIVINE ART.", "pt": "VOU USAR A ARTE DIVINA DO DEMÔNIO CELESTIAL.", "obra": "B"}]
_ach = exemplos_br.buscar(["YOU BASTARDS!!", "YOUNG MASTER! ARE YOU OKAY?"], base=_base)
check([e["en"] for e in _ach][:2] == ["YOU BASTARD!", "YOUNG MASTER, ARE YOU HURT?"] and
      all(e["en"] != "THE WEATHER IS NICE TODAY." for e in _ach), "busca as frases parecidas (e não as outras)")
_ach = exemplos_br.buscar(["HE MASTERED THE DIVINE ART OF THE HEAVENLY DEMON."], base=_base)
check(any("DEMÔNIO CELESTIAL" in e["pt"] for e in _ach), "termo raro puxa o exemplo com o termo da scan")
_ach = exemplos_br.buscar(["YOU BASTARD!"], base=_base, proprios=[{"en": "YOU BASTARD!", "pt": "SEU MALDITO!"}], obra="X")
check(_ach[0]["pt"] == "SEU MALDITO!", "exemplo da própria obra tem prioridade")
_arq_motor = _ia.ARQ_MOTOR
_ia.ARQ_MOTOR = os.path.join(tempfile.mkdtemp(), "motor.json")
try:
    check(_ia.motor_escolhido() == "auto", "padrão: Gemini")
    _ia.escolher_motor("claude")
    check(_ia.motor() == "claude", "botão: manda pro Claude")
    _ia.escolher_motor("auto")
    check(_ia.motor_escolhido() == "auto", "botão: volta pro Gemini")
finally:
    _ia.ARQ_MOTOR = _arq_motor

print("marca d'água e créditos")
from traducao import creditos
_tmpc = tempfile.mkdtemp()
try:
    cam = os.path.join(_tmpc, "c.cbz")
    with zipfile.ZipFile(cam, "w") as z:
        for i in range(3):
            z.writestr(f"{i+1:03d}.jpg", cv2.imencode(".jpg", np.full((800, 700, 3), 200, np.uint8))[1].tobytes())
        z.writestr("ComicInfo.xml", "<x/>")
    inf = {"motor": "Google Gemini", "modelo": "gemini-x", "metodo": "ocr+paginas", "data": "2026-12-11T03:30:00+00:00"}
    check(creditos.marcar_cbz(cam, inf), "marca um cbz existente")
    with zipfile.ZipFile(cam) as z:
        nomes = sorted(z.namelist())
        p1 = cv2.imdecode(np.frombuffer(z.read("001.jpg"), np.uint8), 1)
    imgs_c = [n for n in nomes if n.endswith(".jpg")]
    check(imgs_c[-1] == creditos.NOME_CREDITOS and "ComicInfo.xml" in nomes and len(nomes) == 5,
          f"página de créditos no fim ({nomes})")
    check(p1[-15:, -60:].mean() < 190 and p1[:200].mean() > 195, "marca só no rodapé da 1ª página")
    check(not creditos.marcar_cbz(cam, inf), "não marca duas vezes")
    check(creditos.info_por_data("2026-12-05T08:00:00+00:00")["metodo"] == "imagem"
          and creditos.info_por_data("2026-12-11T02:00:00+00:00")["motor"] == "Google Gemini",
          "deduz IA/método dos antigos pela data")
finally:
    shutil.rmtree(_tmpc, ignore_errors=True)

print("retomada automática depois do limite do Claude")
import asyncio, ia_situacao
from traducao import job, ia as ia_mod


async def _retomada():
    tmpj = tempfile.mkdtemp()
    arq_orig, retoma_orig, sonda_orig, rodar_orig = job.ARQ_PENDENTE, job.RETOMA_MIN, ia_mod.sondar_limite, job._rodar
    job.ARQ_PENDENTE = os.path.join(tmpj, "pendente.json")
    job.RETOMA_MIN = 0.001
    respostas = iter([False, False, True])
    ia_mod.sondar_limite = lambda: next(respostas)
    chamadas = []

    async def rodar_falso(sm, dd, ids):
        chamadas.append(ids)
        if len(chamadas) == 1:
            job.ESTADO["bloqueio"] = ia_situacao.MSG_LIMITE  # 1ª rodada bate no limite
    job._rodar = rodar_falso
    try:
        job.iniciar(None, lambda t: t, ids=[7])
        check(os.path.exists(job.ARQ_PENDENTE), "pendência gravada ao iniciar")
        for _ in range(200):
            await asyncio.sleep(0.05)
            if len(chamadas) >= 2 and not job.rodando():
                break
        check(chamadas == [[7], [7]], f"parou no limite e retomou sozinho quando liberou ({chamadas})")
        check(not os.path.exists(job.ARQ_PENDENTE), "pendência apagada ao terminar normal")
        job._gravar_pendente([9], "rodando")  # simula reload do servidor no meio
        check(job.retomar_pendente(None, lambda t: t), "startup acha a pendência")
        job._espera.cancel()
    finally:
        job.ARQ_PENDENTE, job.RETOMA_MIN, ia_mod.sondar_limite, job._rodar = arq_orig, retoma_orig, sonda_orig, rodar_orig
        shutil.rmtree(tmpj, ignore_errors=True)

asyncio.run(_retomada())

print()
if falhas:
    print(f"{len(falhas)} FALHA(S)")
    sys.exit(1)
print("tudo certo")
