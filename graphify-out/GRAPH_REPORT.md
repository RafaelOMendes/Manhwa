# Graph Report - Manhwa  (2026-11-23)

## Corpus Check
- 107 files · ~105,211 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 4, .bat 4, .gz 3)

## Summary
- 1308 nodes · 2771 edges · 89 communities (51 shown, 38 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 97 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `48e6fbde`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- downloads.tsx
- _persist_telegram_import
- background-download.ts
- Expo App Config (app.json)
- mobile/package.json
- Project Architecture Docs
- cache.ts
- Frontend Dependencies
- Frontend TS Config
- index.tsx
- handle_dev
- Mobile Package Scripts
- init_db.py
- src/components/CbzReader.tsx
- test_telegram_import.py
- _run_once
- downloads.tsx
- Mobile TS Config
- TrelloClient
- FakeClient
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
- logging_setup.py
- 3. Mobile (Expo / React Native)
- expo-build-properties@~1.0.10
- Arquitetura do app (mobile)
- expo-navigation-bar
- main.py
- FakeFilenameAttr
- expo-linking@~8.0.12
- dependencies
- expo-symbols@~1.0.8
- Manhwa Tracker — Frontend
- expo-font@~14.0.11
- expo-system-ui@~6.0.9
- jszip@^3.10.1
- react-native-screens@~4.16.0
- Manhwa Tracker — Mobile
- @react-native-async-storage/async-storage
- theme.ts
- downloadChapter
- Backend Python requirements
- @notifee/react-native
- _pasta_existente
- expo-status-bar
- os
- react-native-svg@15.12.1
- CLAUDE.md
- .claude/CLAUDE.md
- react-native-gesture-handler@~2.28.0
- tailwindcss@^3.3.2
- Manhwa
- 📚 Manhwa Tracker
- Arquitetura do app mobile (leitura offline)
- review_all_manhwas
- expo-file-system
- devDependencies
- expo-glass-effect@~0.1.10
- nativewind@^2.0.11
- title_utils.py
- react@19.1.0
- @react-navigation/elements@^2.9.10
- @react-navigation/native@^7.1.8

## God Nodes (most connected - your core abstractions)
1. `Manhwa` - 50 edges
2. `CbzReader()` - 27 edges
3. `handle_dev()` - 24 edges
4. `Changelog (mobile)` - 23 edges
5. `TrelloClient` - 20 edges
6. `ChapterProgress` - 20 edges
7. `TelegramManhwaScraper` - 20 edges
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

## Communities (89 total, 38 thin omitted)

### Community 0 - "downloads.tsx"
Cohesion: 0.17
Nodes (20): expo-image@~3.0.11, buildRow(), resolveCoverUri(), RowInfo, Unit, CbzFile, ManhwaCard(), ManhwaCardProps (+12 more)

### Community 1 - "_persist_telegram_import"
Cohesion: 0.14
Nodes (9): _ler_existentes(), _marcar_como_existente(), _motivo_existente(), _persist_telegram_import(), _resumo_simulacao(), _titulo_final(), link_key(), load_overrides() (+1 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (35): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+27 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo-device@~8.0.10, expo-network@~8.0.8, expo-web-browser@~15.0.11, react-native-reanimated@~4.1.1, react-native-safe-area-context@~5.6.2, main, name, private (+6 more)

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.10
Nodes (48): addReads(), applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterNumberFor(), cleanupCorrupted(), cleanupExpired() (+40 more)

### Community 7 - "Frontend Dependencies"
Cohesion: 0.06
Nodes (39): inter, metadata, dependencies, axios@^1.6.2, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0 (+31 more)

### Community 8 - "Frontend TS Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 9 - "index.tsx"
Cohesion: 0.16
Nodes (17): Checkbox, FilterId, FILTERS, Home(), styles, AddManhwaModal(), AddManhwaModalProps, API_BASE (+9 more)

### Community 10 - "handle_dev"
Cohesion: 0.29
Nodes (5): card_url(), _extract_objective(), handle_dev(), now_iso(), _short_summary()

### Community 11 - "Mobile Package Scripts"
Cohesion: 0.29
Nodes (7): scripts, android, ios, lint, reset-project, start, web

### Community 12 - "init_db.py"
Cohesion: 0.25
Nodes (5): create_tables(), drop_tables(), check_database_connection(), initialize_database(), main()

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.06
Nodes (51): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios(), newScrollToken() (+43 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.14
Nodes (17): import_from_telegram(), TelegramImportRequest, check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco() (+9 more)

### Community 15 - "_run_once"
Cohesion: 0.10
Nodes (15): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft, _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit() (+7 more)

### Community 16 - "downloads.tsx"
Cohesion: 0.27
Nodes (9): Downloads(), formatBytes(), poolMap(), canDetectConnection(), ConnectionKind, ExpoNetworkModule, getConnectionKind(), getModule() (+1 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 21 - "TelegramManhwaScraper"
Cohesion: 0.09
Nodes (6): LegacyScraper, main(), medir(), classify_telegram_error(), TelegramManhwaScraper, BareScraper

### Community 22 - "test_chapter_progress_dedup.py"
Cohesion: 0.14
Nodes (10): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), ChapterProgress, check(), estado(), linha(), novo_banco() (+2 more)

### Community 24 - "Instruções para Agentes 🤖"
Cohesion: 0.29
Nodes (6): Como editar este arquivo corretamente, 🔍 Como se Orientar (Instruções para Agentes), Exemplo de fluxo, Instruções para Agentes 🤖, 📝 Manutenção deste Arquivo (Obrigatório para Agentes), 🎯 Próximos Passos (Para a IA)

### Community 28 - "🤖 Automação Trello ↔ Claude Code"
Cohesion: 0.20
Nodes (9): 0. Antes de começar — checklist rápido no seu terminal, 1. Ajustar as listas do Trello, 2. Credenciais do Trello, 3. Bot do Telegram (avisos), 4. Configurar o `.env`, 5. Rodar, 6. Uso no dia a dia, 7. Limitações conhecidas (v1) (+1 more)

### Community 30 - "test_cbz_pages.py"
Cohesion: 0.21
Nodes (13): dimensoes_imagem(), _jpeg(), _medir(), _valido(), bmp(), check(), gif(), jpeg() (+5 more)

### Community 34 - "sync-queue.ts"
Cohesion: 0.18
Nodes (17): expo-router@~6.0.23, RootLayout(), setupDownloadNotificationPress(), adoptServerCurrentChapter(), ChapterReadOp, drainQueue(), DrainResult, enqueueChapterRead() (+9 more)

### Community 36 - "AsyncSession"
Cohesion: 0.12
Nodes (17): _cliente_esta_velho(), get_manhwas(), _ordem(), _iso_utc(), _parse_client_ts(), _to_utc(), update_current_chapter(), UpdateCurrentChapter (+9 more)

### Community 37 - "usage_guard.py"
Cohesion: 0.05
Nodes (28): _default_state(), get_card(), load(), load_usage(), _read_json(), save(), save_usage(), set_card() (+20 more)

### Community 38 - "frontend/components/ManhwaCard.tsx"
Cohesion: 0.11
Nodes (29): Home(), AddManhwaModal(), AddManhwaModalProps, CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), CbzFile (+21 more)

### Community 40 - "test_auto_mark_read.py"
Cohesion: 0.13
Nodes (10): _extract_chapter_number(), _list_cbz_files_async(), list_manhwa_files(), _preencher_lidos(), _scan_cbz_files(), check(), criar_cbz(), lidos() (+2 more)

### Community 41 - "backend/README.md"
Cohesion: 0.29
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 42 - "watcher.py"
Cohesion: 0.09
Nodes (13): network_reason(), redact(), send_telegram_message(), _build_session(), resolve_list_ids(), TrelloNetworkError, describe_config(), _describe_network_error() (+5 more)

### Community 43 - "test_db_resilience.py"
Cohesion: 0.21
Nodes (4): check(), FakeDialect, main(), tenta()

### Community 44 - "git_ops.py"
Cohesion: 0.16
Nodes (18): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+10 more)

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
Cohesion: 0.06
Nodes (27): dimensoes_paginas(), listar_paginas(), _buscar_progress(), create_manhwa(), delete_manhwa(), download_all_manhwas(), download_cbz_file(), _env_int() (+19 more)

### Community 54 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, expo@~54.0.0, expo-constants@~18.0.13, expo-splash-screen@~31.0.13, expo-updates@~29.0.17, lucide-react-native@^1.16.0, react-dom@19.1.0, react-native@0.81.5 (+11 more)

### Community 56 - "Manhwa Tracker — Frontend"
Cohesion: 0.50
Nodes (4): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup

### Community 61 - "Manhwa Tracker — Mobile"
Cohesion: 0.20
Nodes (8): Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão), Estrutura, Funcionalidades, Manhwa Tracker — Mobile, Rodando em dev, Rotas, Setup

### Community 63 - "theme.ts"
Cohesion: 0.18
Nodes (6): BottomTabInset, Colors, Fonts, MaxContentWidth, Spacing, ThemeColor

### Community 64 - "downloadChapter"
Cohesion: 0.20
Nodes (9): chapterDir(), downloadChapter(), pageFile(), createLimiter(), Limiter, retryUnlessTimeout(), runPages(), TimeoutError (+1 more)

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 67 - "_pasta_existente"
Cohesion: 0.16
Nodes (13): _curar_pasta_download(), download_one_manhwa(), _manhwa_download_dir(), _pasta_do_manhwa(), _pasta_existente(), _renomear_pasta_download(), check(), criar_pasta() (+5 more)

### Community 70 - "os"
Cohesion: 0.14
Nodes (9): log_error(), _cbz_path(), lifespan(), check(), recusado(), rodar(), check(), rodar() (+1 more)

### Community 77 - "Manhwa"
Cohesion: 0.08
Nodes (15): carregar_amostra(), _connect_with_retry(), run(), snapshot(), Manhwa, check(), FakeMessage, FakeScraper (+7 more)

### Community 78 - "📚 Manhwa Tracker"
Cohesion: 0.16
Nodes (13): Backend (FastAPI / Python), Frontend (Next.js / React Web), Manhwa Tracker Architecture Overview, fastapi==0.109.0, API Endpoints (resumido), API (resumo), Autor, Estrutura do Projeto (+5 more)

### Community 80 - "Arquitetura do app mobile (leitura offline)"
Cohesion: 0.19
Nodes (6): Mobile (Expo / React Native), Arquitetura do app mobile (leitura offline), Expo SDK 54 (mobile), mobile/CLAUDE.md (aponta para AGENTS.md), Welcome to your Expo app (README starter), Leitor .cbz integrado (web e mobile)

### Community 83 - "review_all_manhwas"
Cohesion: 0.10
Nodes (12): get_db(), is_connection_closed_error(), is_transient_db_error(), _safe_close(), safe_rollback(), _buscar_titulos_existentes(), get_telegram_scraper(), _persist_sync_updates() (+4 more)

### Community 85 - "devDependencies"
Cohesion: 0.13
Nodes (13): { defineConfig }, expoConfig, devDependencies, eslint@^9.0.0, eslint-config-expo@~10.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2 (+5 more)

### Community 88 - "title_utils.py"
Cohesion: 0.17
Nodes (11): _pasta(), run(), check(), main(), derive_andamento(), _fix_chars(), is_noise_line(), normalize_title() (+3 more)

## Knowledge Gaps
- **10 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)`, `pydantic==2.5.3` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 502 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **38 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Manhwa` connect `Manhwa` to `_persist_telegram_import`, `_pasta_existente`, `AsyncSession`, `os`, `test_auto_mark_read.py`, `test_telegram_import.py`, `review_all_manhwas`, `main.py`, `test_chapter_progress_dedup.py`, `title_utils.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 26 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 26 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `.claude/CLAUDE.md graphify skill pointer` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `_persist_telegram_import` be split into smaller, more focused modules?**
  _Cohesion score 0.13725490196078433 - nodes in this community are weakly interconnected._
- **Why does `TelegramManhwaScraper` connect `TelegramManhwaScraper` to `telegram_scraper.py`, `review_all_manhwas`, `main.py`, `Manhwa`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `handle_dev()` (e.g. with `TrelloClient` and `.comment_card()`) actually correct?**
  _`handle_dev()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `background-download.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.09957325746799431 - nodes in this community are weakly interconnected._