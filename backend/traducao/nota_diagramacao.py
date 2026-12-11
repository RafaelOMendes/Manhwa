# -*- coding: utf-8 -*-
"""Nota de diagramação (0–100) de um capítulo traduzido, sem IA: mede o que a diagramação fez
em cada fala e confere a página final com OCR.

Graves (derrubam a fala pra 0): inglês/letras que sobraram na área da fala, fala que não coube (balão apagado e vazio),
fala que não foi mexida, texto saindo do balão (> 4%).
Leves: texto fora do centro do balão, letra muito menor/maior que a original, texto encostando
na borda (1–4%).

`avaliar(Q_final, blocos, itens, metricas)` → {"nota", "graves", "falas", "problemas": [...]}"""
import re
from typing import Dict, List, Tuple

PESO_GRAVE = 100
# palavras que só existem em inglês (não aparecem em português de scan)
_EN = set("""THE YOU YOUR YOU'RE AND WHAT THIS THAT WITH HAVE WILL ARE WAS WERE DON'T CAN'T IT'S I'M I'LL
I'VE WE'RE THEY THEIR THERE HERE JUST KNOW WHY HOW WHO WHERE WHEN BUT NOT SHE HIS HER HIM THEM
DOES DID GET GOT GOING WANT LIKE SOME ANY BEEN BEING FROM INTO OUT OVER WOULD COULD SHOULD
THAN THEN ALSO VERY MUCH MORE SUCH YES OKAY RIGHT LET'S WHAT'S THAT'S THERE'S ISN'T WASN'T
AREN'T WON'T DIDN'T DOESN'T HAVEN'T SOMETHING NOTHING EVERYTHING ANYTHING SOMEONE""".split())


def _ingles(txt: str) -> int:
    palavras = re.findall(r"[A-Z']+", (txt or "").upper())
    return sum(1 for p in palavras if p in _EN)


def avaliar(Q, blocos: List[list], itens: Dict[int, Tuple[str, str]], metricas: Dict[int, dict],
            ler_ocr: bool = True, perfil: dict = None) -> dict:
    """`perfil` = perfil_br.de(obra): compara preenchimento do balão e tamanho da letra com a scan BR."""
    alvo = [i for i, (t, st) in itens.items() if st != "x" and (t or "").strip() and 0 <= i < len(blocos)]
    lidas, restos = {}, {}
    if ler_ocr and alvo:
        try:
            from . import ocr
            if ocr.disponivel():
                H, W = Q.shape[:2]
                areas = []
                for i in alvo:  # área da fala = onde estava o inglês + onde ficou o português
                    x0, y0, x1, y1 = blocos[i][:4]
                    c = (metricas.get(i) or {}).get("caixa")
                    if c:
                        x0, y0, x1, y1 = min(x0, c[0]), min(y0, c[1]), max(x1, c[2]), max(y1, c[3])
                    areas.append([max(0, x0 - 20), max(0, y0 - 14), min(W - 1, x1 + 20), min(H - 1, y1 + 14),
                                  blocos[i][4] if len(blocos[i]) > 4 else 0])
                for r in ocr.ler_blocos(Q, areas):
                    lidas[alvo[r["id"]]] = r["en"]
                # área logo depois de apagar (antes de escrever): letra lida ali = resto do inglês
                for i in alvo:
                    crop = (metricas.get(i) or {}).get("_apagado")
                    if crop is None or crop.size == 0:
                        continue
                    h, w = crop.shape[:2]
                    r = ocr.ler_blocos(crop, [[0, 0, w - 1, h - 1, 0]])[0]
                    if r["en"] and r["conf"] >= 0.6 and len(re.findall(r"[A-Za-z0-9]", r["en"])) >= 2:
                        restos[i] = r["en"]
        except Exception:
            pass
    notas, problemas, graves = [], [], 0
    for i in alvo:
        m = metricas.get(i, {"status": "nao_mexeu", "motivo": "sem métrica"})
        if m.get("status") == "junto":
            continue
        nota, motivo = 100.0, []
        st = m.get("status")
        en = _ingles(lidas.get(i, ""))
        if st == "nao_coube":
            nota, motivo = 0, ["não coube (balão vazio)"]
        elif st == "nao_mexeu":
            nota, motivo = 0, [f"não foi traduzida na imagem ({m.get('motivo')})"]
        else:
            fora = m.get("fora") or 0
            if fora > 0.04:
                nota = 0
                motivo.append(f"texto saindo do balão ({fora:.0%})")
            elif fora > 0.01:
                nota -= 15
                motivo.append(f"encostando na borda ({fora:.0%})")
            d = m.get("desvio")
            if d is not None and d > 0.12:
                nota -= min(30, (d - 0.12) * 150)
                motivo.append(f"fora do centro ({d:.0%})")
            pl, lr = (perfil or {}).get("preench_l"), (perfil or {}).get("letra_rel")
            if pl and m.get("preench_l") is not None:
                v = m["preench_l"]
                if v < pl["p25"] - 0.15 or v > pl["p75"] + 0.2:
                    nota -= 10
                    motivo.append(f"ocupa {v:.0%} do balão (scan BR: {pl['p25']:.0%}–{pl['p75']:.0%})")
            if lr and m.get("letra_rel") is not None:
                v = m["letra_rel"]
                if v < lr["p25"] * 0.75 or v > lr["p75"] * 1.3:
                    nota -= 10
                    motivo.append(f"letra {'menor' if v < lr['p25'] else 'maior'} que a da scan BR")
            tam = m.get("tamanho") or 1
            if tam < 0.7 or tam > 1.45:
                nota -= 15
                motivo.append(f"letra {'pequena' if tam < 0.7 else 'grande'} ({tam:.2f}x a original)")
        resto = restos.get(i, "")
        if en >= 2 or len(re.findall(r"[A-Z0-9]", resto.upper())) >= 4:
            nota = 0
            motivo.append(f"inglês não apagado: {(resto or lidas.get(i, ''))[:40]!r}")
        elif resto:
            nota -= 40
            motivo.append(f"resto de letra: {resto[:20]!r}")
        nota = max(0.0, nota)
        if nota == 0:
            graves += 1
        notas.append(nota)
        if motivo:
            problemas.append({"fala": i, "nota": round(nota), "problema": "; ".join(motivo)})
    media = round(sum(notas) / len(notas), 1) if notas else 100.0
    problemas.sort(key=lambda p: p["nota"])
    return {"nota": media, "graves": graves, "falas": len(notas), "problemas": problemas}
