"""Mede um motor de tradução nos capítulos de teste (os 2 mais antigos extraídos de cada obra),
com chrF (n-gramas de 1 a 6 letras, beta=2) contra o texto da scan BR. Todos os motores usam o
mesmo prompt, o mesmo banco de exemplos (os outros capítulos extraídos) e as mesmas falas.
Uso (na pasta do projeto): backend/venv/Scripts/python avaliacao/medir.py <motor>
    motor = claude | gemini | ollama:<modelo>   (ex.: ollama:gemma4:26b)
Resultado por capítulo em avaliacao/resultados/<motor>/<obra>_<cap>.json (pula o que já foi medido)."""
import json, sys, re, os, glob, tempfile, time
from collections import Counter
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "backend"))
from dotenv import load_dotenv; load_dotenv(os.path.join(os.path.dirname(AQUI), "backend", ".env"))
from traducao import ia, ia_local, exemplos_br

OBRAS = {"nano": "Nano Machine", "myst": "Myst Might Mayhem", "mage": "Infinite Mage",
         "damn": "Damn Reincarnation", "absreg": "Absolute Regression",
         "mthua": "Return of the Mount Hua Sect", "zenite": "Childhood Friend of the Zenith",
         "duque": "The Regressed Son of a Duke is an Assassin", "estrelas": "Star Embracing Swordmaster",
         "eleceed": "Eleceed"}
PARES = os.path.join(AQUI, "pares")
REVISADOS = os.path.join(AQUI, "pares_revisados")  # revisar_pares.py: casamento conferido e OCR corrigido pela IA


def arq_pares(k, c):
    r = os.path.join(REVISADOS, f"{k}_{c:g}.json")
    if os.environ.get("BRUTOS") == "1":  # mesma base que as medições antigas (antes da revisão)
        return os.path.join(PARES, f"{k}_{c:g}.json")
    return r if os.path.exists(r) else os.path.join(PARES, f"{k}_{c:g}.json")


def limpo(p):  # par utilizável para medir (OCR das duas versões legível)
    en, pt = p["en"], p["pt"]
    if len(pt) < 6 or len(en) < 6:
        return False
    r = len(pt) / len(en)
    return 0.5 < r < 2.2 and len(re.findall(r"[A-ZÀ-Ú]{3,}", pt)) >= 2


def _norm(s):
    return re.sub(r"\s+", "", (s or "").upper())


def chrf(hip, ref, n=6, beta=2.0):
    h, r = _norm(hip), _norm(ref)
    if not h or not r:
        return 0.0
    ps, rs = [], []
    for k in range(1, n + 1):
        a = Counter(h[i:i + k] for i in range(len(h) - k + 1))
        b = Counter(r[i:i + k] for i in range(len(r) - k + 1))
        if not a or not b:
            continue
        comum = sum((a & b).values())
        ps.append(comum / sum(a.values())); rs.append(comum / sum(b.values()))
    if not ps:
        return 0.0
    p, rr = sum(ps) / len(ps), sum(rs) / len(rs)
    if p + rr == 0:
        return 0.0
    return 100 * (1 + beta ** 2) * p * rr / (beta ** 2 * p + rr)


FIM = re.compile(r"[.!?\u2026]['\")]*$")


def boa(x):  # par bom o bastante para virar exemplo
    en, pt = x["en"].strip(), x["pt"].strip()
    r = len(pt) / max(1, len(en))
    return bool(FIM.search(en) and FIM.search(pt) and 0.6 <= r <= 1.6 and 12 <= len(en) <= 160
                and not re.search(r"[a-z]", pt))


def conjunto():
    caps = {}
    for k in OBRAS:
        v = sorted(float(re.findall(r"_([\d.]+)\.json$", f)[0]) for f in glob.glob(os.path.join(PARES, f"{k}_*.json")))
        if len(v) >= 3:
            caps[k] = v
    teste = {k: v[:2] for k, v in caps.items()}
    banco = []
    for k, v in caps.items():
        vistos = set()
        for c in v[2:]:
            for x in json.load(open(arq_pares(k, c), encoding="utf-8")):
                if boa(x) and x["en"] not in vistos:
                    vistos.add(x["en"]); banco.append({"obra": OBRAS[k], **x})
    return caps, teste, banco


def preparar(motor):
    from traducao import revisao
    revisao.REVISAR = os.environ.get("REVISAO") == "1"  # padrão: mede a tradução crua de cada motor
    caps, teste, banco = conjunto()
    ia._GUIA = banco
    _teste = {(OBRAS[k], c) for k, cs in teste.items() for c in cs}
    exemplos_br._corpus = [p for p in exemplos_br.corpus()
                           if not p.get("revisado") and (p.get("obra"), p.get("cap")) not in _teste] + banco
    if motor == "claude":
        ia.motor = lambda: "claude"
    elif motor == "gemini" or motor.startswith("gemini:"):  # o motor da fila: Gemini web e, se falhar, a API grátis
        if ":" in motor:  # gemini:<modelo do site> (ex.: gemini:gemini-neon)
            os.environ["GEMINI_WEB_MODEL"] = motor.split(":", 1)[1]
        ia.motor = lambda: "api"
    elif motor.startswith("ollama:"):
        modelo = motor.split(":", 1)[1]

        def _gerar_local(prompt, imagens=None, validar=None):
            import urllib.request
            corpo = {"model": modelo, "messages": [{"role": "user", "content": prompt}], "stream": False,
                     "think": False, "format": ia.SCHEMA_LOTE, "keep_alive": "30m",
                     "options": {"temperature": 0.4, "num_ctx": 32768, "num_predict": 12000}}
            out = None
            for _ in range(3):
                req = urllib.request.Request(ia_local.URL + "/api/chat", data=json.dumps(corpo).encode(),
                                             headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=3600) as r:
                    d = json.loads(r.read())
                try:
                    out = ia_local._json(d["message"]["content"]); break
                except ValueError:
                    corpo["options"]["temperature"] = 0.2
            out = out or {}
            ia._uso.info = {"motor": "Ollama (local)", "modelo": modelo}
            return validar(out) if validar else out
        ia._gerar_json = _gerar_local
        ia.motor = lambda: "api"
    else:
        raise SystemExit("motor = claude | gemini | ollama:<modelo>")
    return caps, teste, banco


if __name__ == "__main__":
    MOTOR = sys.argv[1]
    caps, teste, banco = preparar(MOTOR)
    print("obras", len(caps), "caps de teste", sum(map(len, teste.values())), "banco", len(exemplos_br._corpus), flush=True)
    if os.environ.get("DRY"):
        sys.exit(0)
    pasta = os.path.join(AQUI, "resultados", MOTOR.replace(":", "_"))
    os.makedirs(pasta, exist_ok=True)
    for k, cs in teste.items():
        for c in cs:
            destino = os.path.join(pasta, f"{k}_{c:g}.json")
            if os.path.exists(destino):
                continue
            pares = [p for p in json.load(open(arq_pares(k, c), encoding="utf-8")) if limpo(p)]
            falas = [{"id": i, "en": p["en"], "escuro": False, "alt": 0, "duvida": False} for i, p in enumerate(pares)]
            t = time.time()
            try:
                with tempfile.TemporaryDirectory() as tmp:
                    out = ia.traduzir_lote(OBRAS[k], [{"num": f"{c:g}", "falas": falas, "base": None, "folhas": []}],
                                           {}, "", tmp, [])
            except Exception as e:
                print(f"ERRO {MOTOR} {k}_{c:g}: {str(e)[:200]}", flush=True)
                continue
            itens = {int(i["id"]): i["texto"] for cc in out["capitulos"] for i in cc["itens"]}
            notas = [chrf(itens.get(i, ""), p["pt"]) for i, p in enumerate(pares)]
            nota = sum(notas) / max(1, len(notas))
            json.dump({"motor": MOTOR, "modelo": (out.get("_ia") or {}).get("modelo"), "obra": k, "cap": c,
                       "chrf": nota, "segundos": time.time() - t, "falas": len(pares),
                       "vazias": sum(not (itens.get(i) or "").strip() for i in range(len(pares))),
                       "itens": [{"en": p["en"], "pt": p["pt"], "ia": itens.get(i, "")} for i, p in enumerate(pares)]},
                      open(destino, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            print(f"{MOTOR} {k}_{c:g} chrF={nota:.1f} ({len(pares)} falas, {time.time()-t:.0f}s)", flush=True)
    print("FIM", MOTOR)
