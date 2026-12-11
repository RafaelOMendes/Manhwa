# Graph Report - Manhwa  (2026-12-10)

## Corpus Check
- 150 files · ~144,710 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 5, .bat 5, .ttf 4)

## Summary
- 1839 nodes · 4109 edges · 109 communities (70 shown, 39 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 152 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `337bf9f7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- title_utils.py
- saude.py
- background-download.ts
- Expo App Config (app.json)
- time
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
- rate_limit_info
- reset-project.js
- TelegramManhwaScraper
- models.py
- Graphify Project Pointers
- Instruções para Agentes 🤖
- Frontend ESLint Config
- Next.js Config
- Frontend Tailwind Config
- 🤖 Automação Trello ↔ Claude Code
- withNotifeeForegroundServiceType.js
- test_cbz_pages.py
- json
- sync-queue.ts
- downloadChapter
- src/lib/search.ts
- ref_react
- init_db.py
- backend/README.md
- extract_five_hour_window
- database.py
- git_ops.py
- AsyncSession
- logging_setup.py
- 3. Mobile (Expo / React Native)
- compilerOptions
- Arquitetura do app (mobile)
- TrelloClient
- Manhwa
- numpy
- frontend/lib/search.ts
- mobile/package.json
- claude_prompt.py
- usage_guard.py
- eslint.config.js
- job.py
- os
- FakeClock
- main.py
- frontend/app/layout.tsx
- theme.ts
- _rodar
- Backend Python requirements
- dependencies
- ia.py
- referencia.py
- ocr.py
- ia_local.py
- CLAUDE.md
- .claude/CLAUDE.md
- expo-device@~8.0.10
- test_delete_ignora_import.py
- test_review_all_partial.py
- 📚 Manhwa Tracker
- expo-splash-screen@~31.0.13
- Arquitetura do app mobile (leitura offline)
- painel/.eslintrc.json
- expo-file-system
- exemplos.py
- expo-updates@~29.0.17
- devDependencies
- typing
- expo-font@~14.0.11
- README.md
- react@19.1.0
- jszip@^3.10.1
- react-native-reanimated@~4.1.1
- react-native-svg@15.12.1
- Manhwa Tracker — Mobile
- react-native-web@~0.21.0
- unhandled_exception_handler
- expo-status-bar
- @react-navigation/bottom-tabs@^7.4.0
- expo-network@~8.0.8
- tailwindcss@^3.3.2
- Painel de controle
- expo-web-browser@~15.0.11
- expo-build-properties@~1.0.10
- expo-navigation-bar
- @notifee/react-native
- react-native-screens@~4.16.0
- @react-navigation/native@^7.1.8

## God Nodes (most connected - your core abstractions)
1. `Manhwa` - 72 edges
2. `CbzReader()` - 27 edges
3. `handle_dev()` - 24 edges
4. `Changelog (mobile)` - 23 edges
5. `TelegramManhwaScraper` - 22 edges
6. `ChapterProgress` - 21 edges
7. `TrelloClient` - 20 edges
8. `ManhwaSaude` - 20 edges
9. `traduzir_capitulo()` - 20 edges
10. `log_error()` - 19 edges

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

## Communities (109 total, 39 thin omitted)

### Community 0 - "title_utils.py"
Cohesion: 0.07
Nodes (24): _buscar_titulos_existentes(), _ids_mortos(), import_from_telegram(), _ler_banco_para_simulacao(), _ler_existentes(), _ler_mortos(), _marcar_como_existente(), _motivo_existente() (+16 more)

### Community 1 - "saude.py"
Cohesion: 0.08
Nodes (32): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, ManhwaSaude, aplicar_veredito(), classificar(), esperar() (+24 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (35): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+27 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "time"
Cohesion: 0.22
Nodes (10): now_iso(), _abrir(), _anexar(), _esperar_estado(), _esperar_resposta(), GeminiIndisponivel, logado(), login() (+2 more)

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.09
Nodes (54): addReads(), applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterDir(), chapterNumberFor(), cleanupCorrupted() (+46 more)

### Community 7 - "Frontend Dependencies"
Cohesion: 0.07
Nodes (38): dependencies, axios@^1.6.2, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16 (+30 more)

### Community 8 - "Frontend TS Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 9 - "index.tsx"
Cohesion: 0.16
Nodes (17): Checkbox, FilterId, FILTERS, Home(), styles, AddManhwaModal(), AddManhwaModalProps, API_BASE (+9 more)

### Community 10 - "painel/package.json"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16, eslint@^8.56.0 (+28 more)

### Community 11 - "Mobile Package Scripts"
Cohesion: 0.29
Nodes (7): scripts, android, ios, lint, reset-project, start, web

### Community 12 - "test_timestamp_sync.py"
Cohesion: 0.07
Nodes (30): _cliente_esta_velho(), get_manhwas(), _ordem(), _iso_utc(), _parse_client_ts(), ScrollUpdate, _to_utc(), update_current_chapter() (+22 more)

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.05
Nodes (63): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios(), newScrollToken() (+55 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.15
Nodes (15): check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco(), main_async(), preparar_banco() (+7 more)

### Community 15 - "_run_once"
Cohesion: 0.09
Nodes (15): _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit(), _parse_stream_json(), _parse_usage_limit_reset(), run_claude_code(), _run_once() (+7 more)

### Community 16 - "downloads.tsx"
Cohesion: 0.11
Nodes (32): buildRow(), Downloads(), formatBytes(), isNotStarted(), poolMap(), resolveCoverUri(), RowInfo, Unit (+24 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 18 - "TrelloClient"
Cohesion: 0.11
Nodes (16): network_reason(), redact(), get_card(), set_card(), send_telegram_message(), TrelloNetworkError, card_url(), _describe_network_error() (+8 more)

### Community 19 - "rate_limit_info"
Cohesion: 0.38
Nodes (4): apply(), ApplyCallAndThresholdTests, rate_limit_info(), should_pause()

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 21 - "TelegramManhwaScraper"
Cohesion: 0.09
Nodes (6): carregar_amostra(), LegacyScraper, main(), medir(), classify_telegram_error(), TelegramManhwaScraper

### Community 22 - "models.py"
Cohesion: 0.11
Nodes (13): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), _remover_duplicatas_progress(), ChapterProgress, _pasta(), run(), check() (+5 more)

### Community 24 - "Instruções para Agentes 🤖"
Cohesion: 0.29
Nodes (6): Como editar este arquivo corretamente, 🔍 Como se Orientar (Instruções para Agentes), Exemplo de fluxo, Instruções para Agentes 🤖, 📝 Manutenção deste Arquivo (Obrigatório para Agentes), 🎯 Próximos Passos (Para a IA)

### Community 28 - "🤖 Automação Trello ↔ Claude Code"
Cohesion: 0.18
Nodes (10): 0. Antes de começar — checklist rápido no seu terminal, 1. Ajustar as listas do Trello, 2. Credenciais do Trello, 3. Bot do Telegram (avisos), 4. Configurar o `.env`, 5. Rodar, 6. Uso no dia a dia, 7. Limitações conhecidas (v1) (+2 more)

### Community 30 - "test_cbz_pages.py"
Cohesion: 0.18
Nodes (15): dimensoes_imagem(), dimensoes_paginas(), _jpeg(), listar_paginas(), _medir(), _valido(), bmp(), check() (+7 more)

### Community 31 - "json"
Cohesion: 0.26
Nodes (5): _erro_geral(), esta_logado(), interpretar_saida(), montar_prompt(), verificar()

### Community 34 - "sync-queue.ts"
Cohesion: 0.19
Nodes (13): RootLayout(), setupDownloadNotificationPress(), adoptServerCurrentChapter(), saveLocalScroll(), ChapterReadOp, drainQueue(), DrainResult, parseSyncResponse() (+5 more)

### Community 36 - "downloadChapter"
Cohesion: 0.25
Nodes (6): createLimiter(), Limiter, retryUnlessTimeout(), runPages(), TimeoutError, withTimeout()

### Community 37 - "src/lib/search.ts"
Cohesion: 0.13
Nodes (21): ACRONYM_SKIP, acronymScore(), acronymsOf(), allowedTypos(), buildSearchIndex(), editDistance(), IndexedEntry, isSpelledAcronym() (+13 more)

### Community 38 - "ref_react"
Cohesion: 0.09
Nodes (46): Aba, ABAS, Painel(), DeleteModal(), data(), EditManhwaModal(), Props, VAZIO (+38 more)

### Community 40 - "init_db.py"
Cohesion: 0.25
Nodes (5): create_tables(), drop_tables(), check_database_connection(), initialize_database(), main()

### Community 41 - "backend/README.md"
Cohesion: 0.36
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 43 - "database.py"
Cohesion: 0.09
Nodes (10): _connect_with_retry(), get_db(), is_connection_closed_error(), is_transient_db_error(), _safe_close(), safe_rollback(), check(), FakeDialect (+2 more)

### Community 44 - "git_ops.py"
Cohesion: 0.16
Nodes (19): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+11 more)

### Community 45 - "AsyncSession"
Cohesion: 0.09
Nodes (17): _buscar_progress(), _cbz_path(), download_cbz_file(), get_cbz_info(), get_cbz_page(), get_manhwa(), get_scroll(), ping() (+9 more)

### Community 46 - "logging_setup.py"
Cohesion: 0.10
Nodes (10): get_logger(), RedactingFormatter, setup_logging(), _default_state(), load(), _read_json(), save(), _write_json() (+2 more)

### Community 47 - "3. Mobile (Expo / React Native)"
Cohesion: 0.18
Nodes (11): 1. Backend (FastAPI / Python), 2. Frontend (Next.js / React Web), 3. Mobile (Expo / React Native), 4. Automação Trello ↔ Claude Code, 🕒 Comparação de timestamps na sincronização (app offline ↔ banco), ⚙️ Configurações Importantes, 📶 Detecção de conectividade / modo offline, 📁 Estrutura Interna (`/mobile`) (+3 more)

### Community 48 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 49 - "Arquitetura do app (mobile)"
Cohesion: 0.20
Nodes (10): Arquitetura do app (mobile), Cache local / leitura (`src/lib/cache.ts`), 🚨 Contrato do foreground service (`registerForegroundService`) — LER antes de mexer, Download (`src/lib/download-manager.ts` + `background-download.ts`), Entregar via `eas update` (autorizado pro Claude), Fila offline (`src/lib/sync-queue.ts`), Leitor (`src/components/CbzReader.tsx` + `src/lib/reader-store.ts` + `ReaderHost.tsx`), Nativo / build (+2 more)

### Community 50 - "TrelloClient"
Cohesion: 0.13
Nodes (3): _build_session(), resolve_list_ids(), TrelloClient

### Community 51 - "Manhwa"
Cohesion: 0.10
Nodes (19): run(), snapshot(), ManhwaUpdate, _persist_sync_updates(), review_all_manhwas(), read_stats_with_retry(), review_one_manhwa(), update_manhwa() (+11 more)

### Community 52 - "numpy"
Cohesion: 0.14
Nodes (10): _corte_banner(), detectar_blocos(), folhas_de_leitura(), montar_tira(), visao_geral(), diagramar(), inclinacao(), _layout() (+2 more)

### Community 53 - "frontend/lib/search.ts"
Cohesion: 0.11
Nodes (32): Home(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), ANDAMENTO_BADGE, CbzFile, ManhwaCard() (+24 more)

### Community 54 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo-glass-effect@~0.1.10, expo-symbols@~1.0.8, nativewind@^2.0.11, react-native-worklets@0.5.1, @react-navigation/elements@^2.9.10, main, name, private (+6 more)

### Community 55 - "claude_prompt.py"
Cohesion: 0.33
Nodes (4): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft

### Community 56 - "usage_guard.py"
Cohesion: 0.14
Nodes (11): load_usage(), save_usage(), GuardFlowTestCase, PauseResumeTests, apply_call(), _clear_pause(), describe_config(), _fmt_pct() (+3 more)

### Community 57 - "eslint.config.js"
Cohesion: 0.33
Nodes (4): { defineConfig }, expoConfig, eslint-config-expo@~10.0.0, eslint-config-expo

### Community 58 - "job.py"
Cohesion: 0.11
Nodes (21): check(), _retomada(), agendar_retomada(), elegivel(), _esperar_e_retomar(), estado_vazio(), _executar(), _gravar() (+13 more)

### Community 59 - "os"
Cohesion: 0.12
Nodes (20): log_error(), capitulos_locais(), _comicinfo(), _contexto(), exemplos_da_scan(), finalizar(), _gravar_cbz(), gravar_registro() (+12 more)

### Community 61 - "main.py"
Cohesion: 0.04
Nodes (40): _capitulos_nao_lidos(), create_manhwa(), _curar_pasta_download(), download_all_manhwas(), download_one_manhwa(), _env_int(), _extract_chapter_number(), get_telegram_scraper() (+32 more)

### Community 62 - "frontend/app/layout.tsx"
Cohesion: 0.20
Nodes (3): inter, metadata, metadata

### Community 63 - "theme.ts"
Cohesion: 0.18
Nodes (6): BottomTabInset, Colors, Fonts, MaxContentWidth, Spacing, ThemeColor

### Community 64 - "_rodar"
Cohesion: 0.60
Nodes (5): cli_disponivel(), _rodar(), mostrar(), pode_seguir(), um()

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 66 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, expo@~54.0.0, expo-constants@~18.0.13, expo-image@~3.0.11, expo-linking@~8.0.12, expo-router@~6.0.23, expo-system-ui@~6.0.9, lucide-react-native@^1.16.0 (+11 more)

### Community 67 - "ia.py"
Cohesion: 0.15
Nodes (13): _cli(), IaIndisponivel, ia_deslogada(), extrair_json(), escolher_slug(), guia_estilo(), _marcas(), motor() (+5 more)

### Community 69 - "referencia.py"
Cohesion: 0.15
Nodes (8): alinhar(), capitulos_br(), _decodificar(), _dp(), extrair(), _falas(), par_limpo(), _tira_do_cbz()

### Community 70 - "ocr.py"
Cohesion: 0.20
Nodes (8): disponivel(), _ler(), ler_blocos(), _motor(), _parece_lixo(), tamanho_relativo(), usa_gpu(), modo()

### Community 71 - "ia_local.py"
Cohesion: 0.20
Nodes (9): _ler_pt(), _chat(), _estilo_pelos_pixels(), _json(), ler_falas(), _medir(), _recorte_png(), traduzir() (+1 more)

### Community 75 - "test_delete_ignora_import.py"
Cohesion: 0.13
Nodes (13): delete_manhwa(), listar_ignorados(), restaurar_ignorado(), apagar(), check(), existe(), ler(), novo() (+5 more)

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.09
Nodes (13): BareScraper, check(), FakeClient, FakeFilenameAttr, FakeMessage, FakeScraper, instalar_scraper_falso(), ler_banco() (+5 more)

### Community 78 - "📚 Manhwa Tracker"
Cohesion: 0.16
Nodes (13): Backend (FastAPI / Python), Frontend (Next.js / React Web), Manhwa Tracker Architecture Overview, fastapi==0.109.0, API Endpoints (resumido), API (resumo), Autor, Estrutura do Projeto (+5 more)

### Community 80 - "Arquitetura do app mobile (leitura offline)"
Cohesion: 0.19
Nodes (6): Mobile (Expo / React Native), Arquitetura do app mobile (leitura offline), Expo SDK 54 (mobile), mobile/CLAUDE.md (aponta para AGENTS.md), Welcome to your Expo app (README starter), Leitor .cbz integrado (web e mobile)

### Community 83 - "exemplos.py"
Cohesion: 0.18
Nodes (8): _achar(), extrair_pares(), _gravar_registro(), _ler_registro(), _num(), para_prompt(), preparar(), _tira_cbz()

### Community 85 - "devDependencies"
Cohesion: 0.22
Nodes (9): devDependencies, eslint@^9.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2, eslint, @types/react, typescript (+1 more)

### Community 86 - "typing"
Cohesion: 0.27
Nodes (5): baixar_imagem(), buscar(), capitulos(), _get(), paginas()

### Community 88 - "README.md"
Cohesion: 0.20
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup, Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão)

### Community 93 - "Manhwa Tracker — Mobile"
Cohesion: 0.33
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Mobile, Rodando em dev, Rotas, Setup

### Community 105 - "Painel de controle"
Cohesion: 0.50
Nodes (3): Abas, Painel de controle, Regras

## Knowledge Gaps
- **11 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 689 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **39 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Manhwa` connect `Manhwa` to `title_utils.py`, `saude.py`, `_rodar`, `test_delete_ignora_import.py`, `test_timestamp_sync.py`, `AsyncSession`, `test_review_all_partial.py`, `test_telegram_import.py`, `TelegramManhwaScraper`, `models.py`, `job.py`, `main.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 40 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `title_utils.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06578947368421052 - nodes in this community are weakly interconnected._
- **Why does `TelegramManhwaScraper` connect `TelegramManhwaScraper` to `title_utils.py`, `test_review_all_partial.py`, `main.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0750151240169389 - nodes in this community are weakly interconnected._
- **Should `background-download.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.09957325746799431 - nodes in this community are weakly interconnected._