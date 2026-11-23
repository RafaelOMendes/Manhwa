# -*- coding: utf-8 -*-
"""Testes do normalizador de títulos (`title_utils`). Roda com `python test_title_utils.py`.

Os casos são títulos reais que entraram sujos no banco pelo import do Telegram.
"""
import sys

from title_utils import derive_andamento, normalize_title, pick_title_line, post_id_from_cover, title_key

falhas = []


def check(obtido, esperado, descricao):
    if obtido == esperado:
        print(f"   ✅ {descricao}")
    else:
        print(f"   ❌ {descricao}\n      esperado: {esperado!r}\n      obtido:   {obtido!r}")
        falhas.append(descricao)


NORMALIZE = [
    # status no fim, em todas as variações que o canal usa
    ("Hidden Love ( em andamento)", "Hidden Love"),
    ("De Goblin a Deus Goblin (em", "De Goblin a Deus Goblin"),
    ("Reencarnação do Deus Demônio (em andamento", "Reencarnação do Deus Demônio"),
    ("I Became a Doting Father - Me tornei Pai por Caso (,em andamento)",
     "I Became a Doting Father - Me tornei Pai por Caso"),
    ("Star Martial God Technique - Técnica do Deus Marcial da Estrela (em.andamento)",
     "Star Martial God Technique - Técnica do Deus Marcial da Estrela"),
    ("Rooftop Sword Master (andamento)", "Rooftop Sword Master"),
    ("Lit The Supreme Being (Cancelado)", "Lit The Supreme Being"),
    ("A Seleção do Salvador da Terra - The Earth's Chosen Savior (Cancelada)",
     "A Seleção do Salvador da Terra - The Earth's Chosen Savior"),
    ("Mestre dos Gus - Gu Daoist Master-Reverend Insanity (finalizado/cancelado)",
     "Mestre dos Gus - Gu Daoist Master-Reverend Insanity"),
    ("Overbearing Tyrant - Tirano Arrogante (em andamento/hiato)", "Overbearing Tyrant - Tirano Arrogante"),
    ("Novo Um - Finalizado", "Novo Um"),
    # anotação depois do status cai junto
    ("Dark Star Emperor (Finalizado) 🔞 Eichee", "Dark Star Emperor"),
    ("Annarasumanara - Som da Magia (Finalizado) Preto e Branco", "Annarasumanara - Som da Magia"),
    ("She Is Still Cute Today - Ela Continua Fofa Hoje (Hiato) GL", "She Is Still Cute Today - Ela Continua Fofa Hoje"),
    ("Os Segredos do Pomar - The Orchard's Secrets (em andamento)+18", "Os Segredos do Pomar - The Orchard's Secrets"),
    ("Complexo de amigos de infância - Childhood Friend Complex (em andamento)🔞",
     "Complexo de amigos de infância - Childhood Friend Complex"),
    # erro de digitação no status e formatação do Telegram
    ("Vou Apenas Viver Como Uma Vilã - The Villainess is Retiring (Haito)", "Vou Apenas Viver Como Uma Vilã - The Villainess is Retiring"),
    ("Ten Ways to Get Dumped by a Tyrant - **Dez Maneiras de Ser Dispensado por um Tirano** (Finalizado)",
     "Ten Ways to Get Dumped by a Tyrant - Dez Maneiras de Ser Dispensado por um Tirano"),
    ("IA - Hardcore Leveling Warrior - Guerreiro do Nível Máximo - **Parte 1** (Finalizado)",
     "Hardcore Leveling Warrior - Guerreiro do Nível Máximo - Parte 1"),
    ("IA -Será Que Já Posso Chorar? - May I Cry Now? (em andamento)", "Será Que Já Posso Chorar? - May I Cry Now?"),
    ("Solo Leveling: Ragnarok - A História do Filho do Menino Sung(em andamento)",
     "Solo Leveling: Ragnarok - A História do Filho do Menino Sung"),
    # prefixos
    ("IA - O Amor Despedaça Zumbis - Love Tears Apart Zombies", "O Amor Despedaça Zumbis - Love Tears Apart Zombies"),
    ("N°580 Crisálida - Chrysalis", "Crisálida - Chrysalis"),
    ("# Meu Primeiro Amor - #MyFirstLove", "Meu Primeiro Amor - #MyFirstLove"),
    # link colado, espaços e caracteres estranhos
    ("O Mais Forte do Mundo Através do Punho - Conquering the World with a Single Punch (Em Andamento)"
     "            https://t.me/c/2296450302/306836",
     "O Mais Forte do Mundo Através do Punho - Conquering the World with a Single Punch"),
    ("O Senhor Marcial Absoluto\xa0 - Absolute Ultimate Martial Lord", "O Senhor Marcial Absoluto - Absolute Ultimate Martial Lord"),
    ("A Vida De Uma Artista De Webtoon -The Sacred Life of a Webcomic Artist",
     "A Vida De Uma Artista De Webtoon - The Sacred Life of a Webcomic Artist"),
    ("Global Beast Tamer꞉ I Can See", "Global Beast Tamer: I Can See"),
    ("Legend of the Low‑Tier Martial Artist", "Legend of the Low-Tier Martial Artist"),
    # NÃO pode estragar nome legítimo
    ("Doutor I.A - A.I. Doctor", "Doutor I.A - A.I. Doctor"),
    ("Se a I.A Governasse o Mundo - If AI Ruled the World", "Se a I.A Governasse o Mundo - If AI Ruled the World"),
    ("Chaotic Sword God (Remake) - Deus da Espada Caótica (Remake)", "Chaotic Sword God (Remake) - Deus da Espada Caótica (Remake)"),
    ("Hunter x Hunter", "Hunter x Hunter"),
    ("+99 Woonden Stick", "+99 Woonden Stick"),
    ("The Rebirth of an 8th-Circled Wizard", "The Rebirth of an 8th-Circled Wizard"),
    ("Beginning After The End", "Beginning After The End"),
    ("Amor Incompleto", "Amor Incompleto"),
]

PICK = [
    ("#Comic\nMinha Esposa é Líder do Culto Demoníaco\nhttps://t.me/c/1/2", "Minha Esposa é Líder do Culto Demoníaco"),
    ("#Shoujo #Romance\nA Caçadora de Rank S", "A Caçadora de Rank S"),
    ("Nº 20\nEleceed", "Eleceed"),
    ("N° 1.000\nNome Real", "Nome Real"),
    ("Crédito para @Majorlogan\nNome Real", "Nome Real"),
    ("Eleceed\n#Ação", "Eleceed"),
    ("", None),
]


def main():
    print("normalize_title")
    for raw, esperado in NORMALIZE:
        check(normalize_title(raw), esperado, raw[:70])
        check(normalize_title(esperado), esperado, f"idempotente: {esperado[:60]}")
    print("pick_title_line")
    for texto, esperado in PICK:
        check(pick_title_line(texto), esperado, repr(texto[:40]))
    print("derive_andamento / title_key")
    check(derive_andamento("Dark Star Emperor (Finalizado) 🔞"), "finalizado", "finalizado")
    check(derive_andamento("Hidden Love ( em andamento)"), "andamento", "em andamento")
    check(derive_andamento("Lit The Supreme Being (Cancelado)"), "andamento", "cancelado não é finalizado")
    check(title_key("Hidden Love ( em andamento)"), title_key("hidden love"), "chave ignora status e caixa")
    print("post_id_from_cover")
    check(post_id_from_cover("/covers/cover_Beginning_After_The_End_em_25873.jpg"), 25873, "id do post no nome da capa")
    check(post_id_from_cover("/covers/cover_N_1000_197577.jpg"), 197577, "nome com número antes do id")
    check(post_id_from_cover(None), None, "sem capa")
    check(post_id_from_cover("https://exemplo.com/capa.png"), None, "capa de fora")

    print()
    if falhas:
        print(f"❌ {len(falhas)} falha(s)")
        return 1
    print("✅ TODAS AS VERIFICAÇÕES PASSARAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
