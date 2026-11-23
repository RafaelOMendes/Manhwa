# Graph Report - Manhwa  (2026-11-23)

## Corpus Check
- 107 files · ~104,993 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 4, .bat 4, .gz 3)

## Summary
- 1304 nodes · 2762 edges · 93 communities (59 shown, 34 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 97 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1a4f0b2d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- downloads.tsx
- models.py
- background-download.ts
- Expo App Config (app.json)
- mobile/package.json
- Project Architecture Docs
- cache.ts
- Frontend Dependencies
- Frontend TS Config
- index.tsx
- Manhwa
- Mobile Package Scripts
- init_db.py
- src/components/CbzReader.tsx
- test_telegram_import.py
- _run_once
- downloads.tsx
- Mobile TS Config
- TrelloClient
- test_timestamp_sync.py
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
- unhandled_exception_handler
- sync-queue.ts
- AsyncSession
- usage_guard.py
- frontend/components/ManhwaCard.tsx
- test_auto_mark_read.py
- backend/README.md
- watcher.py
- test_db_resilience.py
- git_ops.py
- os
- logging_setup.py
- 3. Mobile (Expo / React Native)
- expo-build-properties@~1.0.10
- Arquitetura do app (mobile)
- expo-navigation-bar
- main.py
- send_telegram_message
- expo-linking@~8.0.12
- dependencies
- expo-symbols@~1.0.8
- Manhwa Tracker — Frontend
- expo-network@~8.0.8
- image-size.ts
- @react-navigation/bottom-tabs@^7.4.0
- react-native-screens@~4.16.0
- Manhwa Tracker — Mobile
- expo-web-browser@~15.0.11
- theme.ts
- downloadChapter
- Backend Python requirements
- @notifee/react-native
- _pasta_existente
- expo-status-bar
- tempfile
- chapter_progress_dedup.py
- CLAUDE.md
- .claude/CLAUDE.md
- react-native-gesture-handler@~2.28.0
- reader-store.ts
- test_review_all_partial.py
- 📚 Manhwa Tracker
- eslint.config.js
- Arquitetura do app mobile (leitura offline)
- react-native-web@~0.21.0
- expo-device@~8.0.10
- review_all_manhwas
- expo-file-system
- devDependencies
- expo-glass-effect@~0.1.10
- nativewind@^2.0.11
- telegram_scraper.py
- react@19.1.0
- react-native-reanimated@~4.1.1
- @react-navigation/elements@^2.9.10
- @react-navigation/native@^7.1.8

## God Nodes (most connected - your core abstractions)
1. `Manhwa` - 50 edges
2. `CbzReader()` - 27 edges
3. `handle_dev()` - 24 edges
4. `Changelog (mobile)` - 23 edges
5. `TrelloClient` - 20 edges
6. `ChapterProgress` - 20 edges
7. `TelegramManhwaScraper` - 19 edges
8. `rodar()` - 18 edges
9. `run_claude_code()` - 17 edges
10. `_run()` - 17 edges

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

## Communities (93 total, 34 thin omitted)

### Community 0 - "downloads.tsx"
Cohesion: 0.15
Nodes (28): buildRow(), Downloads(), formatBytes(), poolMap(), resolveCoverUri(), RowInfo, Unit, CbzFile (+20 more)

### Community 1 - "models.py"
Cohesion: 0.18
Nodes (4): run(), snapshot(), _pasta(), run()

### Community 2 - "background-download.ts"
Cohesion: 0.11
Nodes (32): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+24 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo-constants@~18.0.13, expo-system-ui@~6.0.9, react-dom@19.1.0, react-native-svg@15.12.1, tailwindcss@^3.3.2, react-dom, tailwindcss, main (+6 more)

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.09
Nodes (46): RootLayout(), ReaderHost(), setupDownloadNotificationPress(), applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterNumberFor() (+38 more)

### Community 7 - "Frontend Dependencies"
Cohesion: 0.06
Nodes (38): inter, metadata, dependencies, axios@^1.6.2, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies (+30 more)

### Community 8 - "Frontend TS Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 9 - "index.tsx"
Cohesion: 0.14
Nodes (18): expo-router@~6.0.23, Checkbox, FilterId, FILTERS, Home(), styles, AddManhwaModal(), AddManhwaModalProps (+10 more)

### Community 10 - "Manhwa"
Cohesion: 0.17
Nodes (10): get_manhwa(), update_manhwa(), Manhwa, check(), criar_pasta(), novo_manhwa(), pasta(), renomear() (+2 more)

### Community 11 - "Mobile Package Scripts"
Cohesion: 0.29
Nodes (7): scripts, android, ios, lint, reset-project, start, web

### Community 12 - "init_db.py"
Cohesion: 0.25
Nodes (5): create_tables(), drop_tables(), check_database_connection(), initialize_database(), main()

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.09
Nodes (34): react-native-safe-area-context@~5.6.2, cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios() (+26 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.15
Nodes (15): check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco(), main_async(), preparar_banco() (+7 more)

### Community 15 - "_run_once"
Cohesion: 0.10
Nodes (15): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft, _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit() (+7 more)

### Community 16 - "downloads.tsx"
Cohesion: 0.24
Nodes (7): canDetectConnection(), ConnectionKind, ExpoNetworkModule, getConnectionKind(), getModule(), useIsOnCellular(), react-native

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 18 - "TrelloClient"
Cohesion: 0.21
Nodes (3): resolve_list_ids(), TrelloClient, handle_doing()

### Community 19 - "test_timestamp_sync.py"
Cohesion: 0.28
Nodes (9): cenarios(), check(), forcar_updated_at(), forcar_updated_at_scroll(), get_scroll(), ler_manhwa(), patch_chapter(), put_scroll() (+1 more)

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 21 - "TelegramManhwaScraper"
Cohesion: 0.10
Nodes (6): carregar_amostra(), LegacyScraper, main(), medir(), classify_telegram_error(), TelegramManhwaScraper

### Community 22 - "test_chapter_progress_dedup.py"
Cohesion: 0.22
Nodes (7): ChapterProgress, check(), estado(), linha(), novo_banco(), rodar(), seed_duplicatas()

### Community 24 - "Instruções para Agentes 🤖"
Cohesion: 0.29
Nodes (6): Como editar este arquivo corretamente, 🔍 Como se Orientar (Instruções para Agentes), Exemplo de fluxo, Instruções para Agentes 🤖, 📝 Manutenção deste Arquivo (Obrigatório para Agentes), 🎯 Próximos Passos (Para a IA)

### Community 28 - "🤖 Automação Trello ↔ Claude Code"
Cohesion: 0.20
Nodes (9): 0. Antes de começar — checklist rápido no seu terminal, 1. Ajustar as listas do Trello, 2. Credenciais do Trello, 3. Bot do Telegram (avisos), 4. Configurar o `.env`, 5. Rodar, 6. Uso no dia a dia, 7. Limitações conhecidas (v1) (+1 more)

### Community 30 - "test_cbz_pages.py"
Cohesion: 0.18
Nodes (15): dimensoes_imagem(), dimensoes_paginas(), _jpeg(), listar_paginas(), _medir(), _valido(), bmp(), check() (+7 more)

### Community 34 - "sync-queue.ts"
Cohesion: 0.15
Nodes (20): adoptServerCurrentChapter(), clearLocalScrollFor(), getLocalScroll(), getLocalScrollEntry(), loadScrollMap(), markReadThroughLocal(), saveLocalScroll(), saveScrollMap() (+12 more)

### Community 36 - "AsyncSession"
Cohesion: 0.11
Nodes (13): _buscar_progress(), _cliente_esta_velho(), delete_manhwa(), get_manhwas(), _ordem(), get_scroll(), _iso_utc(), _mark_previous_chapters_read() (+5 more)

### Community 37 - "usage_guard.py"
Cohesion: 0.07
Nodes (18): apply(), ApplyCallAndThresholdTests, ClaudeRunnerIntegrationTests, fake_run_once(), ExtractFiveHourWindowTests, FakeClock, GuardFlowTestCase, ParseThresholdTests (+10 more)

### Community 38 - "frontend/components/ManhwaCard.tsx"
Cohesion: 0.20
Nodes (18): Home(), AddManhwaModal(), AddManhwaModalProps, CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), CbzFile (+10 more)

### Community 40 - "test_auto_mark_read.py"
Cohesion: 0.09
Nodes (15): _cbz_path(), download_cbz_file(), get_cbz_info(), get_cbz_page(), list_manhwa_files(), ping(), _preencher_lidos(), root() (+7 more)

### Community 41 - "backend/README.md"
Cohesion: 0.29
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 42 - "watcher.py"
Cohesion: 0.12
Nodes (14): redact(), get_card(), set_card(), TrelloNetworkError, card_url(), _describe_network_error(), _extract_objective(), handle_done() (+6 more)

### Community 43 - "test_db_resilience.py"
Cohesion: 0.12
Nodes (6): _connect_with_retry(), _safe_close(), check(), FakeDialect, main(), tenta()

### Community 44 - "git_ops.py"
Cohesion: 0.16
Nodes (19): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+11 more)

### Community 45 - "os"
Cohesion: 0.19
Nodes (9): _default_state(), load(), load_usage(), _read_json(), save(), save_usage(), _write_json(), _clear_pause() (+1 more)

### Community 46 - "logging_setup.py"
Cohesion: 0.13
Nodes (6): get_logger(), RedactingFormatter, setup_logging(), _manual_path_search(), resolve_command(), 8. Troubleshooting rápido

### Community 47 - "3. Mobile (Expo / React Native)"
Cohesion: 0.18
Nodes (11): 1. Backend (FastAPI / Python), 2. Frontend (Next.js / React Web), 3. Mobile (Expo / React Native), 4. Automação Trello ↔ Claude Code, 🕒 Comparação de timestamps na sincronização (app offline ↔ banco), ⚙️ Configurações Importantes, 📶 Detecção de conectividade / modo offline, 📁 Estrutura Interna (`/mobile`) (+3 more)

### Community 49 - "Arquitetura do app (mobile)"
Cohesion: 0.20
Nodes (10): Arquitetura do app (mobile), Cache local / leitura (`src/lib/cache.ts`), 🚨 Contrato do foreground service (`registerForegroundService`) — LER antes de mexer, Download (`src/lib/download-manager.ts` + `background-download.ts`), Entregar via `eas update` (autorizado pro Claude), Fila offline (`src/lib/sync-queue.ts`), Leitor (`src/components/CbzReader.tsx` + `src/lib/reader-store.ts` + `ReaderHost.tsx`), Nativo / build (+2 more)

### Community 51 - "main.py"
Cohesion: 0.10
Nodes (13): create_manhwa(), _env_int(), _extract_chapter_number(), lifespan(), _list_cbz_files_async(), Manhwa, ManhwaBase, ManhwaCreate (+5 more)

### Community 52 - "send_telegram_message"
Cohesion: 0.17
Nodes (3): network_reason(), send_telegram_message(), _build_session()

### Community 54 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, expo@~54.0.0, expo-font@~14.0.11, expo-image@~3.0.11, expo-splash-screen@~31.0.13, expo-updates@~29.0.17, jszip@^3.10.1, lucide-react-native@^1.16.0 (+10 more)

### Community 56 - "Manhwa Tracker — Frontend"
Cohesion: 0.50
Nodes (4): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup

### Community 58 - "image-size.ts"
Cohesion: 0.16
Nodes (17): activeProbeSessions, ascii(), B64_LOOKUP, base64ToBytes(), i32le(), ImageSize, jpegSize(), parseImageSize() (+9 more)

### Community 61 - "Manhwa Tracker — Mobile"
Cohesion: 0.20
Nodes (8): Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão), Estrutura, Funcionalidades, Manhwa Tracker — Mobile, Rodando em dev, Rotas, Setup

### Community 63 - "theme.ts"
Cohesion: 0.18
Nodes (6): BottomTabInset, Colors, Fonts, MaxContentWidth, Spacing, ThemeColor

### Community 64 - "downloadChapter"
Cohesion: 0.18
Nodes (10): chapterDir(), downloadChapter(), getLocalChapter(), pageFile(), createLimiter(), Limiter, retryUnlessTimeout(), runPages() (+2 more)

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 67 - "_pasta_existente"
Cohesion: 0.24
Nodes (6): _curar_pasta_download(), download_one_manhwa(), _manhwa_download_dir(), _pasta_do_manhwa(), _pasta_existente(), _renomear_pasta_download()

### Community 70 - "tempfile"
Cohesion: 0.29
Nodes (6): check(), recusado(), rodar(), check(), rodar(), total_no_banco()

### Community 71 - "chapter_progress_dedup.py"
Cohesion: 0.24
Nodes (3): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas()

### Community 75 - "reader-store.ts"
Cohesion: 0.32
Nodes (7): getState(), listeners, ReaderFile, ReaderRequest, state, subscribe(), useReaderRequest()

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.09
Nodes (13): BareScraper, check(), FakeClient, FakeFilenameAttr, FakeMessage, FakeScraper, instalar_scraper_falso(), ler_banco() (+5 more)

### Community 78 - "📚 Manhwa Tracker"
Cohesion: 0.16
Nodes (13): Backend (FastAPI / Python), Frontend (Next.js / React Web), Manhwa Tracker Architecture Overview, fastapi==0.109.0, API Endpoints (resumido), API (resumo), Autor, Estrutura do Projeto (+5 more)

### Community 79 - "eslint.config.js"
Cohesion: 0.33
Nodes (4): { defineConfig }, expoConfig, eslint-config-expo@~10.0.0, eslint-config-expo

### Community 80 - "Arquitetura do app mobile (leitura offline)"
Cohesion: 0.19
Nodes (6): Mobile (Expo / React Native), Arquitetura do app mobile (leitura offline), Expo SDK 54 (mobile), mobile/CLAUDE.md (aponta para AGENTS.md), Welcome to your Expo app (README starter), Leitor .cbz integrado (web e mobile)

### Community 83 - "review_all_manhwas"
Cohesion: 0.09
Nodes (15): get_db(), is_connection_closed_error(), is_transient_db_error(), safe_rollback(), log_error(), _buscar_titulos_existentes(), download_all_manhwas(), get_telegram_scraper() (+7 more)

### Community 85 - "devDependencies"
Cohesion: 0.22
Nodes (9): devDependencies, eslint@^9.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2, eslint, @types/react, typescript (+1 more)

### Community 88 - "telegram_scraper.py"
Cohesion: 0.08
Nodes (18): _ler_existentes(), _marcar_como_existente(), _motivo_existente(), _persist_telegram_import(), _resumo_simulacao(), _titulo_final(), check(), main() (+10 more)

## Knowledge Gaps
- **10 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)`, `pydantic==2.5.3` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 500 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **34 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TelegramManhwaScraper` connect `TelegramManhwaScraper` to `telegram_scraper.py`, `review_all_manhwas`, `main.py`, `test_review_all_partial.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 26 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 26 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `.claude/CLAUDE.md graphify skill pointer` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `background-download.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.10588235294117647 - nodes in this community are weakly interconnected._
- **Why does `lucide-react` connect `frontend/components/ManhwaCard.tsx` to `Frontend Dependencies`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `handle_dev()` (e.g. with `TrelloClient` and `.comment_card()`) actually correct?**
  _`handle_dev()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `Expo App Config (app.json)` be split into smaller, more focused modules?**
  _Cohesion score 0.05263157894736842 - nodes in this community are weakly interconnected._