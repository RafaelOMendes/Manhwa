# Relatório de qualidade da tradução

Gerado em 11/12/2026 20:38.

## Como foi medido

- **20 capítulos de teste**: os 2 mais antigos extraídos de cada uma das 10 obras com boa scan BR (Nano Machine, Myst Might Mayhem, Infinite Mage, Damn Reincarnation, Regressão Absoluta, Mount Hua, Amigo de Infância da Zênite, Filho do Duque, Star Embracing Swordmaster, Eleceed).
- Todos os motores recebem **o mesmo prompt, as mesmas falas em inglês e o mesmo banco de exemplos** (3.151 pares dos outros 6 capítulos de cada obra — nenhum motor vê a resposta do teste). Sem as páginas (só texto) e sem a revisão, pra comparar a tradução crua de cada um.
- **Nota (chrF, 0–100)**: quantos pedaços de 1 a 6 letras da tradução batem com o texto da scan BR, fala por fala. Tradução certa com outras palavras também perde ponto — nenhum motor chega perto de 100; serve pra comparar motores entre si.
- **Nota revisada**: a mesma conta, mas contra os pares que o Gemini revisou (tirou os pares casados errado e corrigiu erros de OCR no texto da scan) — régua mais justa.

## Resultado por motor

| Motor | Capítulos medidos | Nota (scan crua) | Nota (scan revisada) | Tempo por capítulo | Falas sem tradução |
|---|---|---|---|---|---|
| Gemini web (`gemini-4-hydrogen`) | 20 de 20 | 42.4 | 49.8 (20 caps) | 13 s | 4 de 972 |
| Gemini web (`gemini-neon`) | 20 de 20 | 42.2 | 49.3 (20 caps) | 48 s | 9 de 972 |
| Gemini web (`gemini-auto`) | 20 de 20 | 39.7 | 46.3 (20 caps) | 9 s | 12 de 972 |
| Claude (`claude-opus-5-5`) | 20 de 20 | 42.4 | 49.8 (20 caps) | 39 s | 1 de 972 |
| Local `gemma4:12b` | 1 de 20 | 35.2 | 37.8 (1 caps) | 55 s | 0 de 42 |

**Não medidos**: Local `gemma4:26b`, Local `translategemma:12b`, Local `qwen3-vl:8b` — os modelos locais não couberam na memória do PC (arquivo de paginação de 2–4 GB; o `gemma4:12b` ocupou 9 GB e travou o PC). Ficam pra quando o arquivo de paginação for aumentado.

Nos **1 capítulo(s) que todos mediram**: Gemini web (`gemini-4-hydrogen`) 41.1; Gemini web (`gemini-neon`) 40.8; Gemini web (`gemini-auto`) 40.0; Claude (`claude-opus-5-5`) 43.3; Local `gemma4:12b` 35.2.

## Por obra (nota contra a scan crua)

| Obra | Gemini web (`gemini-4-hydrogen`) | Gemini web (`gemini-neon`) | Gemini web (`gemini-auto`) | Claude (`claude-opus-5-5`) | Local `gemma4:12b` |
|---|---|---|---|---|---|
| Nano Machine | 41.9 | 42.8 | 40.4 | 44.4 | 35.2 |
| Myst Might Mayhem | 43.1 | 41.0 | 39.7 | 40.4 | — |
| Infinite Mage | 45.2 | 44.0 | 42.7 | 44.0 | — |
| Damn Reincarnation | 46.4 | 46.9 | 43.3 | 48.2 | — |
| Absolute Regression | 37.1 | 36.8 | 35.6 | 36.2 | — |
| Return of the Mount Hua Sect | 44.7 | 43.3 | 42.5 | 45.1 | — |
| Childhood Friend of the Zenith | 42.7 | 42.6 | 40.1 | 42.3 | — |
| The Regressed Son of a Duke is an Assassin | 46.3 | 46.8 | 45.0 | 47.0 | — |
| Star Embracing Swordmaster | 35.8 | 34.7 | 31.6 | 35.9 | — |
| Eleceed | 40.6 | 42.8 | 35.8 | 40.8 | — |

## Exemplos lado a lado

**Nano Machine 334** — EN: IT SAYS THAT THE FUNNEL WAS TAKEN OVER! JUST WHY...?!  
- Scan BR: DISSERAM QUE O FUNIL FOI INVADIDO, MAS POR QUE ISSO ESTÁ ACONTECENDO...?  
- Gemini web (`gemini-4-hydrogen`): DIZ QUE OS FUNNELS FORAM TOMADOS! MAS POR QUÊ...?!  
- Gemini web (`gemini-neon`): ESTÁ DIZENDO QUE O FUNNEL FOI TOMADO! MAS POR QUÊ...?!  
- Gemini web (`gemini-auto`): DIZ AQUI QUE O FUNIL FOI TOMADO! MAS POR QUÊ...?!  
- Claude (`claude-opus-5-5`): TÁ DIZENDO QUE O FUNNEL FOI TOMADO! MAS POR QUÊ...?!  
- Local `gemma4:12b`: Diz que o funil foi dominado! Mas por que...?!  

**Nano Machine 334** — EN: THIS IS CAPTAIN LUAZ. YOU GUYS GET AWAY IMMEDIATELY TOO.  
- Scan BR: AQUI É A COMANDANTE RUAZ. VOCÊS TAMBÉM DEVEM EVACUAR IMEDIATAMENTE.  
- Gemini web (`gemini-4-hydrogen`): AQUI É O CAPITÃO LUAZ. VOCÊS TAMBÉM SAIAM DAÍ IMEDIATAMENTE.  
- Gemini web (`gemini-neon`): AQUI É O CAPITÃO LUAZ. VOCÊS TAMBÉM RECUEM IMEDIATAMENTE.  
- Gemini web (`gemini-auto`): AQUI É O CAPITÃO LUAZ. VOCÊS TAMBÉM CAIAM FORA IMEDIATAMENTE.  
- Claude (`claude-opus-5-5`): AQUI É O CAPITÃO LUAZ. VOCÊS TAMBÉM, SAIAM DAÍ IMEDIATAMENTE.  
- Local `gemma4:12b`: AQUI É O CAPITÃO LUAZ. VOCÊS TAMBÉM PRECISAM SE AFASTAR IMEDIATAMENTE.  

**Nano Machine 334** — EN: THE TIME JET IS REALLY GOING TC FALL AT THIS RATE.  
- Scan BR: SE CONTINUARMOS ASSIM, O TIME JET REALMENTE VAI CAIR!  
- Gemini web (`gemini-4-hydrogen`): DESSE JEITO, O TIMEJET VAI ACABAR CAINDO MESMO.  
- Gemini web (`gemini-neon`): O TIMEJET VAI MESMO CAIR NESSE RITMO.  
- Gemini web (`gemini-auto`): O TIMEJET VAI MESMO CAIR DESSE JEITO.  
- Claude (`claude-opus-5-5`): DESSE JEITO, O TIMEJET VAI ACABAR CAINDO DE VERDADE.  
- Local `gemma4:12b`: O TIME JET VAI CAIR DE VERDADE NESSE RITMO.  

**Nano Machine 334** — EN: HUH? BUT UNLESS WE'RE OUTSIDE THE ATMOSPHERE-  
- Scan BR: O QUÊ?! O NÍVEL 7 SÓ É USADO QUANDO PRECISAMOS SAIR DA ATMOSFERA...  
- Gemini web (`gemini-4-hydrogen`): HÃ? MAS SE NÃO ESTIVERMOS FORA DA ATMOSFERA...  
- Gemini web (`gemini-neon`): HÃ? MAS SE NÃO ESTIVERMOS FORA DA ATMOSFERA-  
- Gemini web (`gemini-auto`): HÃ? MAS, A NÃO SER QUE ESTEJAMOS FORA DA ATMOSFERA...  
- Claude (`claude-opus-5-5`): HÃ? MAS, A MENOS QUE A GENTE ESTEJA FORA DA ATMOSFERA-  
- Local `gemma4:12b`: HÃ? MAS A MENOS QUE ESTEJAMOS FORA DA ATMOSFERA-  

**Nano Machine 334** — EN: KYAAAAGH! C-CAPTAIN!! WE HAVEN'T GOTTEN ON YET-  
- Scan BR: KYAAAAAH!! C-COMANDANTE!! AINDA NÃO EMBARCAMOS...!  
- Gemini web (`gemini-4-hydrogen`): KYAAAK! C-CAPITÃO!! NÓS AINDA NÃO EMBARCAMOS—  
- Gemini web (`gemini-neon`): KYAAAK! C-CAPITÃO!! AINDA NÃO EMBARCAMOS-  
- Gemini web (`gemini-auto`): KYAAAK! C-CAPITÃO!! A GENTE AINDA NÃO SUBIU...  
- Claude (`claude-opus-5-5`): KYAAAAAK! C-CAPITÃO!! A GENTE AINDA NÃO EMBARCOU-  
- Local `gemma4:12b`: KYAAAK! C-CAPITÃO!! AINDA NÃO CHEGAMOS NO-  

**Nano Machine 334** — EN: ANNA, HOLD ON JUST A BIT! WE NEED TO GET RID OF THE INTERFERING POWER-  
- Scan BR: ANNA, AGUENTE SÓ MAIS UM POUCO! PRIMEIRO, VOU ME LIVRAR DESSA FORÇA QUE ESTÁ PRENDENDO A AERONAVE...  
- Gemini web (`gemini-4-hydrogen`): ANNA, AGUENTA SÓ UM POUCO! PRECISAMOS NOS LIVRAR DESSA FORÇA QUE ESTÁ INTERFERINDO—  
- Gemini web (`gemini-neon`): ANNA, AGUENTE SÓ UM POUCO! PRECISAMOS NOS LIVRAR DESSA FORÇA QUE ESTÁ INTERFERINDO-  
- Gemini web (`gemini-auto`): ANNA, AGUENTA SÓ UM POUCO! PRECISAMOS TIRAR ESSA ENERGIA QUE TÁ INTERFERINDO...  
- Claude (`claude-opus-5-5`): ANNA, AGUENTA SÓ MAIS UM POUCO! PRECISAMOS NOS LIVRAR DESSA FORÇA QUE ESTÁ INTERFERINDO-  
- Local `gemma4:12b`: ANNA, SEGURE-SE UM POUCO! PRECISAMOS NOS LIVRAR DA INTERFERÊNCIA!  

**Nano Machine 334** — EN: I DIDN'T EXPECT IT TO BE THIS POWERFUL.  
- Scan BR: EU NÃO IMAGINAVA QUE A FORÇA QUE OS PUXAVA PARA CIMA FOSSE TÃO PODEROSA.  
- Gemini web (`gemini-4-hydrogen`): NÃO IMAGINEI QUE FOSSE TÃO PODEROSO ASSIM.  
- Gemini web (`gemini-neon`): NÃO ESPERAVA QUE FOSSE TÃO PODEROSO ASSIM.  
- Gemini web (`gemini-auto`): NÃO ACHEI QUE FOSSE TÃO PODEROSO ASSIM.  
- Claude (`claude-opus-5-5`): NÃO IMAGINEI QUE FOSSE TÃO PODEROSO.  
- Local `gemma4:12b`: NÃO ESPERAVA QUE ELE FOSSE TÃO PODEROSO.  

**Nano Machine 334** — EN: I WANTED TO TAKE IT FROM THEM WI L AGE AS POSSIBLE, BUT...  
- Scan BR: EU QUERIA CAPTURÁ-LOS SEM CAUSAR MUITOS DANOS, MAS...  
- Gemini web (`gemini-4-hydrogen`): EU QUERIA TOMAR ISSO DELES COM O MÍNIMO DE DANOS POSSÍVEL, MAS...  
- Gemini web (`gemini-neon`): EU QUERIA TOMAR ISSO DELES COM O MÍNIMO DE DANO POSSÍVEL, MAS...  
- Gemini web (`gemini-auto`): EU QUERIA TOMAR ISSO DELES SEM ESTRAGAR NADA, MAS...  
- Claude (`claude-opus-5-5`): EU QUERIA TOMÁ-LO DELES CAUSANDO O MÍNIMO DE DANO POSSÍVEL, MAS...  
- Local `gemma4:12b`: EU QUERIA TIRAR ISSO DELES O MAIS RÁPIDO POSSÍVEL, MAS...  


## Diagramação dos capítulos traduzidos (nota 0–100)

Medida automaticamente em cada capítulo traduzido desde que a nota existe: inglês que sobrou, fala que não coube, texto fora do balão, centralização, tamanho da letra e quanto do balão ocupa em relação ao padrão das scans BR (1.271 balões medidos).

| Motor | Capítulos | Nota média | Graves por capítulo |
|---|---|---|---|
| Google Gemini (web) · gemini-4-hydrogen | 5 | 92.7 | 0.8 |

- A Jornada do Rei Espadachim - Survival Story of a Sword King in a Fantasy World cap. 149: 94.5 (1 graves)
- A Jornada do Rei Espadachim - Survival Story of a Sword King in a Fantasy World cap. 150: 97.2 (0 graves)
- A Jornada do Rei Espadachim - Survival Story of a Sword King in a Fantasy World cap. 152: 95.6 (0 graves)
- Second Life Ranker cap. 238: 85.2 (2 graves)
- Second Life Ranker cap. 239: 91.2 (1 graves)
