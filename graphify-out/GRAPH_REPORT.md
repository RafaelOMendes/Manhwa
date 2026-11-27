# Graph Report - Manhwa  (2026-11-26)

## Corpus Check
- 131 files · ~118,336 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: (none) 5, .bat 5, .gz 3)

## Summary
- 1552 nodes · 3326 edges · 99 communities (59 shown, 40 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 124 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1ef18fa6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_saude.py
- saude.py
- background-download.ts
- Expo App Config (app.json)
- dependencies
- Project Architecture Docs
- cache.ts
- Frontend Dependencies
- Frontend TS Config
- index.tsx
- painel/package.json
- Mobile Package Scripts
- downloadChapter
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
- test_timestamp_sync.py
- record_call
- ref_react
- test_auto_mark_read.py
- backend/README.md
- watcher.py
- database.py
- git_ops.py
- main.py
- network.ts
- 3. Mobile (Expo / React Native)
- compilerOptions
- Arquitetura do app (mobile)
- bench_review_parallelism.py
- _list_cbz_files_async
- os
- log_error
- mobile/package.json
- extract_five_hour_window
- README.md
- _pasta_existente
- _resumo_simulacao
- eslint.config.js
- Manhwa Tracker — Mobile
- frontend/app/layout.tsx
- theme.ts
- expo-build-properties@~1.0.10
- Backend Python requirements
- expo-constants@~18.0.13
- expo-network@~8.0.8
- expo-navigation-bar
- get
- react@19.1.0
- CLAUDE.md
- .claude/CLAUDE.md
- expo-updates@~29.0.17
- title_utils.py
- test_review_all_partial.py
- 📚 Manhwa Tracker
- Painel de controle
- Arquitetura do app mobile (leitura offline)
- painel/.eslintrc.json
- expo-web-browser@~15.0.11
- react-native-screens@~4.16.0
- expo-splash-screen@~31.0.13
- devDependencies
- react-native-web@~0.21.0
- nativewind@^2.0.11
- normalize_title
- tailwindcss@^3.3.2
- @react-navigation/elements@^2.9.10
- @react-navigation/native@^7.1.8
- @react-navigation/bottom-tabs@^7.4.0
- expo-status-bar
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

## Communities (99 total, 40 thin omitted)

### Community 0 - "test_saude.py"
Cohesion: 0.14
Nodes (17): saude_listar(), ManhwaSaude, esperar(), iniciar(), check(), contar_manhwas(), dias(), FakeScraper (+9 more)

### Community 1 - "saude.py"
Cohesion: 0.07
Nodes (25): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, _cli(), cli_disponivel(), _erro_geral(), esta_logado() (+17 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (36): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+28 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, expo-device@~8.0.10, expo-font@~14.0.11, expo-glass-effect@~0.1.10, expo-symbols@~1.0.8, expo-system-ui@~6.0.9, @notifee/react-native@^9.1.8, react-native-gesture-handler@~2.28.0 (+10 more)

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.10
Nodes (48): applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterNumberFor(), cleanupCorrupted(), cleanupExpired(), cleanupOrphanedStorage() (+40 more)

### Community 7 - "Frontend Dependencies"
Cohesion: 0.07
Nodes (38): dependencies, axios@^1.6.2, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16 (+30 more)

### Community 8 - "Frontend TS Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 9 - "index.tsx"
Cohesion: 0.14
Nodes (20): lucide-react-native@^1.16.0, react-native@0.81.5, Checkbox, FilterId, FILTERS, Home(), styles, AddManhwaModal() (+12 more)

### Community 10 - "painel/package.json"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16, eslint@^8.56.0 (+28 more)

### Community 11 - "Mobile Package Scripts"
Cohesion: 0.29
Nodes (7): scripts, android, ios, lint, reset-project, start, web

### Community 12 - "downloadChapter"
Cohesion: 0.20
Nodes (9): chapterDir(), downloadChapter(), pageFile(), createLimiter(), Limiter, retryUnlessTimeout(), runPages(), TimeoutError (+1 more)

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.05
Nodes (59): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios(), newScrollToken() (+51 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.15
Nodes (15): check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco(), main_async(), preparar_banco() (+7 more)

### Community 15 - "_run_once"
Cohesion: 0.09
Nodes (17): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft, _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit() (+9 more)

### Community 16 - "downloads.tsx"
Cohesion: 0.17
Nodes (21): expo-image@~3.0.11, buildRow(), resolveCoverUri(), RowInfo, Unit, ANDAMENTO_BADGE, CbzFile, ManhwaCard() (+13 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 19 - "usage_guard.py"
Cohesion: 0.09
Nodes (6): get_logger(), RedactingFormatter, setup_logging(), FakeClock, ParseThresholdTests, parse_threshold()

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 22 - "test_chapter_progress_dedup.py"
Cohesion: 0.09
Nodes (15): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), run(), snapshot(), ChapterProgress, Manhwa, _pasta() (+7 more)

### Community 24 - "Instruções para Agentes 🤖"
Cohesion: 0.29
Nodes (6): Como editar este arquivo corretamente, 🔍 Como se Orientar (Instruções para Agentes), Exemplo de fluxo, Instruções para Agentes 🤖, 📝 Manutenção deste Arquivo (Obrigatório para Agentes), 🎯 Próximos Passos (Para a IA)

### Community 28 - "🤖 Automação Trello ↔ Claude Code"
Cohesion: 0.13
Nodes (12): _manual_path_search(), resolve_command(), 0. Antes de começar — checklist rápido no seu terminal, 1. Ajustar as listas do Trello, 2. Credenciais do Trello, 3. Bot do Telegram (avisos), 4. Configurar o `.env`, 5. Rodar (+4 more)

### Community 30 - "test_cbz_pages.py"
Cohesion: 0.18
Nodes (15): dimensoes_imagem(), dimensoes_paginas(), _jpeg(), listar_paginas(), _medir(), _valido(), bmp(), check() (+7 more)

### Community 31 - "test_delete_ignora_import.py"
Cohesion: 0.15
Nodes (11): delete_manhwa(), listar_ignorados(), restaurar_ignorado(), apagar(), check(), existe(), ler(), novo() (+3 more)

### Community 34 - "sync-queue.ts"
Cohesion: 0.15
Nodes (20): expo-router@~6.0.23, RootLayout(), setupDownloadNotificationPress(), addReads(), adoptServerCurrentChapter(), markReadThroughLocal(), saveLocalScroll(), ChapterReadOp (+12 more)

### Community 36 - "test_timestamp_sync.py"
Cohesion: 0.07
Nodes (26): _buscar_progress(), _cliente_esta_velho(), download_cbz_file(), get_manhwas(), _ordem(), get_scroll(), _iso_utc(), _mark_previous_chapters_read() (+18 more)

### Community 37 - "record_call"
Cohesion: 0.13
Nodes (12): apply(), ApplyCallAndThresholdTests, GuardFlowTestCase, PauseResumeTests, rate_limit_info(), apply_call(), describe_config(), _fmt_pct() (+4 more)

### Community 38 - "ref_react"
Cohesion: 0.07
Nodes (61): Home(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), ANDAMENTO_BADGE, CbzFile, ManhwaCard() (+53 more)

### Community 40 - "test_auto_mark_read.py"
Cohesion: 0.16
Nodes (10): list_manhwa_files(), _preencher_lidos(), check(), criar_cbz(), lidos(), registros(), rodar(), check() (+2 more)

### Community 41 - "backend/README.md"
Cohesion: 0.36
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 42 - "watcher.py"
Cohesion: 0.10
Nodes (18): network_reason(), redact(), get_card(), set_card(), send_telegram_message(), resolve_list_ids(), TrelloNetworkError, card_url() (+10 more)

### Community 43 - "database.py"
Cohesion: 0.07
Nodes (14): _connect_with_retry(), create_tables(), drop_tables(), get_db(), is_connection_closed_error(), is_transient_db_error(), _safe_close(), check_database_connection() (+6 more)

### Community 44 - "git_ops.py"
Cohesion: 0.16
Nodes (19): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+11 more)

### Community 45 - "main.py"
Cohesion: 0.06
Nodes (28): safe_rollback(), log_error(), _buscar_titulos_existentes(), create_manhwa(), download_all_manhwas(), _env_int(), get_telegram_scraper(), _ids_mortos() (+20 more)

### Community 46 - "network.ts"
Cohesion: 0.27
Nodes (9): Downloads(), formatBytes(), poolMap(), canDetectConnection(), ConnectionKind, ExpoNetworkModule, getConnectionKind(), getModule() (+1 more)

### Community 47 - "3. Mobile (Expo / React Native)"
Cohesion: 0.18
Nodes (11): 1. Backend (FastAPI / Python), 2. Frontend (Next.js / React Web), 3. Mobile (Expo / React Native), 4. Automação Trello ↔ Claude Code, 🕒 Comparação de timestamps na sincronização (app offline ↔ banco), ⚙️ Configurações Importantes, 📶 Detecção de conectividade / modo offline, 📁 Estrutura Interna (`/mobile`) (+3 more)

### Community 48 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 49 - "Arquitetura do app (mobile)"
Cohesion: 0.20
Nodes (10): Arquitetura do app (mobile), Cache local / leitura (`src/lib/cache.ts`), 🚨 Contrato do foreground service (`registerForegroundService`) — LER antes de mexer, Download (`src/lib/download-manager.ts` + `background-download.ts`), Entregar via `eas update` (autorizado pro Claude), Fila offline (`src/lib/sync-queue.ts`), Leitor (`src/components/CbzReader.tsx` + `src/lib/reader-store.ts` + `ReaderHost.tsx`), Nativo / build (+2 more)

### Community 50 - "bench_review_parallelism.py"
Cohesion: 0.21
Nodes (4): carregar_amostra(), LegacyScraper, main(), medir()

### Community 51 - "_list_cbz_files_async"
Cohesion: 0.33
Nodes (3): _extract_chapter_number(), _list_cbz_files_async(), _scan_cbz_files()

### Community 52 - "os"
Cohesion: 0.24
Nodes (8): _default_state(), load(), load_usage(), _read_json(), save(), save_usage(), _write_json(), _clear_pause()

### Community 54 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo@~54.0.0, expo-file-system@~19.0.22, expo-linking@~8.0.12, jszip@^3.10.1, react-native-reanimated@~4.1.1, main, name, private (+6 more)

### Community 56 - "README.md"
Cohesion: 0.20
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup, Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão)

### Community 57 - "_pasta_existente"
Cohesion: 0.16
Nodes (13): _curar_pasta_download(), download_one_manhwa(), _manhwa_download_dir(), _pasta_do_manhwa(), _pasta_existente(), _renomear_pasta_download(), check(), criar_pasta() (+5 more)

### Community 58 - "_resumo_simulacao"
Cohesion: 0.33
Nodes (3): _resumo_simulacao(), _titulo_final(), title_parts_keys()

### Community 59 - "eslint.config.js"
Cohesion: 0.33
Nodes (4): { defineConfig }, expoConfig, eslint-config-expo@~10.0.0, eslint-config-expo

### Community 61 - "Manhwa Tracker — Mobile"
Cohesion: 0.33
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Mobile, Rodando em dev, Rotas, Setup

### Community 62 - "frontend/app/layout.tsx"
Cohesion: 0.20
Nodes (3): inter, metadata, metadata

### Community 63 - "theme.ts"
Cohesion: 0.18
Nodes (6): BottomTabInset, Colors, Fonts, MaxContentWidth, Spacing, ThemeColor

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 70 - "get"
Cohesion: 0.10
Nodes (12): _cbz_path(), get_cbz_info(), get_cbz_page(), get_manhwa(), lifespan(), ping(), root(), saude_status() (+4 more)

### Community 75 - "title_utils.py"
Cohesion: 0.27
Nodes (5): add_ignore(), mudar(), _alterar_ignore(), _fix_chars(), is_noise_line()

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.09
Nodes (13): BareScraper, check(), FakeClient, FakeFilenameAttr, FakeMessage, FakeScraper, instalar_scraper_falso(), ler_banco() (+5 more)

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
Cohesion: 0.22
Nodes (9): devDependencies, eslint@^9.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2, eslint, @types/react, typescript (+1 more)

### Community 88 - "normalize_title"
Cohesion: 0.15
Nodes (10): _marcar_como_existente(), _motivo_existente(), _motivo_morto(), check(), main(), derive_andamento(), link_key(), normalize_title() (+2 more)

## Knowledge Gaps
- **11 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 591 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **40 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Manhwa` connect `test_chapter_progress_dedup.py` to `test_saude.py`, `saude.py`, `test_timestamp_sync.py`, `get`, `test_auto_mark_read.py`, `main.py`, `test_review_all_partial.py`, `test_telegram_import.py`, `bench_review_parallelism.py`, `_pasta_existente`, `test_delete_ignora_import.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Are the 34 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 34 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.135632183908046 - nodes in this community are weakly interconnected._
- **Why does `TelegramManhwaScraper` connect `TelegramManhwaScraper` to `test_review_all_partial.py`, `main.py`, `bench_review_parallelism.py`, `normalize_title`, `telegram_scraper.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `handle_dev()` (e.g. with `TrelloClient` and `.comment_card()`) actually correct?**
  _`handle_dev()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07137254901960784 - nodes in this community are weakly interconnected._