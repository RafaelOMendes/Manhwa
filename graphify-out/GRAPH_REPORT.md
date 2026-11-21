# Graph Report - Manhwa  (2026-11-21)

## Corpus Check
- 106 files · ~103,888 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 4, .bat 4, .gz 3)

## Summary
- 1295 nodes · 2734 edges · 88 communities (48 shown, 40 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 96 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `daffa4c3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- downloads.tsx
- log_error
- background-download.ts
- Expo App Config (app.json)
- mobile/package.json
- Project Architecture Docs
- cache.ts
- Frontend Dependencies
- Frontend TS Config
- index.tsx
- test_rename_manhwa.py
- Mobile Package Scripts
- database.py
- src/components/CbzReader.tsx
- test_telegram_import.py
- _run_once
- downloads.tsx
- Mobile TS Config
- TrelloClient
- test_timestamp_sync.py
- reset-project.js
- claude_prompt.py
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
- FakeClient
- usage_guard.py
- FakeFilenameAttr
- os
- backend/README.md
- watcher.py
- test_db_resilience.py
- git_ops.py
- SessaoComConexaoMorta
- proc_utils.py
- 3. Mobile (Expo / React Native)
- expo-build-properties@~1.0.10
- Arquitetura do app (mobile)
- expo-navigation-bar
- main.py
- usage_guard.py
- expo-linking@~8.0.12
- dependencies
- expo-symbols@~1.0.8
- Manhwa Tracker — Frontend
- expo-network@~8.0.8
- jszip@^3.10.1
- @react-navigation/bottom-tabs@^7.4.0
- react-native-screens@~4.16.0
- Manhwa Tracker — Mobile
- expo-web-browser@~15.0.11
- theme.ts
- downloadChapter
- Backend Python requirements
- @notifee/react-native
- expo-splash-screen@~31.0.13
- expo-status-bar
- react-dom@19.1.0
- @react-native-async-storage/async-storage
- CLAUDE.md
- .claude/CLAUDE.md
- react-native-gesture-handler@~2.28.0
- react-native-worklets@0.5.1
- test_review_all_partial.py
- 📚 Manhwa Tracker
- tailwindcss@^3.3.2
- Arquitetura do app mobile (leitura offline)
- react-native-web@~0.21.0
- review_all_manhwas
- devDependencies
- TelegramManhwaScraper
- expo-updates@~29.0.17
- @react-navigation/elements@^2.9.10
- @react-navigation/native@^7.1.8

## God Nodes (most connected - your core abstractions)
1. `Manhwa` - 49 edges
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

## Communities (88 total, 40 thin omitted)

### Community 0 - "downloads.tsx"
Cohesion: 0.18
Nodes (20): buildRow(), resolveCoverUri(), RowInfo, Unit, CbzFile, ManhwaCard(), ManhwaCardProps, dropFromJsonMap() (+12 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (35): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+27 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo@~54.0.0, expo-font@~14.0.11, expo-system-ui@~6.0.9, react-native-reanimated@~4.1.1, react-native-safe-area-context@~5.6.2, main, name, private (+6 more)

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.09
Nodes (54): addReads(), applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterDir(), chapterNumberFor(), cleanupCorrupted() (+46 more)

### Community 7 - "Frontend Dependencies"
Cohesion: 0.05
Nodes (56): inter, metadata, Home(), AddManhwaModal(), AddManhwaModalProps, CbzReader(), CbzReaderProps, ChapterFile (+48 more)

### Community 8 - "Frontend TS Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 9 - "index.tsx"
Cohesion: 0.14
Nodes (17): Checkbox, FilterId, FILTERS, Home(), styles, AddManhwaModal(), AddManhwaModalProps, API_BASE (+9 more)

### Community 10 - "test_rename_manhwa.py"
Cohesion: 0.42
Nodes (7): check(), criar_pasta(), novo_manhwa(), pasta(), renomear(), rodar(), titulo()

### Community 11 - "Mobile Package Scripts"
Cohesion: 0.29
Nodes (7): scripts, android, ios, lint, reset-project, start, web

### Community 12 - "database.py"
Cohesion: 0.09
Nodes (10): carregar_amostra(), _connect_with_retry(), create_tables(), drop_tables(), run(), snapshot(), check_database_connection(), initialize_database() (+2 more)

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.05
Nodes (58): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios(), newScrollToken() (+50 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.23
Nodes (14): import_from_telegram(), _resumo_simulacao(), TelegramImportRequest, check(), FakeScraper, instalar_scraper_falso(), ler_banco(), main_async() (+6 more)

### Community 15 - "_run_once"
Cohesion: 0.12
Nodes (11): _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit(), _parse_stream_json(), _parse_usage_limit_reset(), run_claude_code(), _run_once() (+3 more)

### Community 16 - "downloads.tsx"
Cohesion: 0.27
Nodes (9): Downloads(), formatBytes(), poolMap(), canDetectConnection(), ConnectionKind, ExpoNetworkModule, getConnectionKind(), getModule() (+1 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 19 - "test_timestamp_sync.py"
Cohesion: 0.10
Nodes (19): _cliente_esta_velho(), get_manhwas(), _ordem(), _iso_utc(), _parse_client_ts(), ScrollUpdate, SyncResponse, _to_utc() (+11 more)

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 21 - "claude_prompt.py"
Cohesion: 0.39
Nodes (4): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft

### Community 22 - "test_chapter_progress_dedup.py"
Cohesion: 0.13
Nodes (11): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), _remover_duplicatas_progress(), ChapterProgress, check(), estado(), linha() (+3 more)

### Community 24 - "Instruções para Agentes 🤖"
Cohesion: 0.29
Nodes (6): Como editar este arquivo corretamente, 🔍 Como se Orientar (Instruções para Agentes), Exemplo de fluxo, Instruções para Agentes 🤖, 📝 Manutenção deste Arquivo (Obrigatório para Agentes), 🎯 Próximos Passos (Para a IA)

### Community 28 - "🤖 Automação Trello ↔ Claude Code"
Cohesion: 0.18
Nodes (10): 0. Antes de começar — checklist rápido no seu terminal, 1. Ajustar as listas do Trello, 2. Credenciais do Trello, 3. Bot do Telegram (avisos), 4. Configurar o `.env`, 5. Rodar, 6. Uso no dia a dia, 7. Limitações conhecidas (v1) (+2 more)

### Community 30 - "test_cbz_pages.py"
Cohesion: 0.18
Nodes (15): dimensoes_imagem(), dimensoes_paginas(), _jpeg(), listar_paginas(), _medir(), _valido(), bmp(), check() (+7 more)

### Community 34 - "sync-queue.ts"
Cohesion: 0.17
Nodes (18): expo-router@~6.0.23, RootLayout(), setupDownloadNotificationPress(), adoptServerCurrentChapter(), saveLocalScroll(), ChapterReadOp, drainQueue(), DrainResult (+10 more)

### Community 37 - "usage_guard.py"
Cohesion: 0.05
Nodes (28): _default_state(), get_card(), load(), load_usage(), _read_json(), save(), save_usage(), set_card() (+20 more)

### Community 40 - "os"
Cohesion: 0.12
Nodes (15): _cbz_path(), list_manhwa_files(), _preencher_lidos(), check(), criar_cbz(), lidos(), patch_chapter(), registros() (+7 more)

### Community 41 - "backend/README.md"
Cohesion: 0.29
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 42 - "watcher.py"
Cohesion: 0.13
Nodes (15): redact(), send_telegram_message(), TrelloNetworkError, card_url(), _describe_network_error(), _extract_objective(), handle_dev(), handle_doing() (+7 more)

### Community 43 - "test_db_resilience.py"
Cohesion: 0.21
Nodes (4): check(), FakeDialect, main(), tenta()

### Community 44 - "git_ops.py"
Cohesion: 0.16
Nodes (18): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+10 more)

### Community 45 - "SessaoComConexaoMorta"
Cohesion: 0.18
Nodes (3): instalar_session_maker(), _maker(), SessaoComConexaoMorta

### Community 47 - "3. Mobile (Expo / React Native)"
Cohesion: 0.18
Nodes (11): 1. Backend (FastAPI / Python), 2. Frontend (Next.js / React Web), 3. Mobile (Expo / React Native), 4. Automação Trello ↔ Claude Code, 🕒 Comparação de timestamps na sincronização (app offline ↔ banco), ⚙️ Configurações Importantes, 📶 Detecção de conectividade / modo offline, 📁 Estrutura Interna (`/mobile`) (+3 more)

### Community 49 - "Arquitetura do app (mobile)"
Cohesion: 0.20
Nodes (10): Arquitetura do app (mobile), Cache local / leitura (`src/lib/cache.ts`), 🚨 Contrato do foreground service (`registerForegroundService`) — LER antes de mexer, Download (`src/lib/download-manager.ts` + `background-download.ts`), Entregar via `eas update` (autorizado pro Claude), Fila offline (`src/lib/sync-queue.ts`), Leitor (`src/components/CbzReader.tsx` + `src/lib/reader-store.ts` + `ReaderHost.tsx`), Nativo / build (+2 more)

### Community 51 - "main.py"
Cohesion: 0.06
Nodes (27): _buscar_progress(), create_manhwa(), _curar_pasta_download(), delete_manhwa(), download_cbz_file(), _env_int(), _extract_chapter_number(), get_cbz_info() (+19 more)

### Community 52 - "usage_guard.py"
Cohesion: 0.09
Nodes (6): get_logger(), network_reason(), RedactingFormatter, setup_logging(), _build_session(), describe_config()

### Community 54 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, expo-constants@~18.0.13, expo-device@~8.0.10, expo-file-system@~19.0.22, expo-glass-effect@~0.1.10, expo-image@~3.0.11, lucide-react-native@^1.16.0, nativewind@^2.0.11 (+10 more)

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
Cohesion: 0.25
Nodes (6): createLimiter(), Limiter, retryUnlessTimeout(), runPages(), TimeoutError, withTimeout()

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.16
Nodes (10): check(), FakeMessage, FakeScraper, instalar_scraper_falso(), ler_banco(), main_async(), preparar_banco(), testar_falha_de_persistencia() (+2 more)

### Community 78 - "📚 Manhwa Tracker"
Cohesion: 0.16
Nodes (13): Backend (FastAPI / Python), Frontend (Next.js / React Web), Manhwa Tracker Architecture Overview, fastapi==0.109.0, API Endpoints (resumido), API (resumo), Autor, Estrutura do Projeto (+5 more)

### Community 80 - "Arquitetura do app mobile (leitura offline)"
Cohesion: 0.19
Nodes (6): Mobile (Expo / React Native), Arquitetura do app mobile (leitura offline), Expo SDK 54 (mobile), mobile/CLAUDE.md (aponta para AGENTS.md), Welcome to your Expo app (README starter), Leitor .cbz integrado (web e mobile)

### Community 83 - "review_all_manhwas"
Cohesion: 0.10
Nodes (13): get_db(), is_connection_closed_error(), is_transient_db_error(), _safe_close(), safe_rollback(), _buscar_titulos_existentes(), download_all_manhwas(), download_one_manhwa() (+5 more)

### Community 85 - "devDependencies"
Cohesion: 0.13
Nodes (13): { defineConfig }, expoConfig, devDependencies, eslint@^9.0.0, eslint-config-expo@~10.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2 (+5 more)

### Community 88 - "TelegramManhwaScraper"
Cohesion: 0.05
Nodes (22): LegacyScraper, main(), medir(), _ler_existentes(), _marcar_como_existente(), _motivo_existente(), _persist_telegram_import(), _pasta() (+14 more)

## Knowledge Gaps
- **10 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)`, `pydantic==2.5.3` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 496 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **40 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react-native` connect `index.tsx` to `downloads.tsx`, `sync-queue.ts`, `background-download.ts`, `mobile/package.json`, `src/components/CbzReader.tsx`, `downloads.tsx`, `dependencies`, `theme.ts`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 25 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `.claude/CLAUDE.md graphify skill pointer` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `background-download.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.09957325746799431 - nodes in this community are weakly interconnected._
- **Why does `TelegramManhwaScraper` connect `TelegramManhwaScraper` to `review_all_manhwas`, `main.py`, `database.py`, `test_review_all_partial.py`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `handle_dev()` (e.g. with `TrelloClient` and `.comment_card()`) actually correct?**
  _`handle_dev()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `Expo App Config (app.json)` be split into smaller, more focused modules?**
  _Cohesion score 0.05263157894736842 - nodes in this community are weakly interconnected._