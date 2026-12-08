# Graph Report - Manhwa  (2026-12-07)

## Corpus Check
- 142 files · ~127,988 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 5, .bat 5, .ttf 4)

## Summary
- 1681 nodes · 3694 edges · 114 communities (74 shown, 40 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 141 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0b6984ca`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- re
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
- json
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
- usage_guard.py
- ref_react
- test_auto_mark_read.py
- backend/README.md
- state.py
- database.py
- git_ops.py
- main.py
- logging_setup.py
- 3. Mobile (Expo / React Native)
- compilerOptions
- Arquitetura do app (mobile)
- image-size.ts
- Manhwa
- tempfile
- test_traducao.py
- mobile/package.json
- TrelloClient
- README.md
- test_rename_manhwa.py
- job.py
- os
- Manhwa Tracker — Mobile
- frontend/app/layout.tsx
- theme.ts
- test_saude.py
- Backend Python requirements
- reader-store.ts
- expo-network@~8.0.8
- link_key
- asura.py
- ia_local.py
- CLAUDE.md
- .claude/CLAUDE.md
- diagramacao.py
- ManhwaSaude
- test_review_all_partial.py
- 📚 Manhwa Tracker
- Painel de controle
- Arquitetura do app mobile (leitura offline)
- painel/.eslintrc.json
- expo-web-browser@~15.0.11
- proc_utils.py
- expo-splash-screen@~31.0.13
- devDependencies
- eslint.config.js
- _extract_objective
- normalize_titles.py
- expo-updates@~29.0.17
- log_error
- @react-native-async-storage/async-storage
- review_all_manhwas
- react-native-worklets@0.5.1
- expo-file-system
- aplicar_veredito
- expo-status-bar
- downloads.tsx
- react-dom@19.1.0
- @react-navigation/bottom-tabs@^7.4.0
- expo-constants@~18.0.13
- nativewind@^2.0.11
- _alterar_ignore
- expo-font@~14.0.11
- @react-navigation/elements@^2.9.10
- expo-linking@~8.0.12
- jszip@^3.10.1
- react@19.1.0
- react-native-svg@15.12.1
- react-native-web@~0.21.0
- tailwindcss@^3.3.2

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

## Communities (114 total, 40 thin omitted)

### Community 0 - "re"
Cohesion: 0.22
Nodes (7): check(), main(), derive_andamento(), _fix_chars(), is_noise_line(), pick_title_line(), post_id_from_cover()

### Community 1 - "saude.py"
Cohesion: 0.14
Nodes (14): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, classificar(), estado_vazio(), executar(), _executar() (+6 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (33): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+25 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, expo@~54.0.0, expo-glass-effect@~0.1.10, expo-symbols@~1.0.8, expo-system-ui@~6.0.9, @notifee/react-native@^9.1.8, react-native-gesture-handler@~2.28.0, react-native-reanimated@~4.1.1 (+9 more)

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.08
Nodes (57): addReads(), applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterDir(), chapterNumberFor(), cleanupCorrupted() (+49 more)

### Community 7 - "Frontend Dependencies"
Cohesion: 0.07
Nodes (38): dependencies, axios@^1.6.2, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16 (+30 more)

### Community 8 - "Frontend TS Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 9 - "index.tsx"
Cohesion: 0.15
Nodes (18): lucide-react-native@^1.16.0, Checkbox, FilterId, FILTERS, Home(), styles, AddManhwaModal(), AddManhwaModalProps (+10 more)

### Community 10 - "painel/package.json"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16, eslint@^8.56.0 (+28 more)

### Community 11 - "Mobile Package Scripts"
Cohesion: 0.29
Nodes (7): scripts, android, ios, lint, reset-project, start, web

### Community 12 - "downloadChapter"
Cohesion: 0.25
Nodes (5): createLimiter(), Limiter, runPages(), TimeoutError, withTimeout()

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.11
Nodes (29): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios(), newScrollToken() (+21 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.14
Nodes (17): import_from_telegram(), TelegramImportRequest, check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco() (+9 more)

### Community 15 - "_run_once"
Cohesion: 0.09
Nodes (18): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft, _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit() (+10 more)

### Community 16 - "downloads.tsx"
Cohesion: 0.17
Nodes (18): expo-image@~3.0.11, buildRow(), resolveCoverUri(), RowInfo, ANDAMENTO_BADGE, CbzFile, ManhwaCard(), ManhwaCardProps (+10 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 18 - "TrelloClient"
Cohesion: 0.10
Nodes (13): network_reason(), redact(), send_telegram_message(), _build_session(), resolve_list_ids(), TrelloNetworkError, card_url(), _describe_network_error() (+5 more)

### Community 19 - "json"
Cohesion: 0.17
Nodes (11): _cli(), cli_disponivel(), _erro_geral(), esta_logado(), IaIndisponivel, interpretar_saida(), montar_prompt(), verificar() (+3 more)

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 21 - "TelegramManhwaScraper"
Cohesion: 0.09
Nodes (6): carregar_amostra(), LegacyScraper, main(), medir(), classify_telegram_error(), TelegramManhwaScraper

### Community 22 - "test_chapter_progress_dedup.py"
Cohesion: 0.12
Nodes (11): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), ChapterProgress, registros(), check(), estado(), linha() (+3 more)

### Community 24 - "Instruções para Agentes 🤖"
Cohesion: 0.29
Nodes (6): Como editar este arquivo corretamente, 🔍 Como se Orientar (Instruções para Agentes), Exemplo de fluxo, Instruções para Agentes 🤖, 📝 Manutenção deste Arquivo (Obrigatório para Agentes), 🎯 Próximos Passos (Para a IA)

### Community 28 - "🤖 Automação Trello ↔ Claude Code"
Cohesion: 0.20
Nodes (9): 0. Antes de começar — checklist rápido no seu terminal, 1. Ajustar as listas do Trello, 2. Credenciais do Trello, 3. Bot do Telegram (avisos), 4. Configurar o `.env`, 5. Rodar, 6. Uso no dia a dia, 7. Limitações conhecidas (v1) (+1 more)

### Community 30 - "test_cbz_pages.py"
Cohesion: 0.18
Nodes (15): dimensoes_imagem(), dimensoes_paginas(), _jpeg(), listar_paginas(), _medir(), _valido(), bmp(), check() (+7 more)

### Community 31 - "test_delete_ignora_import.py"
Cohesion: 0.15
Nodes (11): delete_manhwa(), listar_ignorados(), restaurar_ignorado(), apagar(), check(), existe(), ler(), novo() (+3 more)

### Community 34 - "sync-queue.ts"
Cohesion: 0.17
Nodes (18): expo-router@~6.0.23, RootLayout(), setupDownloadNotificationPress(), adoptServerCurrentChapter(), saveLocalScroll(), ChapterReadOp, drainQueue(), DrainResult (+10 more)

### Community 36 - "test_timestamp_sync.py"
Cohesion: 0.12
Nodes (14): _buscar_progress(), _cliente_esta_velho(), get_manhwas(), _ordem(), get_scroll(), _iso_utc(), _mark_previous_chapters_read(), _parse_client_ts() (+6 more)

### Community 37 - "usage_guard.py"
Cohesion: 0.09
Nodes (14): apply(), ApplyCallAndThresholdTests, ExtractFiveHourWindowTests, FakeClock, GuardFlowTestCase, PauseResumeTests, rate_limit_info(), apply_call() (+6 more)

### Community 38 - "ref_react"
Cohesion: 0.07
Nodes (62): Home(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), ANDAMENTO_BADGE, CbzFile, ManhwaCard() (+54 more)

### Community 40 - "test_auto_mark_read.py"
Cohesion: 0.10
Nodes (12): _capitulos_nao_lidos(), _extract_chapter_number(), _list_cbz_files_async(), list_manhwa_files(), _preencher_lidos(), _reconciliar_status(), _reconciliar_status_pos_sync(), _scan_cbz_files() (+4 more)

### Community 41 - "backend/README.md"
Cohesion: 0.36
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 42 - "state.py"
Cohesion: 0.24
Nodes (10): _default_state(), get_card(), load(), load_usage(), _read_json(), save(), save_usage(), set_card() (+2 more)

### Community 43 - "database.py"
Cohesion: 0.07
Nodes (16): _connect_with_retry(), create_tables(), drop_tables(), get_db(), is_connection_closed_error(), is_transient_db_error(), _safe_close(), safe_rollback() (+8 more)

### Community 44 - "git_ops.py"
Cohesion: 0.16
Nodes (19): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+11 more)

### Community 45 - "main.py"
Cohesion: 0.06
Nodes (29): create_manhwa(), _curar_pasta_download(), download_all_manhwas(), download_one_manhwa(), _env_int(), get_telegram_scraper(), _iniciar_traducao_pos_sync(), _ler_banco_para_simulacao() (+21 more)

### Community 46 - "logging_setup.py"
Cohesion: 0.11
Nodes (6): get_logger(), RedactingFormatter, setup_logging(), ParseThresholdTests, describe_config(), parse_threshold()

### Community 47 - "3. Mobile (Expo / React Native)"
Cohesion: 0.18
Nodes (11): 1. Backend (FastAPI / Python), 2. Frontend (Next.js / React Web), 3. Mobile (Expo / React Native), 4. Automação Trello ↔ Claude Code, 🕒 Comparação de timestamps na sincronização (app offline ↔ banco), ⚙️ Configurações Importantes, 📶 Detecção de conectividade / modo offline, 📁 Estrutura Interna (`/mobile`) (+3 more)

### Community 48 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 49 - "Arquitetura do app (mobile)"
Cohesion: 0.20
Nodes (10): Arquitetura do app (mobile), Cache local / leitura (`src/lib/cache.ts`), 🚨 Contrato do foreground service (`registerForegroundService`) — LER antes de mexer, Download (`src/lib/download-manager.ts` + `background-download.ts`), Entregar via `eas update` (autorizado pro Claude), Fila offline (`src/lib/sync-queue.ts`), Leitor (`src/components/CbzReader.tsx` + `src/lib/reader-store.ts` + `ReaderHost.tsx`), Nativo / build (+2 more)

### Community 50 - "image-size.ts"
Cohesion: 0.16
Nodes (17): activeProbeSessions, ascii(), B64_LOOKUP, base64ToBytes(), i32le(), ImageSize, jpegSize(), parseImageSize() (+9 more)

### Community 51 - "Manhwa"
Cohesion: 0.12
Nodes (18): Manhwa, check(), criar_pasta(), rodar(), sincronizar(), status_de(), cenarios(), check() (+10 more)

### Community 52 - "tempfile"
Cohesion: 0.08
Nodes (15): _cbz_path(), download_cbz_file(), get_cbz_info(), get_cbz_page(), ping(), root(), saude_listar(), saude_status() (+7 more)

### Community 53 - "test_traducao.py"
Cohesion: 0.26
Nodes (5): _corte_banner(), detectar_blocos(), folhas_de_leitura(), montar_tira(), visao_geral()

### Community 54 - "mobile/package.json"
Cohesion: 0.15
Nodes (12): expo-build-properties@~1.0.10, expo-device@~8.0.10, expo-navigation-bar@~5.0.10, @react-navigation/native@^7.1.8, main, name, private, version (+4 more)

### Community 56 - "README.md"
Cohesion: 0.20
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup, Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão)

### Community 57 - "test_rename_manhwa.py"
Cohesion: 0.31
Nodes (8): get_manhwa(), check(), criar_pasta(), novo_manhwa(), pasta(), renomear(), rodar(), titulo()

### Community 58 - "job.py"
Cohesion: 0.21
Nodes (10): elegivel(), estado_vazio(), _executar(), _gravar(), iniciar(), _norm(), resolver_slug(), rodando() (+2 more)

### Community 59 - "os"
Cohesion: 0.22
Nodes (8): capitulos_locais(), _comicinfo(), gravar_registro(), ler_registro(), limpar_apos_telegram(), nome_arquivo(), numero_capitulo(), traduzir_capitulo()

### Community 61 - "Manhwa Tracker — Mobile"
Cohesion: 0.33
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Mobile, Rodando em dev, Rotas, Setup

### Community 62 - "frontend/app/layout.tsx"
Cohesion: 0.20
Nodes (3): inter, metadata, metadata

### Community 63 - "theme.ts"
Cohesion: 0.18
Nodes (6): BottomTabInset, Colors, Fonts, MaxContentWidth, Spacing, ThemeColor

### Community 64 - "test_saude.py"
Cohesion: 0.21
Nodes (12): esperar(), check(), dias(), FakeScraper, ler(), novo(), ok(), parte_ia_fora() (+4 more)

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 66 - "reader-store.ts"
Cohesion: 0.28
Nodes (11): ReaderHost(), closeReader(), emit(), getState(), listeners, navigateReader(), ReaderFile, ReaderRequest (+3 more)

### Community 69 - "link_key"
Cohesion: 0.20
Nodes (6): _marcar_como_existente(), _motivo_existente(), _motivo_morto(), _resumo_simulacao(), link_key(), title_key()

### Community 70 - "asura.py"
Cohesion: 0.24
Nodes (5): baixar_imagem(), buscar(), capitulos(), _get(), paginas()

### Community 71 - "ia_local.py"
Cohesion: 0.26
Nodes (8): _chat(), _estilo_pelos_pixels(), _json(), ler_falas(), _medir(), _recorte_png(), traduzir(), traduzir_falas()

### Community 74 - "diagramacao.py"
Cohesion: 0.25
Nodes (4): diagramar(), inclinacao(), _layout(), _quebrar()

### Community 75 - "ManhwaSaude"
Cohesion: 0.22
Nodes (7): _ids_mortos(), _ler_existentes(), _ler_mortos(), _persist_telegram_import(), ManhwaSaude, contar_manhwas(), parte_import()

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

### Community 83 - "proc_utils.py"
Cohesion: 0.40
Nodes (3): _manual_path_search(), resolve_command(), 8. Troubleshooting rápido

### Community 85 - "devDependencies"
Cohesion: 0.22
Nodes (9): devDependencies, eslint@^9.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2, eslint, @types/react, typescript (+1 more)

### Community 86 - "eslint.config.js"
Cohesion: 0.33
Nodes (4): { defineConfig }, expoConfig, eslint-config-expo@~10.0.0, eslint-config-expo

### Community 88 - "normalize_titles.py"
Cohesion: 0.22
Nodes (5): _titulo_final(), _pasta(), run(), normalize_title(), title_parts_keys()

### Community 90 - "log_error"
Cohesion: 0.15
Nodes (4): log_error(), lifespan(), unhandled_exception_handler(), verify_token()

### Community 92 - "review_all_manhwas"
Cohesion: 0.22
Nodes (6): run(), snapshot(), _persist_sync_updates(), review_all_manhwas(), read_stats_with_retry(), review_one_manhwa()

### Community 96 - "aplicar_veredito"
Cohesion: 0.40
Nodes (3): aplicar_veredito(), ia_um(), rotulo_pela_ia()

### Community 100 - "downloads.tsx"
Cohesion: 0.17
Nodes (18): react-native@0.81.5, react-native-safe-area-context@~5.6.2, Downloads(), formatBytes(), isNotStarted(), poolMap(), Unit, getLocalChaptersDetailed() (+10 more)

### Community 105 - "_alterar_ignore"
Cohesion: 0.50
Nodes (3): add_ignore(), mudar(), _alterar_ignore()

## Knowledge Gaps
- **11 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 637 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **40 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Manhwa` connect `Manhwa` to `test_saude.py`, `saude.py`, `test_timestamp_sync.py`, `test_auto_mark_read.py`, `ManhwaSaude`, `main.py`, `test_review_all_partial.py`, `test_telegram_import.py`, `tempfile`, `TelegramManhwaScraper`, `test_chapter_progress_dedup.py`, `normalize_titles.py`, `test_rename_manhwa.py`, `job.py`, `review_all_manhwas`, `test_delete_ignora_import.py`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 39 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 39 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1354679802955665 - nodes in this community are weakly interconnected._
- **Why does `react-native` connect `downloads.tsx` to `sync-queue.ts`, `background-download.ts`, `ref_react`, `index.tsx`, `src/components/CbzReader.tsx`, `downloads.tsx`, `mobile/package.json`, `theme.ts`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Should `background-download.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.10317460317460317 - nodes in this community are weakly interconnected._
- **Why does `TelegramManhwaScraper` connect `TelegramManhwaScraper` to `link_key`, `test_review_all_partial.py`, `telegram_scraper.py`, `main.py`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._