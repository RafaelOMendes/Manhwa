# -*- coding: utf-8 -*-
"""Tradução das falas com o Claude Code CLI local (`claude -p`), lendo as folhas
de leitura (recortes numerados dos balões). Mesmo esquema do `ia_situacao.py`:
assinatura do usuário, pasta temporária, sem MCP, sem sessão gravada."""
import json
import os
import subprocess
from typing import List, Optional

import ia_situacao

SCHEMA = {
    "type": "object",
    "properties": {
        "itens": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "texto": {"type": "string"},
                "estilo": {"type": "string", "enum": ["n", "s", "g", "x"]},
            },
            "required": ["id", "texto", "estilo"], "additionalProperties": False}},
        "glossario": {"type": "array", "items": {
            "type": "object",
            "properties": {"en": {"type": "string"}, "pt": {"type": "string"}},
            "required": ["en", "pt"], "additionalProperties": False}},
        "resumo": {"type": "string"},
    },
    "required": ["itens", "glossario", "resumo"],
    "additionalProperties": False,
}

PROMPT = """Você é tradutor de manhwa (scanlation) do inglês para o português do Brasil.

Obra: {titulo}
Capítulo: {capitulo}
{contexto}
Leia com a ferramenta Read TODAS estas imagens, na ordem (são recortes numerados — número vermelho no canto — dos balões do capítulo, na ordem de leitura):
{folhas}

Para CADA número que aparece nas imagens devolva um item em "itens":
- "texto": a fala traduzida para português do Brasil natural, como uma scan brasileira faria — com sentido, gírias leves quando couber, sem tradução literal. Use MAIÚSCULAS (como o original). Mantenha reticências, "?!" e gagueira ("E-ESPERA"). Onomatopeias em inglês dentro de balão viram as brasileiras (ex.: "UGH" → "ARGH").
- "estilo": "n" fala normal; "s" grito/fala em negrito-itálico; "g" grito ENORME (letras gigantes) ou fala gaguejada/desesperada; "x" NÃO é texto a traduzir (recorte que não é texto, letras coreanas, marca d'água, créditos da scan, propaganda, só pontuação tipo "......" → nesse caso repita a pontuação em "texto" e use "n").
Use o recorte vizinho para entender quem fala. Nomes próprios: mantenha a grafia do inglês, a não ser que o glossário diga outra coisa. Técnicas e títulos: traduza com o termo que as scans brasileiras usam (pesquise na internet se não souber).
Em "glossario" liste nomes/termos importantes deste capítulo (en → pt) para manter nos próximos.
Em "resumo" escreva 2 ou 3 frases sobre o que aconteceu no capítulo (servirá de contexto pro próximo)."""


def traduzir(titulo: str, capitulo: str, folhas: List[str], glossario: dict, resumo_anterior: str,
             pasta: str) -> dict:
    cmd = ia_situacao._cli()
    if not cmd:
        raise ia_situacao.IaIndisponivel("Claude Code CLI não encontrado (defina CLAUDE_CLI_PATH).")
    contexto = ""
    if resumo_anterior:
        contexto += f"Resumo do capítulo anterior: {resumo_anterior}\n"
    if glossario:
        g = "; ".join(f"{k} → {v}" for k, v in list(glossario.items())[:80])
        contexto += f"Glossário já usado nesta obra (siga): {g}\n"
    prompt = PROMPT.format(titulo=titulo, capitulo=capitulo, contexto=contexto,
                           folhas="\n".join(f"- {os.path.abspath(f)}" for f in folhas))
    args = [*cmd, "-p", prompt, "--output-format", "json", "--json-schema", json.dumps(SCHEMA),
            "--allowedTools", "Read,WebSearch,WebFetch",
            "--disallowedTools", "Bash,Edit,Write,NotebookEdit,Glob,Grep,Task",
            "--strict-mcp-config", "--no-session-persistence"]
    return _rodar(args, pasta)


def _rodar(args: list, pasta: str, entrada: str = None) -> dict:
    """Roda o `claude -p` e devolve o structured_output. `entrada` = prompt pelo stdin
    (a linha de comando do Windows não passa de ~32 mil caracteres)."""
    modelo = os.environ.get("TRADUCAO_IA_MODEL")
    if modelo:
        args = args + ["--model", modelo]
    timeout = int(os.environ.get("TRADUCAO_IA_TIMEOUT", "1500"))
    try:
        extra = {"input": entrada} if entrada is not None else {"stdin": subprocess.DEVNULL}
        proc = subprocess.run(args, cwd=pasta, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, **extra)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"A IA passou de {timeout}s traduzindo.")
    if proc.returncode != 0 and not proc.stdout.strip():
        raise ia_situacao._erro_geral(proc.stderr) or RuntimeError(
            f"Claude Code saiu com código {proc.returncode}: {proc.stderr.strip()[:300]}")
    dados = json.loads(proc.stdout)
    if isinstance(dados, list):
        dados = next((e for e in reversed(dados) if isinstance(e, dict) and e.get("type") == "result"), {})
    if dados.get("is_error"):
        texto = str(dados.get("result") or dados.get("subtype"))
        raise ia_situacao._erro_geral(texto) or RuntimeError(f"Claude Code devolveu erro: {texto[:300]}")
    usados = list((dados.get("modelUsage") or {}).keys())
    _uso.info = {"motor": "Anthropic Claude",
                 "modelo": os.environ.get("TRADUCAO_IA_MODEL") or (usados[0] if usados else "claude")}
    out = dados.get("structured_output")
    if not isinstance(out, dict):
        texto = (dados.get("result") or "").strip()
        ini, fim = texto.find("{"), texto.rfind("}")
        if ini < 0 or fim <= ini:
            raise RuntimeError(f"Resposta sem JSON: {texto[:200]!r}")
        out = json.loads(texto[ini:fim + 1])
    return out


ARQ_MOTOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "motor.json")


def motor_escolhido() -> str:
    """Escolha do painel: "claude" (termina mais rápido, gasta o limite do Claude) ou "auto"
    (Gemini grátis, com as reservas). Guardada em traducao/motor.json."""
    try:
        with open(ARQ_MOTOR, encoding="utf-8") as f:
            return json.load(f).get("motor", "auto")
    except (OSError, ValueError):
        return "auto"


def escolher_motor(m: str) -> str:
    m = "claude" if m == "claude" else "auto"
    with open(ARQ_MOTOR, "w", encoding="utf-8") as f:
        json.dump({"motor": m}, f)
    return m


def motor() -> str:
    """Quem traduz: "api" (Gemini web com a assinatura, depois Gemini grátis — padrão quando há
    GEMINI_WEB_COOKIE_HEADER/GEMINI_1PSID ou GEMINI_API_KEY) ou "claude". TRADUCAO_IA=claude força o Claude."""
    from . import gemini_api, gemini_web
    forcado = os.environ.get("TRADUCAO_IA", "").lower()
    if forcado == "claude" or motor_escolhido() == "claude":
        return "claude"
    return "api" if (gemini_web.configurado() or gemini_api.configurado()) else "claude"


import threading as _threading
_uso = _threading.local()  # qual IA/modelo respondeu o último pedido desta thread (vai pros créditos)


def ultimo_uso() -> dict:
    return dict(getattr(_uso, "info", None) or {})


TENTATIVAS_GEMINI = int(os.environ.get("TRADUCAO_GEMINI_TENTATIVAS", "3"))
ESPERA_GEMINI = float(os.environ.get("TRADUCAO_GEMINI_ESPERA", "60"))


def _gerar_json(prompt: str, imagens: Optional[List[str]] = None, validar=None) -> dict:
    """Gemini web (a assinatura, limites grandes), depois Gemini grátis (sempre o melhor modelo
    da conta — nunca troca por um pior): 3 tentativas, uma por minuto. Se não der, a fila para
    e retoma sozinha (testa de 15 em 15 min)."""
    import time
    from . import gemini_api, gemini_web
    erro = None
    if gemini_web.configurado():
        for tentativa in range(1, TENTATIVAS_WEB + 1):  # resposta com defeito (JSON quebrado) é comum: tenta de novo
            try:
                out = gemini_web.extrair_json(gemini_web.gerar(prompt, imagens))
                _uso.info = {"motor": "Google Gemini (web)", "modelo": gemini_web.ultimo_modelo() or "gemini"}
                return validar(out) if validar else out
            except gemini_web.LimiteDoDia as exc:
                erro = exc
                print(f"🔁 Gemini web bateu o limite ({str(exc)[:120]}): usando a chave de API.")
                break
            except Exception as exc:
                erro = exc
                fim = tentativa == TENTATIVAS_WEB
                print(f"⚠️ Gemini web falhou ({str(exc)[:150]}); "
                      + ("tentando pela API." if fim else f"tentando de novo ({tentativa + 1}/{TENTATIVAS_WEB})."))
                if not fim:
                    time.sleep(ESPERA_WEB)
    if gemini_api.configurado():
        try:
            fila = gemini_api.modelos()
        except ia_situacao.IaIndisponivel:
            raise
        except Exception as exc:
            fila, erro = [], exc
        i, tentativas = 0, 0
        while fila and tentativas < TENTATIVAS_GEMINI:
            m = fila[i % len(fila)]
            try:
                out = gemini_api.extrair_json(gemini_api.gerar(prompt, imagens, modelo_usado=m))
                _uso.info = {"motor": "Google Gemini", "modelo": m}
                return validar(out) if validar else out
            except gemini_api.LimiteDoDia as exc:  # cota do dia deste modelo: tira da fila
                erro = exc
                fila.remove(m)
                continue
            except ia_situacao.IaIndisponivel:  # chave inválida
                raise
            except gemini_api.Sobrecarregado as exc:
                erro, i = exc, i + 1
            except Exception as exc:
                erro = exc
            tentativas += 1
            if tentativas < TENTATIVAS_GEMINI and fila:
                time.sleep(ESPERA_GEMINI)
    if isinstance(erro, ia_situacao.IaIndisponivel) or isinstance(erro, gemini_api.Sobrecarregado) \
            or "limite" in str(erro).lower():
        # sem reserva: a fila para e retoma sozinha (testa de 15 em 15 min)
        raise erro if isinstance(erro, ia_situacao.IaIndisponivel) else ia_situacao.IaIndisponivel(gemini_api.MSG_LIMITE)
    raise erro


TENTATIVAS_WEB = int(os.environ.get("TRADUCAO_GEMINI_WEB_TENTATIVAS", "3"))
ESPERA_WEB = 10
_GUIA = None
# exemplos sob medida pra cada lote (traducao/exemplos_br.py); 0 = volta ao guia fixo inteiro
BUSCA_EXEMPLOS = os.environ.get("TRADUCAO_BUSCA_EXEMPLOS", "1") != "0"
GUIA_FIXO = int(os.environ.get("TRADUCAO_GUIA_FIXO", "12"))


def guia_estilo() -> List[dict]:
    """Pares inglês → scan BR de obras de referência (Nano Machine, Myst Might Mayhem,
    Infinite Mage), gerados uma vez por `traducao/guia_estilo.json`."""
    global _GUIA
    if _GUIA is None:
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guia_estilo.json"),
                      encoding="utf-8") as f:
                _GUIA = json.load(f).get("pares", [])
        except (OSError, ValueError):
            _GUIA = []
    return _GUIA


_ITEM = SCHEMA["properties"]["itens"]["items"]
SCHEMA_LOTE = {
    "type": "object",
    "properties": {
        "capitulos": {"type": "array", "items": {
            "type": "object",
            "properties": {"capitulo": {"type": "string"}, "itens": {"type": "array", "items": _ITEM}},
            "required": ["capitulo", "itens"], "additionalProperties": False}},
        "glossario": SCHEMA["properties"]["glossario"],
        "resumo": {"type": "string"},
        "sinopse": {"type": "string"},
        "personagens": {"type": "array", "items": {
            "type": "object",
            "properties": {"nome": {"type": "string"}, "genero": {"type": "string"},
                           "quem": {"type": "string"}, "fala": {"type": "string"}},
            "required": ["nome", "genero", "quem", "fala"], "additionalProperties": False}},
    },
    "required": ["capitulos", "glossario", "resumo", "sinopse", "personagens"],
    "additionalProperties": False,
}

# Ajustado comparando com capítulos que as scans BR (Verdinha etc.) traduziram:
# ver docstring de traducao/referencia.py.
PROMPT_LOTE = """Você é tradutor de uma scan brasileira de manhwa. Traduza do inglês para o português do Brasil do jeito que as scans brasileiras (ex.: Verdinha) traduzem — o leitor tem que achar que foi a scan BR que traduziu.

Obra: {titulo}
{contexto}{exemplos}
Abaixo estão as falas em inglês de {n} capítulo(s) seguidos, na ordem de leitura, já lidas por OCR.
Formato de cada linha: #id [marcas] texto
- O OCR erra letras às vezes ("DROPPE" = DROPPED, "FINITELY" = DEFINITELY): corrija pelo sentido.
- [escuro] = balão/caixa escura (narração, sistema, pensamento). [grande] = letra bem maior que a normal (grito). [enorme] = gigante.
- [narração] = caixa/legenda do narrador; [sistema] = janela de jogo/status (tom de sistema, termos de RPG); [cenário] = placa, livro, tela; [sfx] = efeito sonoro desenhado na arte.
- [IMAGEM] = o OCR não leu direito: LEIA o recorte com esse número nas imagens indicadas (ferramenta Read) e traduza o que está lá. O texto ao lado é só o palpite do OCR.
{folhas}
{falas}

COMO A SCAN BR TRADUZ (siga à risca; se houver exemplos da scan acima, o jeito deles manda):
1. Natural antes de tudo: escreva como um brasileiro diria naquela cena, não palavra por palavra. Pode reorganizar, juntar ou enxugar a frase quando o literal soar estranho, sem inventar informação. O QUANTO reorganizar segue os exemplos da scan (tem scan mais livre, tem scan mais fiel ao texto). Fuja do "traduzês": "DEVIDO À", "PROPRIETÁRIO", "EM MENTE", "SOB ATAQUE", "DE ACORDO COM", "UMA SIMPLES".
   Ex.: "I CAN'T BELIEVE YOU'D DO SOMETHING LIKE THAT TO ME." → "NÃO ACREDITO QUE VOCÊ FEZ ISSO COMIGO."
   Ex.: "IT SEEMS THAT YOUR SKILLS HAVE GROWN CONSIDERABLY." → "VOCÊ FICOU BEM MAIS FORTE, HEIN."
   Ex.: "WHY THE HELL SHOULD I TELL YOU, BASTARD?" → "NÃO É DA SUA CONTA, DESGRAÇADO."
2. Registro: o mesmo dos exemplos da scan. Sem exemplos: fala do dia a dia usa "TÁ", "TÔ", "PRA", "A GENTE" com naturalidade; nobre, velho, mestre ou narração falam português mais formal (com ênclise: "MATÁ-LO", "CONCENTREM-SE"). Nada de gíria forçada ("ROLANDO", "MANO", "VÉI").
3. Palavrão em inglês fica mais leve e brasileiro: "FUCK/SHIT" → "DROGA"/"MERDA"; "SON OF A BITCH"/"BASTARD" → "DESGRAÇADO"/"MALDITO"/"MISERÁVEL"; "FUCKER" → "ESSE CARA"/"DESGRAÇADO". Insulto vira insulto brasileiro natural ("SEU VERME", "SEUS VAGABUNDOS").
4. Nomes coreanos: sem hífen, sílabas juntas: "JIN TAE-KYUNG" → "JIN TAEKYUNG", "CHEONG PUNG" → "CHEONGPUNG", "KIM DO-JIN" → "KIM DOJIN". Nomes ocidentais em latim/grego podem ganhar a forma em português quando existe (PONTIANUS → PONCIANO).
5. Termos de fantasia/murim com o termo consagrado nas scans BR: PATRIARCH/MATRIARCH → "CHEFE (DA FAMÍLIA)"; ARCHDEMON → "GRANDE DEMÔNIO"; MURIM (o mundo) → "MURIM" ou "MUNDO MARCIAL", MURIM (pessoa) → "ARTISTA MARCIAL"; SECT → "SEITA"; ELDER → "ANCIÃO"; QI → "QI"/"ENERGIA"; MANA → "MANA"; SWORDSMANSHIP → "ESGRIMA"; "SEVEN STARS" → "SÉTIMA ESTRELA"; DIVINE PHYSICIAN → "MÉDICO DIVINO"; YOUNG MASTER → "JOVEM MESTRE"; HEAVENLY DEMON → "DEMÔNIO CELESTIAL". Mesmo termo sempre do mesmo jeito.
6. Onomatopeia e interjeição no padrão coreano romanizado das scans BR, não no inglês: "URK"/"UGH" → "KUGH"/"KEUK"; "GWAHHH"/"AAARGH" → "KEUUGH"/"KUAAAH"; "KYAHH" → "KYAAAK"; "TCH" → "TSK"; "HMM" → "HM..."; "AAH" → "AH..."; "HUH?" → "HÃ?"/"HEIN?"; "EH?" → "É?"/"HÃ?". Risada "HAHAHA"/"KEKEKE" mantém.
7. Tudo em MAIÚSCULAS. Mantenha reticências, "!!", "?!", "...!" e gagueira ("E-ESPERA", "I-ISSO...!"). Corte no meio da frase continua cortado ("SHE'S MUCH PRETTIE-!" → "ELA É MUITO MAIS BONI-!").
8. O inglês já é tradução do coreano: palavra que parece romanização errada vira a certa ("RICH" monstro → "LICH"). O nome da própria obra fica como é conhecido no Brasil (ex.: MURIM LOGIN → LOGANDO NO MURIM).
9. Uma fala pode estar quebrada em dois #id seguidos (o mesmo balão): traduza cada pedaço de forma que juntos façam sentido e soem naturais.
10. CONTEXTO MANDA: leia a história, os personagens e o fim do capítulo anterior antes de começar. Concordância pelo gênero do personagem (OBRIGADO/OBRIGADA, CANSADO/CANSADA, ELE/ELA), tratamento coerente com a relação (quem chama quem de SENHOR, MESTRE, VOCÊ), cada personagem com o jeito de falar dele, nomes e termos EXATAMENTE como no glossário. Frase ambígua: escolha o sentido que bate com a cena e com a história.
11. Antes de responder, releia o capítulo inteiro em português como um leitor brasileiro: tem que fazer sentido do começo ao fim, sem frase truncada, sem "traduzês" e sem inglês sobrando.

Para CADA #id de cada capítulo devolva um item em "itens" (dentro do capítulo certo, "capitulo" = o número do cabeçalho):
- "texto": a fala traduzida.
- "estilo": "n" fala normal; "s" grito/fala exaltada; "g" grito ENORME ou fala desesperada; "x" NÃO é texto a traduzir (não é texto, créditos da scan inglesa, propaganda, marca d'água, lixo do OCR sem sentido). Só pontuação ("......") → repita em "texto" com "n".
Em "glossario" liste nomes/termos importantes (en → pt) para manter nos próximos capítulos (inclua os que você adaptou pelas regras 4 e 5).
Em "resumo" escreva 3 a 5 frases sobre o que aconteceu NESTES capítulos (servirá de contexto pros próximos).
Em "sinopse" reescreva a HISTÓRIA ATÉ AQUI (6 a 12 frases): a de cima mais o que aconteceu nestes capítulos, sem perder os fatos importantes antigos.
Em "personagens" liste só personagens NOVOS ou com informação nova (nome como você escreveu, "genero" "m"/"f", "quem" é, como "fala"/trata os outros); [] se nada mudou."""


TIPOS = {"narracao": "narração", "sistema": "sistema", "cenario": "cenário", "sfx": "sfx"}


def _marcas(f: dict, base) -> str:
    m = []
    if f.get("tipo") in TIPOS:
        m.append(TIPOS[f["tipo"]])
    if f.get("escuro"):
        m.append("escuro")
    if base and f.get("alt"):
        r = f["alt"] / base
        if r >= 2.0:
            m.append("enorme")
        elif r >= 1.4:
            m.append("grande")
    if f.get("duvida"):
        m.append("IMAGEM")
    return f"[{', '.join(m)}] " if m else ""


def traduzir_lote(titulo: str, capitulos: List[dict], glossario: dict, resumo_anterior: str, pasta: str,
                  exemplos: List[dict] = None, contexto_obra: str = None) -> dict:
    """capitulos = [{"num": "12", "falas": [ocr.ler_blocos...], "base": altura típica, "folhas": [png]}].
    Uma chamada só pra todos, com o contexto (resumo + glossário) passado adiante."""
    gemini = motor() == "api"  # Gemini/GPT: as imagens vão junto no pedido
    cmd = None if gemini else ia_situacao._cli()
    if not gemini and not cmd:
        raise ia_situacao.IaIndisponivel("Claude Code CLI não encontrado (defina CLAUDE_CLI_PATH).")
    contexto = contexto_obra or ""  # memoria.contexto: ficha + personagens + glossário do lote + fim do anterior
    if contexto_obra is None and resumo_anterior:
        contexto += f"História até aqui: {resumo_anterior}\n"
    if contexto_obra is None and glossario:
        g = "; ".join(f"{k} → {v}" for k, v in list(glossario.items())[:120])
        contexto += f"Glossário já usado nesta obra (siga): {g}\n"
    blocos_txt, folhas = [], []
    for c in capitulos:
        blocos_txt.append(f"\n=== CAPÍTULO {c['num']} ===")
        for f in c["falas"]:
            blocos_txt.append(f"#{f['id']} {_marcas(f, c.get('base'))}{f['en']}")
        folhas += [(c["num"], p) for p in c.get("folhas") or []]
    paginas = [(c["num"], p) for c in capitulos for p in c.get("paginas") or []]
    folhas_txt = ""
    if folhas and gemini:
        folhas = folhas[:40]  # recortes de dúvida vão junto no pedido
        folhas_txt = "Imagens dos recortes [IMAGEM] anexadas a esta mensagem, nesta ordem (número vermelho = #id):\n" + \
            "\n".join(f"- imagem {i}: capítulo {n}" for i, (n, _) in enumerate(folhas, 1))
    elif folhas:
        folhas_txt = "Imagens dos recortes [IMAGEM] (número vermelho = #id):\n" + "\n".join(
            f"- capítulo {n}: {os.path.abspath(p)}" for n, p in folhas)
    if paginas:
        if gemini:
            inicio, linhas = len(folhas) + 1, []
            for c in capitulos:
                n = len(c.get("paginas") or [])
                if n:
                    linhas.append(f"- capítulo {c['num']}: imagens {inicio} a {inicio + n - 1}")
                    inicio += n
            onde = "anexadas (depois das imagens de recorte), em ordem de leitura:\n" + "\n".join(linhas)
        else:
            onde = "(ferramenta Read), em ordem de leitura:\n" + "\n".join(
                f"- capítulo {n}: {os.path.abspath(p)}" for n, p in paginas)
        folhas_txt += ("\n\nPÁGINAS DO CAPÍTULO " + onde + "\nCada balão está marcado com um retângulo vermelho e o "
                       "seu #id. OLHE A CENA antes de traduzir cada fala: quem fala com quem (gênero: OBRIGADO/OBRIGADA, "
                       "ELE/ELA; tratamento: VOCÊ/SENHOR/MESTRE), a emoção e a ação do quadro, se é pensamento, narração "
                       "ou fala, e o que está acontecendo — use isso pra escolher o sentido certo de frase ambígua e o tom.")
    guia = guia_estilo()
    proprios, parecidos = list(exemplos or []), []
    if BUSCA_EXEMPLOS:
        # exemplos sob medida: frases das scans BR parecidas com as falas deste lote (e com os mesmos
        # termos raros); os da própria obra têm prioridade. O guia fixo vira só uma amostra de tom.
        from . import exemplos_br
        achados = exemplos_br.buscar([f["en"] for c in capitulos for f in c["falas"]],
                                     proprios=exemplos, obra=titulo)
        vistos = {e["en"] for e in achados}
        proprios = [e for e in achados if e["obra"] == titulo] + \
            [e for e in (exemplos or [])[:GUIA_FIXO] if e["en"] not in vistos]
        parecidos = [e for e in achados if e["obra"] != titulo]
        guia = [e for e in guia[:GUIA_FIXO] if e["en"] not in vistos]
    if guia:
        contexto += ("Referência geral de estilo — como scans BR traduziram outras obras parecidas "
                     "(inglês → scan BR); siga esse tom e naturalidade:\n"
                     + "\n".join(f"- {e['en']} → {e['pt']}" for e in guia) + "\n")
    if parecidos:
        contexto += ("Frases PARECIDAS com as deste lote e como scans BR as traduziram (inglês → scan BR "
                     "[obra]) — use como modelo de construção, vocabulário e termos (ex.: tratamentos, "
                     "xingamentos, técnicas), adaptando ao contexto desta cena:\n"
                     + "\n".join(f"- {e['en']} → {e['pt']} [{e['obra']}]" for e in parecidos) + "\n")
    exemplos_txt = ""
    if proprios:
        exemplos_txt = ("\nExemplos de como a scan BR desta obra traduziu (inglês → tradução da scan); "
                        "copie o estilo, os nomes e os termos:\n"
                        + "\n".join(f"- {e['en']} → {e['pt']}" for e in proprios) + "\n")
    prompt = PROMPT_LOTE.format(titulo=titulo, contexto=contexto, exemplos=exemplos_txt, n=len(capitulos),
                                folhas=folhas_txt, falas="\n".join(blocos_txt))
    if gemini:
        prompt = prompt.replace("(ferramenta Read)", "(imagens anexadas)") + PROMPT_JSON
        imagens = [os.path.abspath(p) for _, p in folhas] + [os.path.abspath(p) for _, p in paginas]
        out = _gerar_json(prompt, imagens, _validar_lote)
        uso = ultimo_uso()
        metodo = "ocr+paginas" if paginas else "ocr"
        from . import revisao  # segunda passada: o revisor procura erros e corrige só o que precisa
        if revisao.disponivel():
            out, correcoes = revisao.revisar_traducao(titulo, capitulos, out, contexto, exemplos_txt, folhas_txt,
                                                      imagens, glossario)
            out["_revisao"] = correcoes
            metodo += "+revisao"
            print(f"🔎 revisão: {len(correcoes)} fala(s) corrigida(s); qualidade "
                  f"{ {k: v['nota'] for k, v in (out.get('_qualidade') or {}).items()} }")
        out["_ia"] = dict(uso, metodo=metodo)
        return out
    ferramentas = "Read" if folhas else ""
    args = [*cmd, "-p", "--output-format", "json", "--json-schema", json.dumps(SCHEMA_LOTE),
            "--disallowedTools", "Bash,Edit,Write,NotebookEdit,Glob,Grep,Task,WebSearch,WebFetch",
            "--strict-mcp-config", "--no-session-persistence"]
    if ferramentas:
        args += ["--allowedTools", ferramentas]
    out = _rodar(args, pasta, entrada=prompt)
    out["_ia"] = dict(ultimo_uso(), metodo="ocr+paginas" if paginas else "ocr")
    return out


PROMPT_JSON = """

RESPONDA SÓ COM UM JSON (sem texto antes ou depois, sem markdown), exatamente neste formato:
{"capitulos": [{"capitulo": "12", "itens": [{"id": 0, "texto": "...", "estilo": "n"}]}],
 "glossario": [{"en": "...", "pt": "..."}], "resumo": "...", "sinopse": "...",
 "personagens": [{"nome": "...", "genero": "m", "quem": "...", "fala": "..."}]}"""


def _validar_lote(out: dict) -> dict:
    caps = []
    lista = out.get("capitulos") or []
    if isinstance(lista, dict):
        lista = [lista]
    for c in lista:
        if not isinstance(c, dict):
            continue
        itens = []
        for it in c.get("itens") or []:
            if not isinstance(it, dict):
                continue
            try:
                itens.append({"id": int(it["id"]), "texto": str(it.get("texto") or ""),
                              "estilo": it.get("estilo") if it.get("estilo") in ("n", "s", "g", "x") else "n"})
            except (KeyError, TypeError, ValueError):
                continue
        caps.append({"capitulo": str(c.get("capitulo")), "itens": itens})
    glos = [{"en": str(g.get("en", "")), "pt": str(g.get("pt", ""))} for g in out.get("glossario") or []
            if isinstance(g, dict)]
    pers = [{k: str(p.get(k) or "") for k in ("nome", "genero", "quem", "fala")}
            for p in out.get("personagens") or [] if isinstance(p, dict) and p.get("nome")]
    return {"capitulos": caps, "glossario": glos, "resumo": str(out.get("resumo") or ""),
            "sinopse": str(out.get("sinopse") or ""), "personagens": pers}


SCHEMA_SLUG = {
    "type": "object",
    "properties": {"nome_ingles": {"type": "string"}, "slug": {"type": "string"}},
    "required": ["nome_ingles", "slug"], "additionalProperties": False,
}

PROMPT_SLUG = """Preciso achar a obra (manhwa) "{titulo}" no site da Asura Scans (asurascans.com).
O título pode estar em português, em inglês, ou como "Nome em português - Nome em inglês".
Resultados da busca do site (slug = nome):
{candidatos}

Responda:
- "nome_ingles": o nome oficial em inglês da obra (pesquise na internet se precisar).
- "slug": o slug da lista acima que é EXATAMENTE essa obra, ou "" se nenhum for."""


def escolher_slug(titulo: str, candidatos: list) -> dict:
    if motor() == "api":
        lista = "\n".join(f"- {c['slug']} = {c['nome']}" for c in candidatos[:40]) or "(nenhum)"
        out = _gerar_json(PROMPT_SLUG.format(titulo=titulo, candidatos=lista).replace(
            " (pesquise na internet se precisar)", "") + '\n\nResponda só com o JSON: {"nome_ingles": "...", "slug": "..."}')
        return {"nome_ingles": str(out.get("nome_ingles") or ""), "slug": str(out.get("slug") or "")}
    cmd = ia_situacao._cli()
    if not cmd:
        raise ia_situacao.IaIndisponivel("Claude Code CLI não encontrado (defina CLAUDE_CLI_PATH).")
    lista = "\n".join(f"- {c['slug']} = {c['nome']}" for c in candidatos[:40]) or "(nenhum)"
    import tempfile
    args = [*cmd, "-p", PROMPT_SLUG.format(titulo=titulo, candidatos=lista), "--output-format", "json",
            "--json-schema", json.dumps(SCHEMA_SLUG), "--allowedTools", "WebSearch,WebFetch",
            "--disallowedTools", "Bash,Edit,Write,NotebookEdit,Read,Glob,Grep,Task",
            "--strict-mcp-config", "--no-session-persistence"]
    with tempfile.TemporaryDirectory(prefix="manhwa_slug_") as pasta:
        try:
            proc = subprocess.run(args, cwd=pasta, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=300, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            raise RuntimeError("A IA passou de 300s procurando a obra.")
    if proc.returncode != 0 and not proc.stdout.strip():
        raise ia_situacao._erro_geral(proc.stderr) or RuntimeError(proc.stderr.strip()[:300])
    dados = json.loads(proc.stdout)
    if isinstance(dados, list):
        dados = next((e for e in reversed(dados) if isinstance(e, dict) and e.get("type") == "result"), {})
    if dados.get("is_error"):
        texto = str(dados.get("result") or dados.get("subtype"))
        raise ia_situacao._erro_geral(texto) or RuntimeError(texto[:300])
    out = dados.get("structured_output") or {}
    return {"nome_ingles": str(out.get("nome_ingles") or ""), "slug": str(out.get("slug") or "")}


def sondar_limite() -> Optional[bool]:
    """Chamada mínima ao `claude -p` pra saber se o limite de uso já liberou.
    True = respondeu; False = ainda no limite (ou deslogado); None = outro erro."""
    if motor() == "api":
        from . import gemini_api, gemini_web
        livre = None
        for m in (gemini_web, gemini_api):
            if not m.configurado():
                continue
            try:
                m.gerar("Responda só: OK", json_saida=False)
                return True
            except ia_situacao.IaIndisponivel:
                livre = False
            except Exception:
                pass
        return livre
    cmd = ia_situacao._cli()
    if not cmd:
        return None
    args = [*cmd, "-p", "Responda só: OK", "--output-format", "json", "--strict-mcp-config",
            "--no-session-persistence", "--disallowedTools",
            "Bash,Edit,Write,Read,NotebookEdit,Glob,Grep,Task,WebSearch,WebFetch"]
    try:
        proc = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=180, stdin=subprocess.DEVNULL)
    except Exception:
        return None
    texto = proc.stdout + "\n" + proc.stderr
    try:
        dados = json.loads(proc.stdout)
        if isinstance(dados, list):
            dados = next((e for e in reversed(dados) if isinstance(e, dict) and e.get("type") == "result"), {})
        if not dados.get("is_error"):
            return True
        texto = str(dados.get("result") or dados.get("subtype")) + "\n" + proc.stderr
    except Exception:
        pass
    return False if ia_situacao._erro_geral(texto) else None
