# Instruções para Agentes 🤖

Bem-vindo ao repositório **Manhwa Tracker**! Este documento foi criado para ajudar futuros agentes de IA a entender rapidamente a arquitetura, as tecnologias e como o projeto está estruturado. **Sempre leia este documento e pesquise por outros arquivos `.md` antes de começar a fazer alterações significativas no código.**

## 📂 Visão Geral da Arquitetura

O projeto Manhwa Tracker é composto por três partes principais:

### 1. Backend (FastAPI / Python)
- **Diretório:** `/backend`
- **Descrição:** API FastAPI assíncrona para gerenciar a coleção de manhwas, com persistência em **PostgreSQL** via SQLAlchemy async.
- **Arquivos principais:**
  - `main.py`: Ponto de entrada da API, com as definições das rotas (CRUD, leitor CBZ, importação/sincronização Telegram).
  - `database.py`: Setup do engine assíncrono SQLAlchemy + `get_db()` dependency. Lê `DATABASE_URL` do `.env`.
  - `models.py`: Modelos SQLAlchemy (`Manhwa`, `ChapterProgress`). Os modelos Pydantic ficam dentro do `main.py`.
  - `telegram_scraper.py`: Integração com Telegram (Telethon) — scraping de tópicos e download paralelo de `.cbz`.
  - `init_db.py`: Script para criar/resetar as tabelas (`python init_db.py [--reset]`).
  - `add_col.py`: Migração ad-hoc (adiciona coluna `andamento`). Use só se atualizar um banco antigo.
  - `chapter_progress_dedup.py`: Remove duplicatas de `chapter_progress` (mesmo `manhwa_id` + `filename`),
    mantendo a mais recente. Idempotente; roda no startup e como script. Ver "🧹 No máximo um `ChapterProgress`".
  - `error_logger.py`: `log_error(exc, context="...")` grava erro + traceback em
    `backend/logs/<YYYY-MM-DD>/<timestamp>_error.log`, criando a pasta do dia automaticamente.
    `backend/logs/` não é versionado (`.gitignore`). Desligável via `ERROR_LOGGING_ENABLED=0` no
    ambiente. Chamado hoje no `@app.exception_handler(Exception)` global e nos dois blocos "ERRO
    CRÍTICO" (`/api/manhwas/download-all`, `/api/manhwas/review-all`) — ao adicionar um novo `except`
    para uma falha inesperada/crítica, chame `log_error()` junto do `print()` existente.
- **🔒 Nome de arquivo vindo da URL passa SEMPRE por `_cbz_path(title, filename)` (`main.py`).** As
  rotas `/api/manhwas/{id}/read/{filename}` (`info`, `/download`, `/page/N`) montavam o caminho com
  `os.path.join(pasta_do_manhwa, filename)`. O `{filename}` do Starlette só barra `/`: `..\..\x` e
  `C:\Windows\win.ini` chegam como um segmento só, e no Windows o `join` trata `\` como separador e
  deixa um caminho absoluto substituir a base. Como a `/download` devolve o arquivo cru, dava pra ler
  qualquer arquivo do PC — e o servidor sobe em `0.0.0.0` sem token por padrão. `_cbz_path` só aceita
  nome simples terminado em `.cbz` que resolva (via `realpath`) pra dentro da pasta do manhwa; o resto
  vira 404. Qualquer rota nova que receba nome de arquivo do cliente usa o mesmo helper. Teste:
  `backend/test_cbz_path_traversal.py` (sem banco, sem servidor).
- **📐 Páginas de um `.cbz`: ordem e dimensões vêm SEMPRE de `cbz_pages.py` (v1.5.15).**
  `listar_paginas(zf)` é a única fonte da ordem: a rota `/read/{f}/page/{n}` e o `page_sizes` da rota
  `/read/{f}` (info) têm que usar a mesma lista, porque o app baixa e mede pelo índice. `page_sizes[i]`
  = `[largura, altura]` da página `i` (ou `null`), lido só do cabeçalho de cada imagem (JPEG/PNG/GIF/
  WebP/BMP; até 256KB por página, ou a página inteira se o SOF do JPEG vier depois disso), com cache por
  arquivo (caminho + mtime + tamanho, LRU de 256). Conferido contra o Pillow em 1298 páginas reais de
  `D:\Manhwas` (JPEG e WebP), 0 divergências. Custo medido: ~0,5s a mais na primeira abertura de um
  capítulo; depois vem do cache. Teste: `backend/test_cbz_pages.py`.
- **Transações no `get_db()` (`database.py`):** a dependency já faz `commit()` automático se o endpoint
  retornar sem exceção, e `rollback()` se uma exceção propagar. **Não dê `await db.commit()` manual
  dentro de um endpoint** — deixe o `get_db()` cuidar disso, senão fica fácil deixar o banco com commits
  parciais (ex.: um loop que atualiza vários registros e falha no meio). Se um endpoint precisa de
  atomicidade "tudo ou nada" sobre múltiplas operações (ex.: `/api/manhwas/download-all`, que processa
  vários manhwas e só deve persistir se TODOS derem certo), capture as falhas, descarte/reverta as
  alterações antes de retornar, e retorne normalmente (sem raise) com `success: False` no payload — o
  `get_db()` faz um commit vazio depois, o que é um no-op seguro. Veja também a regra de requests longos
  abaixo, que muda ONDE a escrita deve acontecer — e a de **partial success**, que define QUANDO
  reverter tudo ainda faz sentido (só em falha de escrita, não em falha de scraper).
- **❗ Requests longos: NÃO escreva na sessão do request depois de uma espera longa.** A sessão injetada
  por `Depends(get_db)` segura uma conexão asyncpg aberta durante todo o request. Em endpoints que passam
  minutos fora do banco (ex.: `/api/manhwas/download-all`, que baixa do Telegram), essa conexão fica
  ociosa e é derrubada pelo Postgres/rede — qualquer escrita depois disso falha com
  `InterfaceError: connection is closed`, **inclusive um commit feito imediatamente após o trabalho longo**
  (a conexão já está morta há minutos; adiantar ou atrasar o commit não muda nada). Padrão correto:
  1. Use a sessão do request só para as **leituras iniciais**.
  2. Durante o trabalho longo, acumule as alterações em **estrutura na memória** (ex.: `{id: {campo: valor}}`),
     sem `db.add()` / mutação de objetos ORM.
  3. No fim, persista tudo numa **sessão/conexão nova** (`async_session_maker()`), numa única transação —
     ver `_persist_sync_updates()` em `main.py`. Isso preserva a atomicidade "tudo ou nada" e roda numa
     conexão saudável. O helper ainda tenta uma segunda vez se a conexão nova nascer inutilizável.
  4. Persista **antes** de montar a resposta de sucesso, para que uma falha de escrita vire falha para o
     cliente — e não um "sucesso" seguido de um 500 solto.
  5. **Rollback explícito depois de persistir:** logo após `_persist_sync_updates()` (e também nos caminhos
     de falha, antes de retornar), chame `await safe_rollback(db)`. Tudo que importava já foi gravado na
     conexão nova e a sessão do request não tem nada em memória, então o rollback só serve para descartá-la
     e impedir que o `get_db()` tente commitar numa conexão que sabemos estar morta. `safe_rollback()`
     (em `database.py`) engole a exceção se a conexão já estiver inutilizável. Sem isso, dependemos do
     tratamento defensivo do `get_db()` e o log fica poluído com `InterfaceError` / `cannot call
     Transaction.commit()` depois que a resposta de sucesso já foi enviada. Endpoints que seguem o padrão:
     `/api/manhwas/download-all` e `/api/manhwas/review-all`.
  - `is_connection_closed_error()` (em `database.py`) centraliza a detecção desse tipo de erro.
- **Partial success: erro de SCRAPER não reverte escrita boa (`/api/manhwas/review-all`).** A política
  antiga era "tudo ou nada" sobre o lote inteiro: se qualquer manhwa falhasse, TODAS as alterações eram
  descartadas. Na prática isso doeu — numa revisão real, 15 tópicos falharam na leitura do Telegram e as
  **996 alterações corretas foram jogadas fora**. O porquê da mudança: uma falha de leitura no Telegram
  (link morto, tópico privado, timeout) não diz nada sobre a validade das outras 996 leituras, então
  reverter tudo perde trabalho certo sem proteger nada. Regra atual:
  1. **Atomicidade vale só para a PERSISTÊNCIA.** Se o commit falhar (constraint, permissão no banco,
     conexão morta), nada entra — resposta com `success: False`, `persisted: False` e HTTP 500.
     Falha do scraper **nunca** dispara rollback das outras alterações.
  2. **Diferencie os tipos de erro em vez de olhar só o resultado numérico.** `cbz_count = 0` sozinho é
     ambíguo. `_get_topic_stats()` (em `telegram_scraper.py`) devolve `error_type` + `error_message`:
     `None` (sucesso), `empty` (tópico lido, mas sem `.cbz`), `invalid_link`, `entity_not_found`,
     `private_topic`, `flood_wait`, `timeout`, `network`, `unknown`. Os conjuntos
     `DEFINITIVE_ERROR_TYPES` (não adianta repetir) e `TEMPORARY_ERROR_TYPES` (vale um retry) dizem ao
     caller o que fazer; `classify_telegram_error()` faz a tradução das exceções do Telethon.
  3. **Tópico vazio é sucesso, não erro** — e mesmo assim NÃO se grava `0` por cima de um valor válido;
     o resultado só marca "sem mudança".
  4. **Erro temporário ganha um retry** dentro do próprio endpoint antes de virar falha.
  5. **Toda entrada de `results` carrega `error_type` e `error_message`** (`None` quando deu certo), mais
     um `errors_by_type` agregado na resposta — o client precisa saber *por que* cada manhwa falhou para
     decidir entre corrigir o link e tentar de novo mais tarde.
  6. **`await safe_rollback(db)` só no fim do endpoint**, quando ele já vai retornar. Chamar no meio do
     partial success quebraria a sessão do request à toa (o que importava já foi gravado na conexão nova).
  - Testes: `backend/test_review_all_partial.py` (roda sem pytest e sem Telegram, num SQLite temporário —
    nunca no banco real) cobre a classificação de erros, o partial success com 5 manhwas (1 falhando de
    propósito, os outros 4 conferidos por `SELECT`) e a falha de escrita.
- **⚡ Performance do `review-all`: o gargalo é o NÚMERO de requisições, não a concorrência.**
  `REVIEW_PARALLELISM` (env, padrão **4**, limitado a 1–16) controla o `asyncio.Semaphore` das leituras de
  tópico. Medido em 2026-08-25 com 25 tópicos reais (`backend/bench_review_parallelism.py`, só leitura):

  | paralelismo | tempo de parede | soma dos tempos | flood waits |
  |---|---|---|---|
  | 1 | 65,7s | 65,7s | 0 |
  | 2 | 75,2s | 149,9s | 0 |
  | 4 | 62,4s | 244,4s | 0 |
  | 8 | 87,1s | 581,0s | 0 |

  **Subir o semáforo quase não mexe no tempo de parede.** A soma dos tempos cresce proporcional ao
  paralelismo (3,9x em N=4), ou seja: as requisições ficam na fila e cada uma demora N vezes mais. A conta
  é limitada a **~1 requisição/segundo**, independente de quantas você dispara — não houve flood wait em
  nenhum nível, o Telegram só enfileira. N=8 chegou a piorar. Ficamos em N=4 porque foi o melhor medido e
  não custa nada; não espere ganho grande dele.
  - **O que realmente acelerou** foi cortar requisição: `_get_topic_stats()` chamava `get_dialogs()`
    (a lista INTEIRA de conversas, ~0,3s) a cada tópico — ~1400 downloads da mesma lista por revisão.
    Agora `_resolve_entity()` resolve e cacheia o chat uma vez por processo, com cache negativo para
    chat morto. Ganho medido: 78,7s → 65,7s nos mesmos 25 tópicos (**~17%**), e menos risco de flood.
  - **Modelo de custo:** `tempo ≈ nº de requisições × ~0,9s`. Cada tópico custa `teto(capítulos/100)`
    páginas de `iter_messages` (medido: ~1,1s para ≤100 mensagens, ~2,2s para ~145). Uma revisão completa
    dos 1395 manhwas dá **~55–60 min** — e nenhum ajuste de semáforo muda isso.
  - **Próximo lever real (não implementado):** `get_messages(..., filter=InputMessagesFilterDocument,
    limit=0).total` devolve a contagem exata em **1** requisição (~0,18s) em vez de paginar o tópico todo.
    Dá para usar isso como detector de "mudou?" e só reler o tópico inteiro (para recalcular
    `medium_reaction`) quando a contagem mudar — estimado ~55min → ~20min em regime. Não foi feito porque
    **muda a semântica**: a média de reações deixaria de ser atualizada em tópicos sem capítulo novo.
    Decisão do dono do projeto, não do agente.
  - Em flood wait, o freio é **compartilhado** (`_wait_flood_gate` / `_open_flood_gate_in`): todas as
    leituras concorrentes recuam pelo tempo que o Telegram pediu, em vez de cada corrotina levar o seu.
    Por isso subir `REVIEW_PARALLELISM` degrada suave em vez de virar uma cascata de 429.
  - O log final imprime tempo, tópicos/s e o speedup **medido** (soma dos tempos ÷ tempo de parede), e a
    resposta traz o mesmo em `performance`. É medição, não estimativa fixa no código.
  - `limit=N` (query param) revisa só os N primeiros — serve para validar a rota sem esperar a revisão
    inteira. Depende do `ORDER BY id` explícito no `select()`: **sem ele o Postgres devolve ordem
    arbitrária**, que muda a cada UPDATE, e o subconjunto revisado variava entre execuções.
  - `backend/e2e_review_real.py [N]` faz o teste manual de ponta a ponta (Telegram + Neon reais):
    snapshot antes, roda o endpoint, `SELECT` depois e confere se o nº de linhas alteradas bate com o
    `total_updated` reportado. Escreve no banco real — é a função normal do endpoint.
  - `get_db()` engole o erro do commit final **apenas** quando a sessão não tem alterações pendentes
    (só houve leitura, ou o endpoint já persistiu por conta própria) — nesse caso não há nada a perder e
    deixar o erro subir viraria um 500 confuso. Se houver escrita pendente, o erro sobe normalmente.
- **⚡ I/O de disco dentro de rota async: mande pra thread, não paralelize arquivo a arquivo.**
  Listar os `.cbz` de um manhwa é I/O bloqueante (varrer o diretório + ler o tamanho de cada arquivo).
  Feito direto numa rota `async def`, isso **trava o event loop inteiro**: o mobile pede
  `/api/manhwas/{id}/files` de 4 manhwas em paralelo (`poolMap(..., 4, ...)`), mas as listagens
  enfileiravam uma atrás da outra e ainda seguravam todo o resto da API. Padrão adotado
  (`_scan_cbz_files` + `_list_cbz_files_async` em `main.py`):
  1. A varredura fica numa função **síncrona** normal, e a rota chama `await asyncio.to_thread(...)`.
     **Não** dispare uma thread por arquivo (`gather` de `to_thread(os.path.getsize)`): despachar a
     thread custa mais que o syscall que ela faria, e N tarefas por manhwa × 4 manhwas esgotam o
     threadpool padrão (`min(32, cpu+4)`).
  2. Prefira `os.scandir()` a `os.listdir()` + `os.path.getsize()`: o `DirEntry` já traz os metadados
     da listagem, então some um syscall por arquivo.
  3. Trate o diretório inexistente/inacessível **dentro** do scan (`except FileNotFoundError,
     NotADirectoryError, PermissionError` → `[]`) e o arquivo que some no meio da varredura
     (`entry.stat()` → `except OSError`, pula). Assim a rota não precisa de um `os.path.exists()`
     extra antes e a resposta tem sempre o mesmo formato.
  - Medido em 2026-08-25 sobre o `D:\Manhwas` real (42 diretórios, 8899 `.cbz`, 4 em paralelo):
    **611ms → 78ms** de tempo de parede (~7,8x) e o pior atraso do event loop caiu de **571ms para
    3,6ms**. Saída idêntica à da versão antiga nos 42 diretórios.
  - Vale para qualquer rota async que toque disco: `_mark_previous_chapters_read()` também usa a
    versão async por isso.
- **Respostas HTTP consistentes (endpoints tipo "sync"):** qualquer endpoint que um client (frontend/mobile)
  lê como `{ success, message, ... }` deve retornar **sempre** esse shape — nunca deixar um caminho de
  erro cair no `{ detail: "..." }` padrão do FastAPI (`raise HTTPException`), pois o client não sabe ler
  esse formato. Padrão usado em `/api/manhwas/download-all`:
  - Um `response_model` Pydantic (`SyncResponse`) documenta e valida o shape único usado em todo caminho
    de retorno (sucesso, falha parcial revertida, falha crítica).
  - Erros esperados (ex.: `ImportError` do scraper) retornam `JSONResponse(status_code=..., content={...})`
    diretamente com o mesmo shape, em vez de `raise HTTPException` — retornar um `Response`/`JSONResponse`
    faz o FastAPI pular a validação do `response_model` e usar o status/body exatos que você montou.
  - Um `@app.exception_handler(Exception)` global (perto da criação do `app`, em `main.py`) captura
    qualquer exceção não tratada (inclusive uma que escape do commit automático do `get_db()` DEPOIS que
    o endpoint já retornou) e converte pra `{ success: False, message: ... }` — sem isso, o client recebe
    o texto puro "Internal Server Error" do Starlette, que quebra o `response.json()` e aparenta erro de
    conexão mesmo quando os dados já foram salvos com sucesso. Não interfere no tratamento de
    `HTTPException` dos demais endpoints (o FastAPI já registra um handler mais específico pra ela).
- **📖 Marcação automática de capítulos anteriores (`PATCH /api/manhwas/{id}/current-chapter`).** Ao
  terminar de ler o capítulo X, o client manda `{"current_chapter": X}` — e o backend, além de gravar o
  `current_chapter` e ligar o status `reading`, cria um `ChapterProgress` para **todo arquivo `.cbz` do
  manhwa cujo número de capítulo seja menor que X**. Antes, quem pulava do 1 direto pro 50 ficava com
  1..49 sem registro nenhum, e o progresso de leitura só existia como o inteiro `current_chapter`.
  Regras da implementação (`_mark_previous_chapters_read()` em `main.py`):
  1. **"Lido" = existir uma linha em `ChapterProgress` para aquele filename.** A criação usa
     `scroll_position=0`, que é indistinguível de "sem registro" para o `GET .../scroll` (ele já devolvia
     `0` quando não achava nada). Quem transforma isso em UI é o campo `read` do `GET /files` — ver
     "👁️ Lido na interface" logo abaixo.
  2. **Nunca sobrescreve registro existente.** Um capítulo que já tem posição de scroll real gravada é
     pulado, senão avançar de capítulo apagaria onde o usuário parou. Só as linhas que faltavam são criadas.
  3. **Nada é deletado — regressão preserva histórico.** Voltar o `current_chapter` de 5 para 3 só muda o
     inteiro; os registros dos capítulos 4 e 5 continuam lá. A rota é chamada por retry da fila offline do
     mobile (`sync-queue.ts`), que pode chegar fora de ordem, então destruir estado aqui seria perda de dados.
  4. **Arquivo sem número no nome fica de fora.** `_extract_chapter_number()` devolve `0` quando não acha
     número nenhum; marcar esses como lidos seria chute, então o filtro é `0 < chapter_number < X`.
  5. A resposta ganhou o campo aditivo **`chapters_marked_read`** (quantos registros novos entraram).
     Os dois clients só olham `res.ok`, então nada quebrou — mas é o número a conferir ao depurar.
  6. ⚠️ **Essas linhas zeradas têm `updated_at` de agora**, e por isso são tratadas como exceção na
     comparação de timestamps da sincronização — ver "🕒 Comparação de timestamps" na seção do Mobile.
     Ao mexer aqui, considere o efeito lá.
  - **Helpers extraídos para uso compartilhado** (antes eram lógica duplicada/aninhada em cada rota):
    `_manhwa_download_dir(title)` (saneamento do nome igual ao do scraper), `_extract_chapter_number(filename)`
    (agora no nível do módulo, não mais dentro de `list_manhwa_files`) e `_list_cbz_files_async(dir)`
    (listagem ordenada por capítulo, fora do event loop — ver a regra de I/O de disco acima).
    A marcação e o `GET /files` **precisam** enxergar exatamente o mesmo diretório
    e o mesmo número de capítulo — se divergirem, o app marca o arquivo errado como lido.
  - Testes: `backend/test_auto_mark_read.py` (SQLite em memória + diretório temporário, sem Postgres e sem
    servidor no ar) cobre avanço, preservação de scroll real, regressão, idempotência, capítulo fracionário,
    manhwa sem arquivos em disco, a integridade do `GET /files`, a flag `read` e as rotas
    `GET .../read/{filename}` e `GET .../scroll`.
- **👁️ Lido na interface: o servidor decide, web e mobile refletem (campo `read` do `GET /files`).**
  Até a v1.5.10 do app, a marcação acima não tinha efeito visível: nenhum client lia `ChapterProgress`.
  Os dois só usavam "posição ≤ `current_chapter`", e o mobile ainda reescrevia o set local pra
  exatamente `1..current_chapter`, apagando da tela o histórico numa regressão. Agora:
  - **Backend (`_preencher_lidos()` em `main.py`)**: cada arquivo do `GET /api/manhwas/{id}/files` ganha
    o campo aditivo `read: bool`. Lido = **posição (1-based, na ordem da listagem) ≤ `current_chapter`**
    (a convenção que web e mobile usam ao mandar o PATCH) **OU existe `ChapterProgress`** pro arquivo.
  - **Exceção: o `ChapterProgress` mais adiantado ACIMA do `current_chapter` é o capítulo em andamento**
    e não conta como lido. A linha nasce no primeiro `PUT .../scroll`, bem antes de o usuário terminar.
    Sem essa exceção, abrir o próximo capítulo e ler metade já o mostraria como "Lido", e o mobile
    deixaria de baixá-lo. Efeito colateral aceito: numa regressão (7 → 3) **sem** capítulo em andamento
    acima, o capítulo 7 volta a aparecer como não lido (4..6 continuam lidos).
  - **Web (`frontend/components/ManhwaCard.tsx`)**: `isChapterRead(i) = files[i].read || i + 1 <= currentChapter`.
    A segunda parte cobre o que foi lido na sessão (o `CbzReader` chama `onChapterRead`) antes de a
    lista ser buscada de novo. O autoscroll mira o primeiro não lido de verdade. O `CbzReader` checa
    `res.ok` no PATCH: erro HTTP (ex.: 503 do banco) não conta mais como lido, e o próximo scroll até
    o fim tenta de novo.
  - **Mobile**: ver "Cache local / leitura" em `mobile/AGENTS.md`. Resumo: a reconciliação online usa
    `read` (+ posição ≤ `current_chapter`), `markChapterReadLocal` marca os anteriores localmente
    (offline), o drain da fila marca `1..N` localmente quando o servidor aceita o PATCH, e o card
    também infere "lido" por posição ≤ `current_chapter`.
  - **Backend antigo (sem `read`)**: os clients caem só na regra da posição, que é o comportamento de antes.
  - ⚠️ **Divergência conhecida, número vs. posição.** Os clients mandam `current_chapter` como **posição**
    na lista. O `_mark_previous_chapters_read` compara com o **número extraído do nome**
    (`0 < chapter_number < X`), e o teste `test_auto_mark_read.py` fixa isso (arquivo sem número fica
    de fora; `Cap 08.5` entra no PATCH 9). As duas regras coincidem quando os arquivos são `Cap 1..N`.
    Com capítulos fracionários ou sem número antes do ponto lido, a marcação por número pode passar
    da posição lida. Com 1 ou 2 desses arquivos a exceção do "em andamento" esconde a sobra; a partir
    de 3 aparece capítulo não lido marcado como lido. Pra alinhar, a marcação teria que passar a usar a posição e o
    teste mudaria junto.
- **🧹 No máximo um `ChapterProgress` por (`manhwa_id`, `filename`).** Cada linha é UM capítulo; várias
  linhas do mesmo `manhwa_id` com arquivos diferentes são o histórico de leitura e **nunca** devem ser
  apagadas juntas. A tabela não tem UNIQUE no par (o projeto não tem migrações — `create_all` não altera
  tabela existente), então duplicata pode surgir por corrida entre requisições ("insere se não existe"
  simultâneo) ou dado antigo. Regras:
  - **Toda inserção em `chapter_progress` chama `_remover_duplicatas_progress(db, manhwa_id, filename|lista)`**
    (`main.py`) logo depois do `db.add`. Ele mantém a linha mais recente — maior `updated_at`, desempate pelo
    maior `id` — e apaga as outras **só dos arquivos informados**. Hoje é chamado em
    `_mark_previous_chapters_read()` e no ramo de criação do `PUT .../scroll`. Não faz commit.
  - Leitura de um capítulo usa `_buscar_progress()` (mais recente primeiro), não `scalar_one_or_none()`
    — com duplicata, este último levantava `MultipleResultsFound` e virava 500. O `PUT .../scroll` também
    limpa o par se encontrar mais de uma linha.
  - **Limpeza global idempotente:** `remover_duplicatas_progress()` em `backend/chapter_progress_dedup.py`
    (um `DELETE ... WHERE EXISTS` só, vale pra Postgres e SQLite). Roda sozinha no startup (`lifespan`;
    falha vai pro `log_error` e não derruba o servidor) e também como script:
    `cd backend && venv/Scripts/python.exe chapter_progress_dedup.py` (usa o `DATABASE_URL`, ou seja, o banco real).
  - Se um dia quiser `UniqueConstraint("manhwa_id", "filename")` no modelo: precisa de um `ALTER TABLE`
    manual (estilo `add_col.py`) e a limpeza tem que rodar **antes**, senão o ALTER falha.
  - Testes: `backend/test_chapter_progress_dedup.py` (SQLite em memória + arquivo temporário pro script).
- **🔢 `total_chapters` = quantos `.cbz` válidos existem em disco no servidor**, não quantos o celular
  baixou. É metadado do acervo (mesma natureza de `medium_reaction`/`rating`), recalculado pelo
  `POST /api/manhwas/review-all` e pelo `download-all`. Como o campo é `nullable` e nem todo caminho de
  criação/importação o preenche, ele fica `null` em vários manhwas — e é isso que faz o card mostrar
  `Cap: 10` sem o `/ 300`. Por isso:
  - `GET /api/manhwas/{id}/files` devolve **`total_chapters: len(files)`** junto de `files`/`path`/
    `current_chapter`. É a mesma lista já filtrada por `MIN_CBZ_SIZE_BYTES`, então `.cbz` truncado não
    infla a contagem.
  - O mobile (`ManhwaCard.handleCardClick`) usa esse número pra ressincronizar o banco: ao abrir a lista
    de capítulos, se o valor difere do `manhwa.total_chapters`, dispara um `PUT /api/manhwas/{id}`
    fire-and-forget (não bloqueia a abertura; falha é silenciosa, porque a lista exibida já está certa).
    Só acontece **online** — offline a lista é só a dos capítulos baixados, escrever esse tamanho
    zeraria o total real.
  - **🩹 Total 0 por cima do real (v1.5.15, card "manhwas sem capítulos lidos").** No banco real,
    "Reencarnei no Corpo de Um Príncipe Canalha" estava com `total_chapters = 0` e 55 `.cbz` na pasta, e
    "Murim Login" com 0 e 251. Causa: o `download-all` ("Sincronizar") grava o `total` que o scraper
    contou no tópico, e um tópico lido sem nenhum `.cbz` (vazio, mensagens apagadas, leitura parcial)
    vinha como `success` com `total = 0` — cada sincronização regravava 0, desfazendo o `PUT` que o card
    do app manda ao abrir a lista. Regras:
    - `download-all` **não grava total 0 por cima de um total positivo** (mesma regra do `EMPTY_TOPIC`
      do `review-all`).
    - `GET /files` **se corrige sozinho**: se o banco tem `null`/0 e há `.cbz` em disco, grava
      `len(files)` (o `get_db()` commita). Não depende mais do PUT do app.
    - `PUT /api/manhwas/{id}` com `total_chapters` ausente/0 **não apaga** um total existente (um valor
      novo positivo continua valendo).
    - Card: o app mostra o total fresco do `/files` na hora (`knownTotal`); a web não renderiza mais um
      `0` solto (`{0 && ...}` vira `0` no React).
    - Teste: `backend/test_total_chapters.py`.
  - ⚠️ O `PUT /api/manhwas/{id}` **substitui a linha inteira** (`ManhwaUpdate.model_dump()` faz
    `setattr` de todos os campos, inclusive os ausentes → `None`; exceção: `total_chapters`, acima). Qualquer escrita de um campo só tem
    que mandar o objeto completo; e `current_chapter` vai pelo **maior** entre o snapshot da home e o
    valor fresco do `/files` (que já reflete a fila offline drenada), senão sincronizar o total
    regrediria progresso de leitura.
- **🔌 Falha de conexão com o banco (Neon) = aviso + 503, não 500 com log de erro.** O banco é o Neon
  (serverless) e o engine usa `NullPool`, então cada request abre conexão nova; suspensão do Neon,
  DNS (`getaddrinfo`), reset de socket e auth timeout geravam ~50 arquivos em `backend/logs/`.
  - `database.py`: `connect_args={"timeout": 15}` (antes o asyncpg esperava 60s) e um hook `do_connect`
    (`_connect_with_retry`) que tenta conectar até `CONNECT_ATTEMPTS` (3) vezes em erro transitório,
    com backoff, esperando via `await_only(asyncio.sleep)` (não bloqueia o event loop). Credencial
    inválida não é retentada.
  - `database.is_transient_db_error(exc)` percorre a cadeia de causas e reconhece essas falhas.
  - O handler global de `main.py` responde **503** `{"success": false, "message": ...}` e registra
    `logging.warning` para elas — **sem `log_error`**. Qualquer outra exceção segue em `log_error` + 500.
    Não use `is_transient_db_error` para esconder bug: só erro de conexão/rede entra.
  - Teste offline: `backend/test_db_resilience.py`.
- **Variáveis de ambiente (`backend/.env`):**
  - `DATABASE_URL` — string `postgresql+asyncpg://...` (default: `postgres:postgres@localhost:5432/manhwa_tracker`).
  - `DOWNLOAD_DIR` — pasta onde os `.cbz` baixados ficam (default: `D:\Manhwas`). Altere aqui para mover a biblioteca.
  - `TELEGRAM_API_ID`, `TELEGRAM_API_HASH`, `TELEGRAM_PHONE` — credenciais Telegram (obrigatórias para importar/baixar).
- **Rodando o backend:** Acesse o diretório, ative o `venv` (`venv\Scripts\activate`) e execute `python main.py` na porta 8000. Ou use `iniciaBack.bat` na raiz.

### 2. Frontend (Next.js / React Web)
- **Diretório:** `/frontend`
- **Descrição:** Aplicação web para consumo da API utilizando **Next.js 14**, **TypeScript** e **Tailwind CSS**.
- **Estrutura:** 
  - `/frontend/app`: Utiliza o App Router do Next.js.
  - `/frontend/components`: Componentes visuais reusáveis (ex: `ManhwaCard`, `AddManhwaModal`).
  - `/frontend/types`: Tipagens TypeScript, como `manhwa.ts`.
- **Rodando o frontend:** Acesse o diretório e execute `npm run dev` na porta 3000.

#### 🔀 Ordenação da lista da home (web + mobile + backend) — por ÚLTIMO LIDO
A lista principal da home (todos os filtros, **exceto `top30`**, que continua por `medium_reaction`) ordena pelo manhwa **lido mais recentemente**, não por `Manhwa.updated_at` (que muda com sync de capítulos/`total_chapters`).
- **Fonte:** `GET /api/manhwas` devolve o campo extra `last_read_at` = `MAX(ChapterProgress.updated_at)` por manhwa (calculado na consulta com outer join, **sem coluna/migração nova**; `null` = nunca lido). Só a listagem preenche; os endpoints de manhwa único devolvem `null`.
- **Regra:** `last_read_at` decrescente → nunca lidos no fim → desempate por `id` decrescente. O backend já devolve nessa ordem; o `frontend/app/page.tsx` reaplica o sort explicitamente.
- **Mobile (`src/app/index.tsx`):** `recencyOf = max(lastReadMap local, last_read_at)`. O `lastReadMap` (AsyncStorage, `markManhwaRead` em `cache.ts`) mantém a ordenação instantânea/offline; `m.updated_at` **não** entra mais na ordenação.

### 2b. Painel de controle (Next.js, só web)
- **Diretório:** `/painel` — app separado do `frontend/`, porta **3001** (`iniciaPainel.bat`). Detalhes em `painel/README.md`.
- **Gestão do acervo mora aqui:** importar do Telegram (com simulação), `review-all`, `download-all`, fonte de cada
  manhwa (`notes`, com prévia via `/api/telegram/topic-info`), adicionar, renomear, apagar e a lista de ignorados.
  O `frontend/` ficou só com leitura, status e o botão **Sincronizar** (+ link **Painel**). O mobile não mudou.
- **Apagar ignora o post no import (`DELETE /api/manhwas/{id}`).** Se a capa tem o id do post do índice
  (`post_id_from_cover`), o post entra no `ignore` do `backend/telegram_overrides.json` antes do delete (e sai de
  novo se o commit falhar) — senão o próximo `/api/telegram/import` traria o manhwa de volta. Vale para qualquer
  client (site, app, painel). `?ignorar_no_import=false` apaga sem ignorar. Escrita do arquivo:
  `title_utils.add_ignore` / `remove_ignore` (lock + arquivo temporário + `os.replace`, preserva `_leia`/`titles`).
  Rotas: `GET /api/telegram/ignorados`, `DELETE /api/telegram/ignorados/{post_id}`.
  Teste: `backend/test_delete_ignora_import.py` (SQLite e overrides temporários).
- ⚠️ O servidor agora **escreve** no `telegram_overrides.json`, que é versionado: comite o arquivo junto.
- **🩺 Verificação de fontes (`backend/saude.py`, `fontes.py`, `ia_situacao.py`).** Tabela nova `manhwa_saude`
  (uma linha por manhwa; tabela própria porque `create_all` não altera tabela existente). `POST /api/saude/verificar`
  roda em **segundo plano** (`asyncio.create_task`; um job por vez, 409 se já tem um) e o painel acompanha por
  `GET /api/saude/status`. Fases:
  1. **Fonte**: `fontes.py` escolhe o tipo pelo link (`notes`); Telegram usa `scraper.topic_health()` — **1 requisição**
     (`get_messages(reply_to=tópico, limit=20)`, data da mensagem mais nova com arquivo). Tópico sem mensagem pergunta ao
     fórum se foi apagado (`_topico_apagado`). Status: `ok`, `parado` (> `SAUDE_DIAS_PARADO`=14 dias), `morto`
     (erro definitivo / apagado), `vazio`, `sem_fonte`, `nao_suportada`. Erro temporário ganha 1 retry e **não** muda o
     status anterior. Grava em lotes de 50 numa sessão nova (regra dos requests longos).
  2. **Rótulo automático**: voltou a postar e o rótulo era `hiato` → `andamento`; veredito antigo da IA é apagado.
  3. **IA** (`ia_situacao.verificar`): Claude Code CLI headless (`claude -p`, `--json-schema`, só WebSearch/WebFetch,
     pasta temporária vazia, `--strict-mcp-config`, `--no-session-persistence`) — usa a assinatura, sem chave de API.
     Só para `parado` com rótulo `andamento`/`hiato` e veredito ausente ou com mais de `SAUDE_IA_VALIDADE_DIAS`=30 dias;
     `ia_max` por rodada (padrão 30), quem leio/baixo primeiro, `SAUDE_IA_PARALELO`=2. Confiança média/alta troca o
     rótulo (`andamento` do manhwa: andamento | hiato | finalizado | cancelado) via `UPDATE` só dessa coluna. ~30–90s
     por manhwa. `POST /api/saude/{id}/ia` faz um só, na hora.
  - **IA fora do ar** (Claude Code deslogado — a sessão OAuth expira — ou limite de uso): antes da fase da IA o job
    roda `claude auth status` (não gasta uso) e, se `loggedIn` for false, nem tenta; durante a rodada, o primeiro
    `IaIndisponivel` (`ia_situacao._erro_geral`) para o resto. Fica em `ESTADO["ia_bloqueio"]`, nada é marcado como
    pesquisado. Corrige com `claude` + `/login` no PC do backend e `so_ia: true` (botão "Só IA nos parados"), que pula o
    Telegram e usa o `fonte_status` gravado.
  - **Atenção** = `saude.motivo_atencao()`, calculada na leitura (`GET /api/saude`), não gravada: sem fonte, morto,
    vazio, parado sem veredito / com IA incerta / com IA dizendo que a obra segue saindo. Hiato confirmado sai da atenção.
  - **Re-vínculo no import**: manhwa `morto`/`vazio` fica fora de `_ler_existentes` (o scraper relê o post inteiro). Se o
    post (mesmo id ou mesmo nome) aponta para um tópico **diferente**, `_persist_telegram_import` troca `notes` (e capa)
    e apaga a linha de saúde (volta a pendente); com o **mesmo** link morto conta como "já existe" (senão duplicaria).
    Resposta do import: `relinked`; da simulação: `would_relink`.
  - `PUT /api/manhwas/{id}` com `notes` diferente apaga a saúde (a próxima verificação checa o link novo); o `DELETE` também.
  - **Fonte nova** (não Telegram): ver o docstring de `fontes.py` — classe com `aceita`/`checar` registrada em
    `criar_fontes`. Download de capítulos continua só Telegram.
  - Rótulos `hiato`/`cancelado`: web, painel e app (mobile 1.6.2, `ANDAMENTO_BADGE` no `ManhwaCard`) mostram.
  - Teste: `backend/test_saude.py` (SQLite, Telegram e IA falsos).

### 3. Mobile (Expo / React Native)
- **Diretório:** `/mobile`
- **Descrição:** Aplicativo mobile cross-platform construído com **Expo SDK 54**, **React Native** e **NativeWind**. Consome a mesma API do backend via Tailscale.
- **API base:** `src/lib/api.ts` lê `EXPO_PUBLIC_API_BASE` do ambiente (com fallback para o IP Tailscale `http://100.78.119.19:8000`). Para usar em outra rede, defina `EXPO_PUBLIC_API_BASE` num `.env` na raiz de `/mobile`.
- **Rodando o mobile:** Acesse o diretório e execute `npx expo start`.

#### 📁 Estrutura Interna (`/mobile`)
```
mobile/
├── app.json                  # Configuração do Expo: ícones, splash screen, plugins, orientation
├── babel.config.js           # Configuração do Babel (necessário para NativeWind/expo-router)
├── tailwind.config.js        # Configuração do Tailwind/NativeWind
├── package.json              # Dependências do projeto mobile
└── src/
    ├── app/
    │   ├── _layout.tsx       # Layout raiz: configura Stack, StatusBar e modo imersivo
    │   └── index.tsx         # Tela principal: lista de manhwas, filtros e modais
    ├── components/
    │   ├── ManhwaCard.tsx    # Card visual de cada manhwa na lista
    │   ├── AddManhwaModal.tsx# Modal de criação/edição de manhwa
    │   └── CbzReader.tsx     # Leitor nativo de arquivos CBZ (capítulos)
    ├── lib/
    │   ├── api.ts            # BASE_URL da API (Tailscale: http://100.78.119.19:8000)
    │   ├── connectivity.ts   # checkConnectivity(): ping no servidor com timeout de 10s
    │   └── cache.ts          # Cache local de capítulos (AsyncStorage + FileSystem)
    ├── constants/
    │   └── theme.ts          # Paleta de cores (dark/light), fontes e espaçamentos
    ├── hooks/
    │   ├── use-color-scheme.ts      # Hook de detecção de tema (nativo)
    │   ├── use-color-scheme.web.ts  # Hook de detecção de tema (web)
    │   └── use-theme.ts             # Hook que retorna as cores do tema ativo
    └── types/
        └── manhwa.ts         # Interfaces TypeScript: Manhwa e CreateManhwaDto
```

#### ⚙️ Configurações Importantes
- **API Base:** `src/lib/api.ts` lê `EXPO_PUBLIC_API_BASE` com fallback para o IP Tailscale `http://100.78.119.19:8000`. Para sobrescrever, crie `mobile/.env` com `EXPO_PUBLIC_API_BASE=http://...`.
- **Tema:** cores centralizadas em `src/constants/theme.ts` — altere lá para mudar a paleta do app.
- **Tipagens:** `src/types/manhwa.ts` deve estar sincronizado com `backend/models.py` e `frontend/types/manhwa.ts` (sincronização manual, por enquanto sem pacote compartilhado).

#### 📶 Detecção de conectividade / modo offline
- **`src/lib/connectivity.ts`** exporta `checkConnectivity(): Promise<boolean>` — faz `GET ${API_BASE}/api/ping`
  com **timeout explícito de 10s** (`AbortController` + `setTimeout`). Retorna `true` só em HTTP 200; erro de
  rede, status diferente ou estouro do timeout → `false`. Nunca lança. Logs só sob `__DEV__`.
- **`GET /api/ping`** (backend, `main.py`) responde `{"status": "ok"}` sem banco e **sem token** — está em
  `PUBLIC_PATHS`, checado no início do `verify_token`. Precisa ser isento porque um 401 seria
  indistinguível de "sem conexão". Mantenha a rota trivial: qualquer I/O ali atrasa a decisão.
- **A home (`src/app/index.tsx`) roda `checkConnectivity()` no startup.** Se o ping falha, entra em offline
  direto e mostra o cache local, sem esperar o timeout (bem mais longo) do fetch da lista.
- **Offline é um estado EXPLÍCITO — não flutua sozinho.** `isOffline` só volta a `false` quando o usuário
  toca no botão "Offline/Reconectando" (`tryReconnect` → `fetchManhwas({ force: true })`) ou quando o app é
  reaberto (novo `checkConnectivity` no startup). Enquanto `isOffline` for `true`, `fetchManhwas()` sem
  `force` **nem tenta o servidor** — serve o cache local direto. Isso evita o botão piscando a cada refresh
  de tela e evita ficar pendurado em fetches que vão falhar.
- `isOfflineRef` espelha o state porque os `useCallback` (estáveis) capturariam o `isOffline` do render em
  que foram criados. Use `setOffline(v)` (atualiza ref + state juntos), nunca `setIsOffline` direto.

#### 🖥️ Modo Tela Cheia (Imersivo) — apenas no leitor CBZ
O modo imersivo (sem barra de status e sem barra de navegação) é ativado **somente ao abrir o `CbzReader`** e restaurado ao fechar. O restante do app exibe as barras normalmente.
- Implementado em `src/components/CbzReader.tsx` + `src/components/ReaderHost.tsx` + `src/lib/reader-store.ts`:
  - O leitor é renderizado **UMA vez na raiz** via `<ReaderHost/>` no `_layout.tsx`, **não** em `<Modal>` — no Android o `Modal` é janela separada e ignora os comandos de esconder barras. Telas abrem o leitor via `openReader(...)` do store; `navigateReader`/`closeReader` controlam.
  - `setStatusBarHidden(true, 'fade')` + `<StatusBar hidden={true} />` — oculta a barra de status.
  - `NavigationBar.setVisibilityAsync('hidden')` + `setBehaviorAsync('overlay-swipe')` no `useEffect` de montagem — oculta a barra inferior; o `return` restaura ao fechar.
  - Botão voltar do Android tratado via `BackHandler` (não há mais `onRequestClose`).
  - O header e o botão "voltar ao topo" usam `useSafeAreaInsets()` para não ficarem embaixo do notch/gesture bar quando visíveis.
- Usa o pacote `expo-navigation-bar` (já instalado).
- **Para alterar:** edite o `useEffect` de imersivo e o `<StatusBar>` dentro de `src/components/CbzReader.tsx`.
- **Atenção:** se criar novas telas em tela cheia, **NÃO** use `<Modal>` no Android pro modo imersivo — replique o padrão de "View na raiz" do `ReaderHost`.

#### 📌 Persistência de progresso de leitura (scroll por capítulo)
A posição de scroll dentro de um capítulo é salva tanto **local** (`AsyncStorage` via `saveLocalScroll`) quanto **no servidor** (`PUT /api/manhwas/{id}/read/{filename}/scroll`).
- **Ao abrir um capítulo**, o `CbzReader` lê os DOIS valores (local + servidor) e usa o **MAIOR**:
  - Se `local > servidor` → vai pra posição local **e empurra** ela pro servidor (enfileira via `sync-queue` se falhar).
  - Se `servidor > local` → vai pra posição do servidor e atualiza o local com esse valor.
  - **Offline** → usa só o local; o `drainQueue` envia depois (chamado no app start, foreground e sync).
- **Ao sair / trocar de capítulo**, o cleanup do `useEffect` flusha o último offset pendente (debounce de 500ms é engolido senão).
- Implementado em `src/components/CbzReader.tsx`; fila offline em `src/lib/sync-queue.ts`.

#### 🕒 Comparação de timestamps na sincronização (app offline ↔ banco)
Dado gerado offline pode chegar ao servidor **depois** de o banco já ter mudado (leitura pela web, por
exemplo). A regra é **last-write-wins pelo `updated_at`**: quem gerou o dado por último ganha, e o
`updated_at` do banco é a fonte de verdade.

**Backend** (`backend/main.py`) — `PATCH /api/manhwas/{id}/current-chapter` e
`PUT /api/manhwas/{id}/read/{filename}/scroll`:
- Os dois aceitam `updated_at` (ISO-8601) **opcional** no corpo. **Sem ele, a escrita é aplicada direto,
  como sempre foi** — é o que mantém a web (`frontend/components/CbzReader.tsx`, que não manda
  timestamp) e builds antigas do app funcionando sem alteração.
- Com ele, `_cliente_esta_velho()` compara com o `updated_at` da linha. **Empate conta como banco mais
  recente.** Timestamp malformado → `_parse_client_ts` devolve `None` → aplica sem comparar (um
  timestamp ilegível não pode custar o dado do usuário).
- Rejeição responde **HTTP 200** com `{"success": false, "reason": "stale", ...}` + o valor atual do
  banco. **Não use 409:** clientes antigos olham só o `res.ok` e um erro HTTP faria a operação voltar
  pra fila offline pra sempre.
- Ambos devolvem `updated_at` do servidor no sucesso; o `GET .../scroll` também.
- Só rejeita quando a escrita **mudaria** algo: se o valor do cliente já é o que está no banco, não há
  disputa e o fluxo normal segue.
- ⚠️ **`scroll_position == 0` nunca vence a comparação.** O `_mark_previous_chapters_read` cria
  `ChapterProgress` zerado com data de *agora*; sem essa exceção, um scroll lido offline (data mais
  velha) chegando depois seria descartado em favor do 0.
- ⚠️ **`manhwas.updated_at` é bumpado por QUALQUER edição da linha** (título, status, nota, rating),
  não só pelo `current_chapter`. Então editar um manhwa na web pode fazer uma leitura offline anterior
  ainda não sincronizada ser rejeitada. Aceitável no uso atual (1 cliente por banco, sem auth); a
  correção definitiva seria uma coluna `chapter_updated_at` dedicada — exige migração no Postgres.

**Mobile** (`mobile/src/lib/sync-queue.ts`):
- Cada operação da fila já guardava `at` (quando o dado nasceu no celular); ele vai como `updated_at`.
- Rejeição (`success: false`) → o app **adota o valor do servidor** e **tira o item da fila**. Reenviar
  um dado que já perdeu a disputa só o deixaria preso na fila pra sempre. Só falha de **rede** mantém
  o item pra próxima tentativa. `DrainResult` tem `rejected` além de `sent`/`failed`/`remaining`.
- Adoção: `adoptServerCurrentChapter()` (em `cache.ts`, reconcilia o set de lidos pro valor do servidor)
  e `saveLocalScroll(..., at)` — este carimba com o `updated_at` **do servidor**, não com `now`, senão o
  valor local venceria a próxima comparação sem merecer.
- ⚠️ **O `drainQueue` manda os scrolls ANTES dos chapterReads, de propósito.** O PATCH de
  current-chapter cria as linhas zeradas descritas acima; na ordem inversa, os scrolls da própria fila
  chegariam depois e perderiam pra elas.
- **Só o drain manda `updated_at`.** As escritas ao vivo do leitor (usuário lendo, online) são
  incondicionais: o dado acabou de nascer, é sempre o mais novo, e mandar timestamp ali só exporia
  essas escritas a diferença de relógio entre celular e servidor.
- A regra de restaurar scroll ao abrir um capítulo continua sendo **max(local, servidor)** — ver seção
  acima. Ela é deliberada (nunca perder posição de leitura) e não foi trocada por timestamp.

**Teste:** `backend/test_timestamp_sync.py` (SQLite em memória, não precisa de Postgres nem do servidor
no ar): `cd backend && venv/Scripts/python.exe test_timestamp_sync.py`.

- **❗ AVISO CRÍTICO PARA O MOBILE:** O Expo mudou. Verifique sempre o arquivo `/mobile/AGENTS.md` (e a documentação oficial da versão correta da SDK) antes de alterar rotas ou configurações.

### 4. Automação Trello ↔ Claude Code
- **Diretório:** `/automation`
- **Descrição:** Script Python (`watcher.py`) que faz polling de um board do Trello e
  orquestra o ciclo completo de uma task:
  1. Card entra em "Em Andamento" → Claude Code leve (`claude_prompt.py`, modelo
     `CLAUDE_PROMPT_MODEL`/haiku, só leitura) escolhe modelo (`sonnet`/`opus`) e
     effort (`low`-`max`) pra execução numa chamada curta e dedicada, e escreve o
     prompt final numa chamada separada (explora o repo com Read/Glob/Grep) → comenta
     no card e move pra "Em Desenvolvimento".
  2. Claude Code principal (`--permission-mode acceptEdits`, modelo/effort escolhidos
     acima) executa sozinho **direto na `BASE_BRANCH`** (sem branch por card - dava
     mais fricção que ajuda, ninguém testava antes de aprovar) → checkout +
     `git pull --ff-only` antes de começar, commita e dá push na `BASE_BRANCH` ao
     fim, move o card pra "Teste" e avisa no Telegram a cada etapa (gerando prompt /
     executando / pronto).
  3. Em "Teste": o watcher NÃO reage sozinho a comentário novo (removido a pedido do
     usuário - ele prefere reprocessar manualmente). Você arrasta o card na mão:
     de volta pra "Em Andamento" redesenha o prompt considerando o comentário e
     executa de novo retomando a mesma sessão do Claude Code; de volta direto pra "Em
     Desenvolvimento" pula o redesenho e manda o comentário como feedback cru.
  4. Card aprovado ("Concluído") → não faz nada de git (o código já está na
     `BASE_BRANCH` desde a etapa 2), só marca o card. Compatibilidade: cards criados
     ANTES dessa mudança que ainda têm uma branch própria em `state.json` continuam
     nela até serem concluídos (aí sim faz o merge, como antes) - ver
     `handle_dev()`/`handle_done()` em `watcher.py`.
  5. Se a conta bater no limite de uso do Claude Code, a automação não fica tentando
     de novo a cada poll - espera até o horário de reset (extraído da própria mensagem
     de erro) e retoma sozinha, com aviso no Telegram nos dois momentos.
  6. **Pausa preventiva** (`usage_guard.py`): antes de estourar, ao chegar em
     `USAGE_PAUSE_THRESHOLD` (padrão 80%) da janela de 5h da conta, a automação para
     de iniciar chamadas ao Claude Code (o loop do watcher e `run_claude_code()`
     esperam em passos de 60s) até o reset da janela, e retoma sozinha - `⏸️`/`▶️` no
     log e no Telegram. A utilização vem do evento `rate_limit_event` que o CLI emite
     com `--output-format stream-json --verbose` (`unifiedWindows.five_hour`, com o
     horário exato de reset) - por isso `claude_runner.py` usa stream-json, e não
     `json`. Limitação: a leitura só chega no fim de cada chamada (uma execução longa
     ainda pode passar de 80% ou bater 100%, e aí o retry reativo do item 5 segue
     sendo a rede de segurança); sem o evento (CLI antiga/API key) há um fallback
     opcional por custo acumulado (`USAGE_WINDOW_CAPACITY_USD`). Estado persistido em
     `usage_state.json`, separado do `state.json` de propósito (o watcher regrava o
     `state.json` inteiro a cada `set_card()` com a cópia que carregou no início do
     tick). Testes: `automation/test_usage_guard.py` (unittest, sem rede).
- **Ambas as chamadas ao Claude Code que exploram o repositório (rascunho do prompt e
  execução) recebem um lembrete explícito (via `--append-system-prompt`) pra usar o
  graphify em vez de grep/Read cru quando `graphify-out/graph.json` existir - mesma
  regra deste arquivo, seção "graphify" no topo. Ao adicionar uma nova chamada ao
  Claude Code nesse fluxo que tenha acesso a Read/Glob/Bash, inclua o mesmo lembrete
  (`GRAPHIFY_REMINDER`, exportado de `claude_runner.py`).
- **A execução também recebe um lembrete (`MOBILE_EAS_UPDATE_REMINDER`, mesmo arquivo)
  reforçando o procedimento de `mobile/AGENTS.md` ("Entregar via `eas update`") sempre
  que a task tocar `mobile/` com mudança só JS/TS - bumpar `APP_VERSION`, atualizar o
  `CHANGELOG.md` e rodar `eas update --branch preview` automaticamente. Se
  `mobile/AGENTS.md` mudar esse procedimento, atualize o texto do lembrete junto.
- **`eas build` é proibido na automação, em qualquer ponto do fluxo** - o usuário não
  autoriza rodar build automaticamente (custa cota do plano Expo e ele quer controlar
  quando builda). Só `eas update` é permitido, e mesmo assim só pra mudanças só-JS/TS
  (ver lembrete acima); qualquer coisa que exija `eas build` fica pendente para o
  usuário rodar manualmente. Não reintroduza um gatilho automático de build sem o
  usuário pedir explicitamente.
- **Arquivos principais:** `watcher.py` (loop principal), `trello_client.py` (API do
  Trello, com retry automático), `claude_prompt.py`, `claude_runner.py` (chama o CLI
  `claude`, com retry/espera automática em limite de uso), `git_ops.py`,
  `telegram_notify.py`, `state.py` (estado local em `state.json`, não versionado -
  por card: branch, session_id, model/effort escolhidos, áreas alteradas; e o estado
  da janela de uso em `usage_state.json`), `usage_guard.py` (pausa preventiva por
  uso, item 6 acima),
  `proc_utils.py` (resolve o caminho completo de `claude`/`git` antes de chamar
  subprocess), `logging_setup.py` (configura logging pro console + arquivo).
- **Erros de rede e credenciais nos logs:** `logging_setup.RedactingFormatter` redige `key=`/`token=` e `/bot<token>/` como `***` na linha final (mensagem + traceback), então nenhum log leva token. `trello_client.py` converte `ConnectionError`/`Timeout` em `TrelloNetworkError` (WARNING curto, sem traceback); `watcher.py` trata isso como falha transitória (WARNING, sem Telegram, backoff do polling até `NETWORK_BACKOFF_MAX_SECONDS`, padrão 300s, e volta ao normal no 1º sucesso); o mesmo backoff vale pra resolução das listas na inicialização (`main()`), que antes derrubava o processo sem rede. `telegram_notify.py` loga WARNING curto em falha de conexão. Erros inesperados continuam `ERROR` com traceback. Em POST/PUT o `trello_client.py` manda os parâmetros no corpo JSON (só `key`/`token` na query): comentário com o prompt inteiro na query string dava `414 Request-URI Too Large`; `comment_card()` também corta o texto em 16384 caracteres (limite do Trello).
- **Logging:** `logging_setup.py` centraliza a configuração - stdlib `logging`, sem
  dependência nova. `watcher.py` chama `logging_setup.setup_logging()` antes de
  qualquer outro import do projeto; os demais módulos pegam um logger filho com
  `get_logger(__name__)`. Grava em DOIS lugares ao mesmo tempo: console (nível INFO) e
  um arquivo com timestamp em `automation/logs/<data>_<hora>.log` (nível DEBUG, com
  `RotatingFileHandler`: 10MB por arquivo, máximo 5 arquivos - não versionado, ver
  `.gitignore`). A função `log()` do `watcher.py` continua existindo como wrapper fino
  de `logger.info()`, pra não quebrar as chamadas já espalhadas pelo arquivo. Convenção
  de nível: `DEBUG` pra detalhe de troubleshooting (IDs de card, session_id, comandos
  resolvidos), `INFO` pro fluxo normal, `WARNING` pra situação degradada mas
  recuperável (bloqueio de branch, timeout, rate limit, falha de push), `ERROR` pra
  exceção/falha real (com `exc_info=True` ou `logger.exception()` quando há traceback).
- **Configuração:** `automation/.env` (não versionado — copie de `.env.example`).
  Passo a passo completo em `automation/SETUP.md`.
- **Roda local**, disparado manualmente via `iniciaAutomation.bat` (não sobe pra
  produção nem é iniciado automaticamente com o Windows). O processo não recarrega
  código sozinho - se você fizer merge/checkout de outra branch com ele já rodando,
  precisa reiniciar pra pegar o código novo (a versão rodando aparece no log/Telegram
  de início, como `branch@commit`).
- Se for mexer nesse fluxo (novos estágios, outro board, outra forma de build),
  atualize `automation/SETUP.md` junto.

---

## 🔍 Como se Orientar (Instruções para Agentes)

Sempre que você for iniciar uma nova tarefa neste projeto, siga este fluxo:

1. **Nunca trabalhe direto em cima da `main`.** Antes de qualquer alteração, rode
   `git branch --show-current`:
   - Se estiver em `main`, crie e faça checkout numa branch nova com **nome
     genérico, sem relação com a task** (ex: `agent-work`) antes de tocar em
     qualquer arquivo - evita commitar direto em `main` e ter que resolver
     conflito depois com outra branch em andamento (ex: uma branch de card da
     automação Trello, seção 4 abaixo).
   - Se já estiver em outra branch (de card da automação, ou uma branch genérica
     de uma sessão anterior como `agent-work`), **não crie outra** - continue
     trabalhando nela.
2. **Leia este arquivo** (`AGENT_INSTRUCTIONS.md`) para entender o panorama do projeto.
3. **Leia o `README.md` principal** na raiz do repositório para detalhes de instalação e endpoints.
4. **Leia os `README.md` e `AGENTS.md` locais:**
   - Se for trabalhar no mobile, **LEIA obrigatoriamente** o `/mobile/AGENTS.md` e o `/mobile/README.md`.
5. **Respeite a comunicação:** Modificações no modelo de dados do Backend (`/backend/models.py`) devem ser refletidas nos tipos do Frontend (`/frontend/types/manhwa.ts`) e do Mobile.
6. **Utilize o Terminal com Sabedoria:** Para iniciar os serviços, utilize os arquivos `.bat` na raiz (ex: `iniciaBack.bat` e `iniciaFront.bat`) caso já estejam configurados.

## 🎯 Próximos Passos (Para a IA)
Ao receber um prompt do usuário pedindo uma alteração, analise se a alteração afeta:
- Apenas a interface de uma plataforma (modifique apenas a respectiva pasta).
- A lógica de negócios (modifique o backend e garanta que os clientes `frontend` e `mobile` não quebrem com novos campos ou retornos diferentes).
- Se a task chegou via automação do Trello (`/automation`), o prompt já foi escrito por outra sessão do Claude Code a partir do card — ainda assim, siga as mesmas convenções abaixo e sempre feche com um commit.

**Boas práticas de código neste repositório:**
- Frontend e Mobile compartilham a mesma paleta de cores e estilo visual (Tailwind/NativeWind).
- Respeite as tipagens estritas em TypeScript.
- No Backend, documente novos endpoints via tipagem do Pydantic/FastAPI, que gera o Swagger em `/docs`.
- Todo novo ponto que insere em `chapter_progress` deve chamar `_remover_duplicatas_progress()` depois do `db.add` (ver "🧹 No máximo um `ChapterProgress`").

---

## 📝 Manutenção deste Arquivo (Obrigatório para Agentes)

**Sempre que você realizar uma alteração significativa no projeto, você DEVE atualizar este arquivo** (`AGENT_INSTRUCTIONS.md`) para refletir o que mudou.

### Como editar este arquivo corretamente

1. **Localize o trecho correspondente:** Identifique qual seção do arquivo descreve a parte do projeto que você alterou (ex: seção `### 1. Backend` se mexeu no backend).
2. **Edite apenas o bloco relevante:** Não reescreva o arquivo inteiro. Altere somente o parágrafo, bullet point ou subseção que ficou desatualizado.
3. **Siga o padrão existente:** Use o mesmo estilo de formatação Markdown (bullets com `-`, negrito para termos-chave, emojis de aviso para alertas críticos como `❗`).
4. **Se criar algo novo** (novo módulo, novo script, nova pasta importante), **adicione uma subseção** nova seguindo o modelo das seções existentes.
5. **Documente o que mudou no final**, adicionando um bullet na seção `🎯 Próximos Passos` se a mudança introduzir um novo padrão ou responsabilidade.

### Exemplo de fluxo

> Você adicionou um novo endpoint no backend e criou um novo arquivo `auth.py`.  
> → Vá até a seção `### 1. Backend > Arquivos principais` e adicione `auth.py` na lista com uma descrição.  
> → Se isso quebrar alguma convenção antiga, atualize a seção `🎯 Próximos Passos`.

---

Bom trabalho! 🚀
