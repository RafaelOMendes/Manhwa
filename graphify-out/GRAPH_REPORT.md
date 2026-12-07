# Graph Report - Manhwa  (2026-12-07)

## Corpus Check
- 141 files · ~126,036 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 5, .bat 5, .ttf 4)

## Summary
- 1663 nodes · 3642 edges · 107 communities (63 shown, 44 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 141 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a431fef1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- _persist_telegram_import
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
- download_all_manhwas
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
- update_current_chapter
- usage_guard.py
- ref_react
- AsyncSession
- backend/README.md
- state.py
- database.py
- git_ops.py
- main.py
- logging_setup.py
- 3. Mobile (Expo / React Native)
- compilerOptions
- Arquitetura do app (mobile)
- bench_review_parallelism.py
- Manhwa
- tempfile
- os
- mobile/package.json
- test_timestamp_sync.py
- README.md
- tempfile
- expo-linking@~8.0.12
- init_db.py
- Manhwa Tracker — Mobile
- frontend/app/layout.tsx
- theme.ts
- expo-build-properties@~1.0.10
- Backend Python requirements
- jszip@^3.10.1
- expo-network@~8.0.8
- expo-navigation-bar
- Manhwa
- @notifee/react-native
- CLAUDE.md
- .claude/CLAUDE.md
- tempfile
- react-native-gesture-handler@~2.28.0
- test_review_all_partial.py
- 📚 Manhwa Tracker
- Painel de controle
- Arquitetura do app mobile (leitura offline)
- painel/.eslintrc.json
- expo-web-browser@~15.0.11
- react-native-screens@~4.16.0
- expo-splash-screen@~31.0.13
- devDependencies
- FakeClient
- FakeScraper
- FakeFilenameAttr
- expo
- log_error
- expo-constants@~18.0.13
- expo-device@~8.0.10
- extract_five_hour_window
- @react-navigation/native@^7.1.8
- expo-file-system
- expo-glass-effect@~0.1.10
- expo-status-bar
- downloads.tsx
- react-dom@19.1.0
- expo-router
- expo-system-ui@~6.0.9
- nativewind@^2.0.11
- delete_manhwa
- react-native-safe-area-context

## God Nodes (most connected - your core abstractions)
1. `Manhwa` - 71 edges
2. `CbzReader()` - 27 edges
3. `handle_dev()` - 24 edges
4. `Changelog (mobile)` - 23 edges
5. `TelegramManhwaScraper` - 22 edges
6. `ChapterProgress` - 21 edges
7. `TrelloClient` - 20 edges
8. `ManhwaSaude` - 20 edges
9. `traduzir_capitulo()` - 19 edges
10. `rodar()` - 18 edges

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

## Communities (107 total, 44 thin omitted)

### Community 0 - "_persist_telegram_import"
Cohesion: 0.08
Nodes (23): _ids_mortos(), import_from_telegram(), _ler_banco_para_simulacao(), _ler_existentes(), _ler_mortos(), _marcar_como_existente(), _motivo_existente(), _motivo_morto() (+15 more)

### Community 1 - "saude.py"
Cohesion: 0.06
Nodes (43): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, _cli(), cli_disponivel(), _erro_geral(), esta_logado() (+35 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (33): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+25 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, expo-image@~3.0.11, expo-symbols@~1.0.8, expo-updates@~29.0.17, lucide-react-native@^1.16.0, react-native@0.81.5, react-native-reanimated@~4.1.1, react-native-svg@15.12.1 (+11 more)

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.10
Nodes (44): RootLayout(), setupDownloadNotificationPress(), addReads(), applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterNumberFor() (+36 more)

### Community 7 - "Frontend Dependencies"
Cohesion: 0.07
Nodes (38): dependencies, axios@^1.6.2, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16 (+30 more)

### Community 8 - "Frontend TS Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 9 - "index.tsx"
Cohesion: 0.14
Nodes (18): Checkbox, FilterId, FILTERS, Home(), styles, AddManhwaModal(), AddManhwaModalProps, API_BASE (+10 more)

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
Nodes (60): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios(), newScrollToken() (+52 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.15
Nodes (15): check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco(), main_async(), preparar_banco() (+7 more)

### Community 15 - "_run_once"
Cohesion: 0.09
Nodes (16): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft, _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit() (+8 more)

### Community 16 - "downloads.tsx"
Cohesion: 0.22
Nodes (14): RowInfo, ANDAMENTO_BADGE, CbzFile, ManhwaCard(), ManhwaCardProps, dropFromJsonMap(), forgetManhwaLocal(), getLocalCoverUri() (+6 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 18 - "TrelloClient"
Cohesion: 0.07
Nodes (20): session_not_found(), network_reason(), redact(), send_telegram_message(), _build_session(), resolve_list_ids(), TrelloClient, TrelloNetworkError (+12 more)

### Community 19 - "download_all_manhwas"
Cohesion: 0.13
Nodes (11): _curar_pasta_download(), download_all_manhwas(), download_one_manhwa(), _iniciar_traducao_pos_sync(), _manhwa_download_dir(), _pasta_do_manhwa(), _pasta_existente(), _pasta_para_traducao() (+3 more)

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 22 - "test_chapter_progress_dedup.py"
Cohesion: 0.15
Nodes (9): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), check(), estado(), linha(), novo_banco(), rodar() (+1 more)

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
Cohesion: 0.27
Nodes (7): lifespan(), apagar(), check(), existe(), ler(), novo(), rodar()

### Community 34 - "sync-queue.ts"
Cohesion: 0.16
Nodes (19): adoptServerCurrentChapter(), clearLocalScrollFor(), getLocalScroll(), getLocalScrollEntry(), loadScrollMap(), saveLocalScroll(), saveScrollMap(), ChapterReadOp (+11 more)

### Community 36 - "update_current_chapter"
Cohesion: 0.16
Nodes (10): _cliente_esta_velho(), get_manhwas(), _ordem(), _iso_utc(), _parse_client_ts(), _to_utc(), update_current_chapter(), UpdateCurrentChapter (+2 more)

### Community 37 - "usage_guard.py"
Cohesion: 0.11
Nodes (14): load_usage(), apply(), ApplyCallAndThresholdTests, GuardFlowTestCase, PauseResumeTests, rate_limit_info(), apply_call(), _clear_pause() (+6 more)

### Community 38 - "ref_react"
Cohesion: 0.07
Nodes (62): Home(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), ANDAMENTO_BADGE, CbzFile, ManhwaCard() (+54 more)

### Community 40 - "AsyncSession"
Cohesion: 0.09
Nodes (18): _buscar_progress(), _capitulos_nao_lidos(), get_cbz_info(), get_scroll(), _list_cbz_files_async(), list_manhwa_files(), _mark_previous_chapters_read(), _preencher_lidos() (+10 more)

### Community 41 - "backend/README.md"
Cohesion: 0.36
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 42 - "state.py"
Cohesion: 0.33
Nodes (8): _default_state(), get_card(), load(), _read_json(), save(), save_usage(), set_card(), _write_json()

### Community 43 - "database.py"
Cohesion: 0.13
Nodes (6): _connect_with_retry(), _safe_close(), check(), FakeDialect, main(), tenta()

### Community 44 - "git_ops.py"
Cohesion: 0.17
Nodes (18): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+10 more)

### Community 45 - "main.py"
Cohesion: 0.08
Nodes (19): create_manhwa(), _env_int(), _extract_chapter_number(), get_telegram_scraper(), Manhwa, ManhwaBase, ManhwaCreate, ManhwaUpdate (+11 more)

### Community 46 - "logging_setup.py"
Cohesion: 0.09
Nodes (6): get_logger(), RedactingFormatter, setup_logging(), FakeClock, ParseThresholdTests, parse_threshold()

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
Cohesion: 0.18
Nodes (5): carregar_amostra(), LegacyScraper, main(), medir(), TelegramManhwaScraper

### Community 51 - "Manhwa"
Cohesion: 0.21
Nodes (7): run(), snapshot(), check(), criar_pasta(), rodar(), sincronizar(), status_de()

### Community 52 - "tempfile"
Cohesion: 0.09
Nodes (12): _cbz_path(), download_cbz_file(), get_cbz_page(), listar_ignorados(), ping(), root(), saude_listar(), saude_status() (+4 more)

### Community 53 - "os"
Cohesion: 0.05
Nodes (31): baixar_imagem(), buscar(), capitulos(), _get(), paginas(), _corte_banner(), detectar_blocos(), folhas_de_leitura() (+23 more)

### Community 54 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo-font@~14.0.11, react@19.1.0, @react-native-async-storage/async-storage@2.2.0, @react-navigation/bottom-tabs@^7.4.0, @react-navigation/elements@^2.9.10, react, main, name (+6 more)

### Community 55 - "test_timestamp_sync.py"
Cohesion: 0.30
Nodes (8): cenarios(), check(), forcar_updated_at(), forcar_updated_at_scroll(), get_scroll(), ler_manhwa(), put_scroll(), rodar()

### Community 56 - "README.md"
Cohesion: 0.20
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup, Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão)

### Community 57 - "tempfile"
Cohesion: 0.46
Nodes (6): check(), criar_pasta(), novo_manhwa(), pasta(), rodar(), titulo()

### Community 59 - "init_db.py"
Cohesion: 0.25
Nodes (5): create_tables(), drop_tables(), check_database_connection(), initialize_database(), main()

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

### Community 70 - "Manhwa"
Cohesion: 0.15
Nodes (6): get_manhwa(), update_manhwa(), Manhwa, _pasta(), run(), renomear()

### Community 74 - "tempfile"
Cohesion: 0.29
Nodes (6): check(), recusado(), rodar(), check(), rodar(), total_no_banco()

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.17
Nodes (10): BareScraper, check(), FakeMessage, instalar_scraper_falso(), ler_banco(), main_async(), preparar_banco(), testar_falha_de_persistencia() (+2 more)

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

### Community 90 - "log_error"
Cohesion: 0.08
Nodes (12): get_db(), is_connection_closed_error(), is_transient_db_error(), safe_rollback(), log_error(), _buscar_titulos_existentes(), _persist_sync_updates(), review_all_manhwas() (+4 more)

### Community 100 - "downloads.tsx"
Cohesion: 0.17
Nodes (19): buildRow(), Downloads(), formatBytes(), isNotStarted(), poolMap(), resolveCoverUri(), Unit, cleanupCorrupted() (+11 more)

### Community 105 - "delete_manhwa"
Cohesion: 0.21
Nodes (6): delete_manhwa(), restaurar_ignorado(), add_ignore(), mudar(), _alterar_ignore(), remove_ignore()

## Knowledge Gaps
- **11 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 633 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Manhwa` connect `Manhwa` to `_persist_telegram_import`, `saude.py`, `test_telegram_import.py`, `download_all_manhwas`, `test_chapter_progress_dedup.py`, `test_delete_ignora_import.py`, `update_current_chapter`, `AsyncSession`, `main.py`, `bench_review_parallelism.py`, `Manhwa`, `tempfile`, `os`, `test_timestamp_sync.py`, `tempfile`, `tempfile`, `test_review_all_partial.py`, `log_error`, `delete_manhwa`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 39 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 39 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `_persist_telegram_import` be split into smaller, more focused modules?**
  _Cohesion score 0.0782312925170068 - nodes in this community are weakly interconnected._
- **Why does `react-native` connect `index.tsx` to `background-download.ts`, `downloads.tsx`, `dependencies`, `cache.ts`, `src/components/CbzReader.tsx`, `downloads.tsx`, `mobile/package.json`, `theme.ts`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05524537173082574 - nodes in this community are weakly interconnected._
- **Should `background-download.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.10317460317460317 - nodes in this community are weakly interconnected._