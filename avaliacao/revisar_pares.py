"""Revisa os pares extraídos com a IA da tradução (traducao.revisao.revisar_pares): descarta os
casados errado e corrige os erros de leitura do OCR no texto da scan BR.
Uso (na pasta backend): venv/Scripts/python ../avaliacao/revisar_pares.py
Lê avaliacao/pares/, grava avaliacao/pares_revisados/ (pula o que já foi revisado)."""
import os, sys, json, glob
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "backend"))
sys.path.insert(0, AQUI)
from dotenv import load_dotenv; load_dotenv(os.path.join(os.path.dirname(AQUI), "backend", ".env"))
from traducao import revisao
from extrair_pares import OBRAS

NOMES = {k: nome for k, nome, _, _ in OBRAS}
DESTINO = os.path.join(AQUI, "pares_revisados")

if __name__ == "__main__":
    os.makedirs(DESTINO, exist_ok=True)
    if not revisao.disponivel():
        raise SystemExit("A revisão precisa do motor da API (Gemini) configurado e escolhido no painel.")
    tot = antes = corrigidos = 0
    for arq in sorted(glob.glob(os.path.join(AQUI, "pares", "*.json"))):
        destino = os.path.join(DESTINO, os.path.basename(arq))
        if os.path.exists(destino):
            continue
        pares = json.load(open(arq, encoding="utf-8"))
        chave = os.path.basename(arq).split("_")[0]
        rev = revisao.revisar_pares(pares, NOMES.get(chave, ""))
        if pares and not any(p.get("revisado") for p in rev):
            print("sem revisão (IA indisponível?):", os.path.basename(arq), flush=True)
            continue
        json.dump(rev, open(destino, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        n_corr = sum("pt_ocr" in p for p in rev)
        antes += len(pares); tot += len(rev); corrigidos += n_corr
        print(f"{os.path.basename(arq)}: {len(pares)} → {len(rev)} pares ({len(pares) - len(rev)} descartados, "
              f"{n_corr} com OCR corrigido)", flush=True)
    print(f"FIM: {antes} → {tot} pares, {corrigidos} corrigidos")
