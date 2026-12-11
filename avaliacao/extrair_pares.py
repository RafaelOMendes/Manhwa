"""Pares inglês (Asura) → scan BR dos capítulos que existem nas duas versões, para medir a tradução.
Uso (na pasta do projeto): backend/venv/Scripts/python avaliacao/extrair_pares.py
Salva em avaliacao/pares/<obra>_<cap>.json e pula o que já existe (pode rodar de novo à vontade)."""
import os, sys, json
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "backend"))
from traducao import asura, pipeline, referencia
referencia.MAX_EXEMPLOS = 10**6
DESTINO = os.path.join(AQUI, "pares")
# chave, pasta em D:/Manhwas, slug na Asura, quantos capítulos (2 mais antigos = teste, o resto = exemplos)
OBRAS = [("nano", "Nano Machine", "nano-machine-c3ec229b", 8),
         ("myst", "Deus do Caos Todo-Poderoso - Myst Might Mayhem", "myst-might-mayhem-c3ec229b", 8),
         ("mage", "Infinite Mage", "infinite-mage-c3ec229b", 8),
         ("damn", "Damn Reincarnation", "damn-reincarnation-c3ec229b", 8),
         ("absreg", "Regressão Absoluta - Absolute Regression", "absolute-regression-c3ec229b", 8),
         ("mthua", "Return of The Mount Hua Sect", "return-of-the-mount-hua-sect-c3ec229b", 8),
         ("zenite", "Amigo de Infância da Zênite", "childhood-friend-of-the-zenith-c3ec229b", 8),
         ("duque", "The Regressed Son of a Duke is an Assassin - O Filho Regressado do Duque é um Assassino",
          "the-regressed-son-of-a-duke-is-an-assassin-c3ec229b", 8),
         ("estrelas", "Star Embracing Swordmaster - Mestre Espadachim Criado Pelas Estrelas",
          "star-embracing-swordmaster-c3ec229b", 8),
         ("eleceed", "Eleceed", "eleceed-c3ec229b", 8)]
if __name__ == "__main__":
    os.makedirs(DESTINO, exist_ok=True)
    for chave, pasta_nome, slug, n in OBRAS:
        pasta = "D:/Manhwas/" + pasta_nome
        try:
            locais = pipeline.capitulos_locais(pasta)
            caps = referencia.capitulos_br(locais, set(pipeline.ler_registro(pasta)["arquivos"]),
                                           asura.capitulos(slug), quantos=n)
        except Exception as e:
            print("ERRO", chave, e, flush=True)
            continue
        for c in sorted(caps, reverse=True):
            arq = os.path.join(DESTINO, f"{chave}_{c:g}.json")
            if os.path.exists(arq):
                continue
            try:
                p = referencia.extrair(os.path.join(pasta, locais[c]), slug, c, revisar=False)  # brutos; revisar_pares.py revisa
                json.dump(p, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
                print(chave, f"{c:g}", len(p), flush=True)
            except Exception as e:
                print("ERRO", chave, c, str(e)[:150], flush=True)
    print("FIM")
