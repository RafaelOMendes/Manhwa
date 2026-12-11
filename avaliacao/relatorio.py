"""Relatório de qualidade da tradução: todos os motores medidos (avaliacao/resultados/), a nota
contra a scan BR (bruta e com os pares revisados pela IA) e a diagramação dos capítulos traduzidos.
Uso (na pasta backend): venv/Scripts/python ../avaliacao/relatorio.py  →  avaliacao/RELATORIO.md"""
import os, sys, json, glob, statistics as st
from datetime import datetime
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "backend"))
sys.path.insert(0, AQUI)
from medir import OBRAS, chrf, limpo, REVISADOS

NOME_MOTOR = {"claude": "Claude (`claude-opus-5-5`)", "gemini": "Gemini web (`gemini-4-hydrogen`)", "gemini_gemini-neon": "Gemini web (`gemini-neon`)",
              "gemini_gemini-auto": "Gemini web (`gemini-auto`)",
              "ollama_gemma4_26b": "Local `gemma4:26b`", "ollama_gemma4_12b": "Local `gemma4:12b`",
              "ollama_translategemma_12b": "Local `translategemma:12b`", "ollama_qwen3-vl_8b": "Local `qwen3-vl:8b`"}
ORDEM = ["gemini", "gemini_gemini-neon", "gemini_gemini-auto", "claude", "ollama_gemma4_26b", "ollama_gemma4_12b", "ollama_translategemma_12b", "ollama_qwen3-vl_8b"]


def revisados(k, c):
    arq = os.path.join(REVISADOS, f"{k}_{c:g}.json")
    if not os.path.exists(arq):
        return None
    return {p["en"]: p for p in json.load(open(arq, encoding="utf-8"))}


def carregar():
    res = {}
    for pasta in glob.glob(os.path.join(AQUI, "resultados", "*")):
        m = os.path.basename(pasta)
        caps = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(pasta, "*.json"))]
        if caps:
            res[m] = {(r["obra"], r["cap"]): r for r in caps}
    return res


def nota_revisada(r):
    rev = revisados(r["obra"], r["cap"])
    if rev is None:
        return None, 0
    notas = []
    for it in r["itens"]:
        p = rev.get(it["en"])
        if p is None or not limpo(p):
            continue  # a revisão descartou (casou errado) ou ficou curto demais
        notas.append(chrf(it["ia"], p["pt"]))
    return (sum(notas) / len(notas) if notas else None), len(notas)


def diagramacao():
    from traducao import pipeline
    por = {}
    for p in glob.glob("D:/Manhwas/*/"):
        try:
            reg = pipeline.ler_registro(p)
        except Exception:
            continue
        for v in (reg.get("arquivos") or {}).values():
            if isinstance(v, dict) and v.get("diagramacao"):
                chave = f"{v.get('motor')} · {v.get('modelo')}"
                por.setdefault(chave, []).append((os.path.basename(p.rstrip("/\\")), v["cap"], v["diagramacao"]))
    return por


def main():
    res = carregar()
    motores = [m for m in ORDEM if m in res] + [m for m in res if m not in ORDEM]
    obras_teste = sorted({k for m in res.values() for (k, _) in m}, key=list(OBRAS).index)
    L = [f"# Relatório de qualidade da tradução\n", f"Gerado em {datetime.now():%d/%m/%Y %H:%M}.\n"]
    L.append("## Como foi medido\n")
    L.append("- **20 capítulos de teste**: os 2 mais antigos extraídos de cada uma das 10 obras com boa scan BR "
             "(Nano Machine, Myst Might Mayhem, Infinite Mage, Damn Reincarnation, Regressão Absoluta, Mount Hua, "
             "Amigo de Infância da Zênite, Filho do Duque, Star Embracing Swordmaster, Eleceed).")
    L.append("- Todos os motores recebem **o mesmo prompt, as mesmas falas em inglês e o mesmo banco de exemplos** "
             "(3.151 pares dos outros 6 capítulos de cada obra — nenhum motor vê a resposta do teste). Sem as páginas "
             "(só texto) e sem a revisão, pra comparar a tradução crua de cada um.")
    L.append("- **Nota (chrF, 0–100)**: quantos pedaços de 1 a 6 letras da tradução batem com o texto da scan BR, "
             "fala por fala. Tradução certa com outras palavras também perde ponto — nenhum motor chega perto de 100; "
             "serve pra comparar motores entre si.")
    L.append("- **Nota revisada**: a mesma conta, mas contra os pares que o Gemini revisou (tirou os pares casados "
             "errado e corrigiu erros de OCR no texto da scan) — régua mais justa.\n")

    L.append("## Resultado por motor\n")
    L.append("| Motor | Capítulos medidos | Nota (scan crua) | Nota (scan revisada) | Tempo por capítulo | Falas sem tradução |")
    L.append("|---|---|---|---|---|---|")
    resumo = {}
    for m in motores:
        caps = list(res[m].values())
        bruta = st.mean(r["chrf"] for r in caps)
        rv = [nota_revisada(r)[0] for r in caps]
        rv = [x for x in rv if x is not None]
        resumo[m] = (bruta, st.mean(rv) if rv else None)
        L.append(f"| {NOME_MOTOR.get(m, m)} | {len(caps)} de 20 | {bruta:.1f} | "
                 f"{(f'{st.mean(rv):.1f} ({len(rv)} caps)' if rv else '—')} | {st.mean(r['segundos'] for r in caps):.0f} s | "
                 f"{sum(r['vazias'] for r in caps)} de {sum(r['falas'] for r in caps)} |")
    nao = [NOME_MOTOR[m] for m in ORDEM if m not in res]
    if nao:
        L.append(f"\n**Não medidos**: {', '.join(nao)} — os modelos locais não couberam na memória do PC "
                 "(arquivo de paginação de 2–4 GB; o `gemma4:12b` ocupou 9 GB e travou o PC). Ficam pra quando "
                 "o arquivo de paginação for aumentado.")

    comuns = set.intersection(*(set(res[m]) for m in motores)) if len(motores) > 1 else set()
    if comuns and len(comuns) < 20:
        L.append(f"\nNos **{len(comuns)} capítulo(s) que todos mediram**: " + "; ".join(
            f"{NOME_MOTOR.get(m, m)} {st.mean(res[m][c]['chrf'] for c in comuns):.1f}" for m in motores) + ".")

    L.append("\n## Por obra (nota contra a scan crua)\n")
    L.append("| Obra | " + " | ".join(NOME_MOTOR.get(m, m) for m in motores) + " |")
    L.append("|---|" + "---|" * len(motores))
    for k in obras_teste:
        cel = []
        for m in motores:
            v = [r["chrf"] for (o, _), r in res[m].items() if o == k]
            cel.append(f"{st.mean(v):.1f}" if v else "—")
        L.append(f"| {OBRAS[k]} | " + " | ".join(cel) + " |")

    # exemplos lado a lado (falas que todos traduziram)
    if len(motores) > 1 and comuns:
        L.append("\n## Exemplos lado a lado\n")
        mostrados = 0
        for c in sorted(comuns):
            itens = {m: {it["en"]: it["ia"] for it in res[m][c]["itens"]} for m in motores}
            for it in res[motores[0]][c]["itens"]:
                if mostrados >= 8:
                    break
                if len(it["en"]) < 35 or not all(itens[m].get(it["en"]) for m in motores):
                    continue
                if len({itens[m][it["en"]] for m in motores}) < len(motores):
                    continue  # só onde os motores divergem
                L.append(f"**{OBRAS[c[0]]} {c[1]:g}** — EN: {it['en']}  ")
                L.append(f"- Scan BR: {it['pt']}  ")
                for m in motores:
                    L.append(f"- {NOME_MOTOR.get(m, m)}: {itens[m][it['en']]}  ")
                L.append("")
                mostrados += 1

    L.append("\n## Diagramação dos capítulos traduzidos (nota 0–100)\n")
    L.append("Medida automaticamente em cada capítulo traduzido desde que a nota existe: inglês que sobrou, fala que "
             "não coube, texto fora do balão, centralização, tamanho da letra e quanto do balão ocupa em relação ao "
             "padrão das scans BR (1.271 balões medidos).\n")
    d = diagramacao()
    if d:
        L.append("| Motor | Capítulos | Nota média | Graves por capítulo |")
        L.append("|---|---|---|---|")
        for chave, lst in d.items():
            L.append(f"| {chave} | {len(lst)} | {st.mean(x[2]['nota'] for x in lst):.1f} | "
                     f"{st.mean(x[2]['graves'] for x in lst):.1f} |")
        L.append("")
        for obra, cap, dg in sorted(d[next(iter(d))], key=lambda x: (x[0], x[1]))[:10]:
            L.append(f"- {obra} cap. {cap:g}: {dg['nota']} ({dg['graves']} graves)")
    else:
        L.append("Nenhum capítulo com nota de diagramação ainda.")

    open(os.path.join(AQUI, "RELATORIO.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
