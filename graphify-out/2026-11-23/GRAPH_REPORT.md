# Graph Report - Manhwa  (2026-11-23)

## Corpus Check
- 131 files · ~117,439 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: (none) 5, .bat 5, .gz 3)

## Summary
- 1540 nodes · 3296 edges · 104 communities (65 shown, 39 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 121 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3b3cf15c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- reader-store.ts
- saude.py
- background-download.ts
- Expo App Config (app.json)
- mobile/package.json
- Project Architecture Docs
- cache.ts
- Frontend Dependencies
- Frontend TS Config
- index.tsx
- painel/package.json
- Mobile Package Scripts
- test_timestamp_sync.py
- src/components/CbzReader.tsx
- test_telegram_import.py
- _run_once
- downloads.tsx
- Mobile TS Config
- TrelloClient
- usage_guard.py
- reset-project.js
- TelegramManhwaScraper
- test_chapter_progress_dedup.py
- Graphify Project Pointers
- Instruções para Agentes 🤖
- Frontend ESLint Config
- Next.js Config
- Frontend Tailwind Config
- 🤖 Automação Trello ↔ Claude Code
- withNotifeeForegroundServiceType.js
- test_cbz_pages.py
- test_delete_ignora_import.py
- sync-queue.ts
- update_scroll
- record_call
- ref_react
- test_auto_mark_read.py
- backend/README.md
- watcher.py
- database.py
- git_ops.py
- review_all_manhwas
- logging_setup.py
- 3. Mobile (Expo / React Native)
- compilerOptions
- Arquitetura do app (mobile)
- json
- main.py
- state.py
- log_error
- dependencies
- init_db.py
- README.md
- _pasta_existente
- expo-system-ui@~6.0.9
- jszip@^3.10.1
- react-native-screens@~4.16.0
- Manhwa Tracker — Mobile
- frontend/app/layout.tsx
- theme.ts
- downloadChapter
- Backend Python requirements
- models.py
- Manhwa
- tempfile
- AsyncSession
- react-native-svg@15.12.1
- CLAUDE.md
- .claude/CLAUDE.md
- _mark_previous_chapters_read
- delete_manhwa
- test_review_all_partial.py
- 📚 Manhwa Tracker
- Painel de controle
- Arquitetura do app mobile (leitura offline)
- painel/.eslintrc.json
- FakeClient
- expo-file-system
- expo-splash-screen@~31.0.13
- devDependencies
- expo-glass-effect@~0.1.10
- nativewind@^2.0.11
- title_utils.py
- react@19.1.0
- expo-font@~14.0.11
- expo-linking@~8.0.12
- @react-navigation/elements@^2.9.10
- react-native-reanimated@~4.1.1
- @react-navigation/native@^7.1.8
- expo-router
- @react-navigation/bottom-tabs@^7.4.0
- expo-status-bar
- @notifee/react-native
- react-dom@19.1.0
- @react-native-async-storage/async-storage
- react-native-worklets@0.5.1

## God Nodes (most connected - your core abstractions)
1. `Manhwa` - 63 edges
2. `CbzReader()` - 27 edges
3. `handle_dev()` - 24 edges
4. `Changelog (mobile)` - 23 edges
5. `TelegramManhwaScraper` - 22 edges
6. `TrelloClient` - 20 edges
7. `ChapterProgress` - 20 edges
8. `ManhwaSaude` - 18 edges
9. `rodar()` - 18 edges
10. `parte_job()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Leitor .cbz integrado (web e mobile)` --semantically_similar_to--> `Leitor (CbzReader + reader-store + ReaderHost)`  [INFERRED] [semantically similar]
  README.md → mobile/AGENTS.md
- `Modo Tela Cheia (Imersivo) no Leitor CBZ` --semantically_similar_to--> `Leitor (CbzReader + reader-store + ReaderHost)`  [INFERRED] [semantically similar]
  AGENT_INSTRUCTIONS.md → mobile/AGENTS.md
- `Persistência de progresso de leitura (scroll por capítulo)` --semantically_similar_to--> `Leitor (CbzReader + reader-store + ReaderHost)`  [INFERRED] [semantically similar]
  AGENT_INSTRUCTIONS.md → mobile/AGENTS.md
- `8. Troubleshooting rápido` --references--> `resolve_command()`  [INFERRED]
  automation/SETUP.md → automation/proc_utils.py
- `📚 Manhwa Tracker` --references--> `Manhwa Tracker Backend (setup e endpoints)`  [EXTRACTED]
  README.md → backend/README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Manhwa Tracker three-part architecture (backend, frontend, mobile)** — agent_instructions_backend, agent_instructions_frontend, agent_instructions_mobile [EXTRACTED 1.00]
- **EAS OTA delivery flow (versioning, native build, changelog)** — mobile_agents_versioning_ota, mobile_agents_native_build, mobile_agents_eas_update_delivery, mobile_changelog [INFERRED 0.85]
- **Mobile offline reading pipeline (download, cache, reader, sync-queue)** — mobile_agents_download, mobile_agents_cache, mobile_agents_reader, mobile_agents_sync_queue [INFERRED 0.85]

## Communities (104 total, 39 thin omitted)

### Community 0 - "reader-store.ts"
Cohesion: 0.26
Nodes (12): ReaderHost(), closeReader(), emit(), getState(), listeners, navigateReader(), openReader(), ReaderFile (+4 more)

### Community 1 - "saude.py"
Cohesion: 0.07
Nodes (30): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, ManhwaSaude, aplicar_veredito(), classificar(), esperar() (+22 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (35): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+27 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo-build-properties@~1.0.10, expo-constants@~18.0.13, expo-device@~8.0.10, expo-network@~8.0.8, expo-symbols@~1.0.8, main, name, private (+6 more)

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.09
Nodes (53): ManhwaCard(), addReads(), adoptServerCurrentChapter(), applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterNumberFor() (+45 more)

### Community 7 - "Frontend Dependencies"
Cohesion: 0.07
Nodes (38): dependencies, axios@^1.6.2, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16 (+30 more)

### Community 8 - "Frontend TS Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 9 - "index.tsx"
Cohesion: 0.13
Nodes (24): lucide-react-native@^1.16.0, react-native@0.81.5, RowInfo, Checkbox, FilterId, FILTERS, Home(), styles (+16 more)

### Community 10 - "painel/package.json"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16, eslint@^8.56.0 (+28 more)

### Community 11 - "Mobile Package Scripts"
Cohesion: 0.29
Nodes (7): scripts, android, ios, lint, reset-project, start, web

### Community 12 - "test_timestamp_sync.py"
Cohesion: 0.33
Nodes (7): cenarios(), check(), forcar_updated_at(), forcar_updated_at_scroll(), get_scroll(), ler_manhwa(), rodar()

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.06
Nodes (47): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios(), newScrollToken() (+39 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.15
Nodes (15): check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco(), main_async(), preparar_banco() (+7 more)

### Community 15 - "_run_once"
Cohesion: 0.11
Nodes (13): _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit(), _parse_stream_json(), _parse_usage_limit_reset(), run_claude_code(), _run_once() (+5 more)

### Community 16 - "downloads.tsx"
Cohesion: 0.16
Nodes (18): expo-image@~3.0.11, buildRow(), Downloads(), formatBytes(), poolMap(), resolveCoverUri(), Unit, getLocalCoverUri() (+10 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 19 - "usage_guard.py"
Cohesion: 0.11
Nodes (6): network_reason(), send_telegram_message(), ParseThresholdTests, _build_session(), describe_config(), parse_threshold()

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 21 - "TelegramManhwaScraper"
Cohesion: 0.08
Nodes (6): carregar_amostra(), LegacyScraper, main(), medir(), classify_telegram_error(), TelegramManhwaScraper

### Community 22 - "test_chapter_progress_dedup.py"
Cohesion: 0.14
Nodes (10): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), ChapterProgress, check(), estado(), linha(), novo_banco() (+2 more)

### Community 24 - "Instruções para Agentes 🤖"
Cohesion: 0.29
Nodes (6): Como editar este arquivo corretamente, 🔍 Como se Orientar (Instruções para Agentes), Exemplo de fluxo, Instruções para Agentes 🤖, 📝 Manutenção deste Arquivo (Obrigatório para Agentes), 🎯 Próximos Passos (Para a IA)

### Community 28 - "🤖 Automação Trello ↔ Claude Code"
Cohesion: 0.18
Nodes (10): 0. Antes de começar — checklist rápido no seu terminal, 1. Ajustar as listas do Trello, 2. Credenciais do Trello, 3. Bot do Telegram (avisos), 4. Configurar o `.env`, 5. Rodar, 6. Uso no dia a dia, 7. Limitações conhecidas (v1) (+2 more)

### Community 30 - "test_cbz_pages.py"
Cohesion: 0.18
Nodes (15): dimensoes_imagem(), dimensoes_paginas(), _jpeg(), listar_paginas(), _medir(), _valido(), bmp(), check() (+7 more)

### Community 31 - "test_delete_ignora_import.py"
Cohesion: 0.27
Nodes (7): lifespan(), apagar(), check(), existe(), ler(), novo(), rodar()

### Community 34 - "sync-queue.ts"
Cohesion: 0.16
Nodes (19): RootLayout(), setupDownloadNotificationPress(), clearLocalScrollFor(), getLocalScrollEntry(), loadScrollMap(), saveLocalScroll(), saveScrollMap(), ChapterReadOp (+11 more)

### Community 36 - "update_scroll"
Cohesion: 0.14
Nodes (13): _cliente_esta_velho(), get_manhwas(), _ordem(), _iso_utc(), _parse_client_ts(), ScrollUpdate, _to_utc(), update_current_chapter() (+5 more)

### Community 37 - "record_call"
Cohesion: 0.08
Nodes (17): load_usage(), save_usage(), apply(), ApplyCallAndThresholdTests, ExtractFiveHourWindowTests, FakeClock, GuardFlowTestCase, PauseResumeTests (+9 more)

### Community 38 - "ref_react"
Cohesion: 0.07
Nodes (61): Home(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), ANDAMENTO_BADGE, CbzFile, ManhwaCard() (+53 more)

### Community 40 - "test_auto_mark_read.py"
Cohesion: 0.23
Nodes (6): _preencher_lidos(), check(), criar_cbz(), lidos(), registros(), rodar()

### Community 41 - "backend/README.md"
Cohesion: 0.36
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 42 - "watcher.py"
Cohesion: 0.11
Nodes (11): redact(), resolve_list_ids(), TrelloNetworkError, card_url(), _describe_network_error(), _extract_objective(), log(), main() (+3 more)

### Community 43 - "database.py"
Cohesion: 0.12
Nodes (6): _connect_with_retry(), _safe_close(), check(), FakeDialect, main(), tenta()

### Community 44 - "git_ops.py"
Cohesion: 0.16
Nodes (19): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+11 more)

### Community 45 - "review_all_manhwas"
Cohesion: 0.11
Nodes (11): get_db(), is_connection_closed_error(), is_transient_db_error(), safe_rollback(), _buscar_titulos_existentes(), download_all_manhwas(), _persist_sync_updates(), review_all_manhwas() (+3 more)

### Community 46 - "logging_setup.py"
Cohesion: 0.13
Nodes (7): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft, get_logger(), RedactingFormatter, setup_logging()

### Community 47 - "3. Mobile (Expo / React Native)"
Cohesion: 0.18
Nodes (11): 1. Backend (FastAPI / Python), 2. Frontend (Next.js / React Web), 3. Mobile (Expo / React Native), 4. Automação Trello ↔ Claude Code, 🕒 Comparação de timestamps na sincronização (app offline ↔ banco), ⚙️ Configurações Importantes, 📶 Detecção de conectividade / modo offline, 📁 Estrutura Interna (`/mobile`) (+3 more)

### Community 48 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 49 - "Arquitetura do app (mobile)"
Cohesion: 0.20
Nodes (10): Arquitetura do app (mobile), Cache local / leitura (`src/lib/cache.ts`), 🚨 Contrato do foreground service (`registerForegroundService`) — LER antes de mexer, Download (`src/lib/download-manager.ts` + `background-download.ts`), Entregar via `eas update` (autorizado pro Claude), Fila offline (`src/lib/sync-queue.ts`), Leitor (`src/components/CbzReader.tsx` + `src/lib/reader-store.ts` + `ReaderHost.tsx`), Nativo / build (+2 more)

### Community 50 - "json"
Cohesion: 0.19
Nodes (7): _manual_path_search(), resolve_command(), _cli(), cli_disponivel(), interpretar_saida(), montar_prompt(), verificar()

### Community 51 - "main.py"
Cohesion: 0.09
Nodes (16): create_manhwa(), _env_int(), get_telegram_scraper(), import_from_telegram(), _ler_banco_para_simulacao(), listar_ignorados(), Manhwa, ManhwaBase (+8 more)

### Community 52 - "state.py"
Cohesion: 0.26
Nodes (9): _default_state(), get_card(), load(), _read_json(), save(), set_card(), _write_json(), handle_done() (+1 more)

### Community 53 - "log_error"
Cohesion: 0.17
Nodes (3): log_error(), unhandled_exception_handler(), verify_token()

### Community 54 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, expo@~54.0.0, expo-navigation-bar@~5.0.10, expo-updates@~29.0.17, expo-web-browser@~15.0.11, react-native-gesture-handler@~2.28.0, react-native-safe-area-context@~5.6.2, react-native-web@~0.21.0 (+9 more)

### Community 55 - "init_db.py"
Cohesion: 0.25
Nodes (5): create_tables(), drop_tables(), check_database_connection(), initialize_database(), main()

### Community 56 - "README.md"
Cohesion: 0.20
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup, Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão)

### Community 57 - "_pasta_existente"
Cohesion: 0.24
Nodes (6): _curar_pasta_download(), download_one_manhwa(), _manhwa_download_dir(), _pasta_do_manhwa(), _pasta_existente(), _renomear_pasta_download()

### Community 61 - "Manhwa Tracker — Mobile"
Cohesion: 0.33
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Mobile, Rodando em dev, Rotas, Setup

### Community 62 - "frontend/app/layout.tsx"
Cohesion: 0.20
Nodes (3): inter, metadata, metadata

### Community 63 - "theme.ts"
Cohesion: 0.18
Nodes (6): BottomTabInset, Colors, Fonts, MaxContentWidth, Spacing, ThemeColor

### Community 64 - "downloadChapter"
Cohesion: 0.20
Nodes (10): chapterDir(), downloadChapter(), getLocalChapter(), pageFile(), createLimiter(), Limiter, retryUnlessTimeout(), runPages() (+2 more)

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 66 - "models.py"
Cohesion: 0.22
Nodes (3): run(), snapshot(), _pasta()

### Community 67 - "Manhwa"
Cohesion: 0.19
Nodes (9): update_manhwa(), Manhwa, check(), criar_pasta(), novo_manhwa(), pasta(), renomear(), rodar() (+1 more)

### Community 69 - "tempfile"
Cohesion: 0.29
Nodes (6): check(), recusado(), rodar(), check(), rodar(), total_no_banco()

### Community 70 - "AsyncSession"
Cohesion: 0.10
Nodes (13): _buscar_progress(), _cbz_path(), download_cbz_file(), get_cbz_info(), get_cbz_page(), get_manhwa(), get_scroll(), list_manhwa_files() (+5 more)

### Community 74 - "_mark_previous_chapters_read"
Cohesion: 0.20
Nodes (5): _extract_chapter_number(), _list_cbz_files_async(), _mark_previous_chapters_read(), _remover_duplicatas_progress(), _scan_cbz_files()

### Community 75 - "delete_manhwa"
Cohesion: 0.21
Nodes (6): delete_manhwa(), restaurar_ignorado(), add_ignore(), mudar(), _alterar_ignore(), remove_ignore()

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.12
Nodes (12): BareScraper, check(), FakeFilenameAttr, FakeMessage, FakeScraper, instalar_scraper_falso(), ler_banco(), main_async() (+4 more)

### Community 78 - "📚 Manhwa Tracker"
Cohesion: 0.16
Nodes (13): Backend (FastAPI / Python), Frontend (Next.js / React Web), Manhwa Tracker Architecture Overview, fastapi==0.109.0, API Endpoints (resumido), API (resumo), Autor, Estrutura do Projeto (+5 more)

### Community 79 - "Painel de controle"
Cohesion: 0.50
Nodes (3): Abas, Painel de controle, Regras

### Community 80 - "Arquitetura do app mobile (leitura offline)"
Cohesion: 0.19
Nodes (6): Mobile (Expo / React Native), Arquitetura do app mobile (leitura offline), Expo SDK 54 (mobile), mobile/CLAUDE.md (aponta para AGENTS.md), Welcome to your Expo app (README starter), Leitor .cbz integrado (web e mobile)

### Community 85 - "devDependencies"
Cohesion: 0.13
Nodes (13): { defineConfig }, expoConfig, devDependencies, eslint@^9.0.0, eslint-config-expo@~10.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2 (+5 more)

### Community 88 - "title_utils.py"
Cohesion: 0.09
Nodes (21): _ids_mortos(), _ler_existentes(), _ler_mortos(), _marcar_como_existente(), _motivo_existente(), _motivo_morto(), _persist_telegram_import(), _resumo_simulacao() (+13 more)

## Knowledge Gaps
- **11 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 585 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **39 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Manhwa` connect `Manhwa` to `saude.py`, `models.py`, `update_scroll`, `tempfile`, `AsyncSession`, `test_auto_mark_read.py`, `_mark_previous_chapters_read`, `delete_manhwa`, `test_timestamp_sync.py`, `review_all_manhwas`, `test_review_all_partial.py`, `test_telegram_import.py`, `main.py`, `TelegramManhwaScraper`, `test_chapter_progress_dedup.py`, `title_utils.py`, `test_delete_ignora_import.py`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Are the 34 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 34 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07474747474747474 - nodes in this community are weakly interconnected._
- **Why does `rodar()` connect `test_chapter_progress_dedup.py` to `Manhwa`, `update_scroll`, `tempfile`, `AsyncSession`, `_mark_previous_chapters_read`, `json`, `state.py`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `handle_dev()` (e.g. with `TrelloClient` and `.comment_card()`) actually correct?**
  _`handle_dev()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `background-download.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.09957325746799431 - nodes in this community are weakly interconnected._