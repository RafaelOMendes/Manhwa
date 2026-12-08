# Graph Report - Manhwa  (2026-12-08)

## Corpus Check
- 143 files · ~128,843 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 5, .bat 5, .ttf 4)

## Summary
- 1699 nodes · 3753 edges · 116 communities (75 shown, 41 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 141 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `58fadd0f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- title_utils.py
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
- models.py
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
- test_usage_guard.py
- tempfile
- tempfile
- test_traducao.py
- mobile/package.json
- TrelloClient
- README.md
- Manhwa
- job.py
- os
- Manhwa Tracker — Mobile
- frontend/app/layout.tsx
- theme.ts
- test_saude.py
- Backend Python requirements
- download_all_manhwas
- expo-network@~8.0.8
- re
- asura.py
- ia_local.py
- CLAUDE.md
- .claude/CLAUDE.md
- diagramacao.py
- TelegramManhwaScraper
- test_review_all_partial.py
- 📚 Manhwa Tracker
- Painel de controle
- Arquitetura do app mobile (leitura offline)
- painel/.eslintrc.json
- test_timestamp_sync.py
- init_db.py
- expo-splash-screen@~31.0.13
- devDependencies
- eslint.config.js
- test_auto_mark_read.py
- extract_five_hour_window
- expo-updates@~29.0.17
- log_error
- chapter_progress_dedup.py
- asyncio
- react-native-worklets@0.5.1
- FakeClient
- BareScraper
- expo-device@~8.0.10
- expo-status-bar
- network.ts
- react-dom@19.1.0
- @react-navigation/bottom-tabs@^7.4.0
- expo-glass-effect@~0.1.10
- nativewind@^2.0.11
- delete_manhwa
- expo-font@~14.0.11
- expo-navigation-bar
- expo-symbols@~1.0.8
- react-native-reanimated@~4.1.1
- react@19.1.0
- react-native-svg@15.12.1
- react-native-safe-area-context
- tailwindcss@^3.3.2
- react-native-screens@~4.16.0
- @react-navigation/native@^7.1.8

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

## Communities (116 total, 41 thin omitted)

### Community 0 - "title_utils.py"
Cohesion: 0.08
Nodes (24): _ids_mortos(), import_from_telegram(), _ler_banco_para_simulacao(), _ler_existentes(), _ler_mortos(), _marcar_como_existente(), _motivo_existente(), _motivo_morto() (+16 more)

### Community 1 - "saude.py"
Cohesion: 0.10
Nodes (18): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, saude_ia_um(), aplicar_veredito(), classificar(), estado_vazio() (+10 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (35): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+27 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, expo-constants@~18.0.13, expo-linking@~8.0.12, expo-system-ui@~6.0.9, jszip@^3.10.1, lucide-react-native@^1.16.0, @notifee/react-native@^9.1.8, react-native@0.81.5 (+9 more)

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.10
Nodes (50): addReads(), applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterDir(), chapterNumberFor(), cleanupCorrupted() (+42 more)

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

### Community 12 - "downloadChapter"
Cohesion: 0.25
Nodes (6): createLimiter(), Limiter, retryUnlessTimeout(), runPages(), TimeoutError, withTimeout()

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.05
Nodes (58): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios(), newScrollToken() (+50 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.15
Nodes (15): check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco(), main_async(), preparar_banco() (+7 more)

### Community 15 - "_run_once"
Cohesion: 0.09
Nodes (17): _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit(), _parse_stream_json(), _parse_usage_limit_reset(), run_claude_code(), _run_once() (+9 more)

### Community 16 - "downloads.tsx"
Cohesion: 0.13
Nodes (26): expo-image@~3.0.11, buildRow(), Downloads(), formatBytes(), isNotStarted(), poolMap(), resolveCoverUri(), RowInfo (+18 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 18 - "TrelloClient"
Cohesion: 0.11
Nodes (14): network_reason(), redact(), send_telegram_message(), TrelloNetworkError, card_url(), _describe_network_error(), _extract_objective(), handle_doing() (+6 more)

### Community 19 - "json"
Cohesion: 0.18
Nodes (10): _cli(), _erro_geral(), esta_logado(), IaIndisponivel, interpretar_saida(), montar_prompt(), verificar(), ia_deslogada() (+2 more)

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 22 - "models.py"
Cohesion: 0.16
Nodes (9): ChapterProgress, _pasta(), run(), check(), estado(), linha(), novo_banco(), rodar() (+1 more)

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
Cohesion: 0.27
Nodes (7): lifespan(), apagar(), check(), existe(), ler(), novo(), rodar()

### Community 34 - "sync-queue.ts"
Cohesion: 0.13
Nodes (22): expo-router@~6.0.23, RootLayout(), setupDownloadNotificationPress(), adoptServerCurrentChapter(), clearLocalScrollFor(), getLocalScrollEntry(), loadScrollMap(), saveLocalScroll() (+14 more)

### Community 36 - "test_timestamp_sync.py"
Cohesion: 0.14
Nodes (10): _cliente_esta_velho(), get_manhwas(), _ordem(), _iso_utc(), _mark_previous_chapters_read(), _parse_client_ts(), _remover_duplicatas_progress(), _to_utc() (+2 more)

### Community 37 - "usage_guard.py"
Cohesion: 0.15
Nodes (10): load_usage(), GuardFlowTestCase, PauseResumeTests, apply_call(), _clear_pause(), describe_config(), _fmt_pct(), _fmt_time() (+2 more)

### Community 38 - "ref_react"
Cohesion: 0.07
Nodes (62): Home(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), ANDAMENTO_BADGE, CbzFile, ManhwaCard() (+54 more)

### Community 40 - "test_auto_mark_read.py"
Cohesion: 0.13
Nodes (8): _capitulos_nao_lidos(), _extract_chapter_number(), _list_cbz_files_async(), list_manhwa_files(), _preencher_lidos(), _reconciliar_status(), _reconciliar_status_pos_sync(), _scan_cbz_files()

### Community 41 - "backend/README.md"
Cohesion: 0.36
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 42 - "state.py"
Cohesion: 0.33
Nodes (8): _default_state(), get_card(), load(), _read_json(), save(), save_usage(), set_card(), _write_json()

### Community 43 - "database.py"
Cohesion: 0.16
Nodes (5): _safe_close(), check(), FakeDialect, main(), tenta()

### Community 44 - "git_ops.py"
Cohesion: 0.16
Nodes (19): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+11 more)

### Community 45 - "main.py"
Cohesion: 0.11
Nodes (15): create_manhwa(), _env_int(), get_telegram_scraper(), Manhwa, ManhwaBase, ManhwaCreate, ManhwaUpdate, saude_verificar() (+7 more)

### Community 46 - "logging_setup.py"
Cohesion: 0.12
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

### Community 50 - "test_usage_guard.py"
Cohesion: 0.14
Nodes (7): apply(), ApplyCallAndThresholdTests, FakeClock, ParseThresholdTests, rate_limit_info(), parse_threshold(), should_pause()

### Community 51 - "tempfile"
Cohesion: 0.18
Nodes (11): check(), recusado(), rodar(), check(), criar_pasta(), rodar(), sincronizar(), status_de() (+3 more)

### Community 52 - "tempfile"
Cohesion: 0.09
Nodes (15): _buscar_progress(), _cbz_path(), download_cbz_file(), get_cbz_info(), get_cbz_page(), get_manhwa(), get_scroll(), listar_ignorados() (+7 more)

### Community 53 - "test_traducao.py"
Cohesion: 0.17
Nodes (5): _corte_banner(), detectar_blocos(), folhas_de_leitura(), montar_tira(), visao_geral()

### Community 54 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo-build-properties@~1.0.10, expo-file-system@~19.0.22, expo-web-browser@~15.0.11, @react-native-async-storage/async-storage@2.2.0, react-native-web@~0.21.0, main, name, private (+6 more)

### Community 55 - "TrelloClient"
Cohesion: 0.13
Nodes (3): _build_session(), resolve_list_ids(), TrelloClient

### Community 56 - "README.md"
Cohesion: 0.20
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup, Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão)

### Community 57 - "Manhwa"
Cohesion: 0.16
Nodes (11): traducao_configurar(), TraducaoConfig, update_manhwa(), Manhwa, check(), criar_pasta(), novo_manhwa(), pasta() (+3 more)

### Community 58 - "job.py"
Cohesion: 0.15
Nodes (12): cli_disponivel(), ManhwaTraducao, elegivel(), estado_vazio(), _executar(), _gravar(), iniciar(), _norm() (+4 more)

### Community 59 - "os"
Cohesion: 0.23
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
Cohesion: 0.17
Nodes (15): ManhwaSaude, esperar(), check(), contar_manhwas(), dias(), FakeScraper, ler(), novo() (+7 more)

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 66 - "download_all_manhwas"
Cohesion: 0.15
Nodes (10): _curar_pasta_download(), download_all_manhwas(), download_one_manhwa(), _iniciar_traducao_pos_sync(), _manhwa_download_dir(), _pasta_do_manhwa(), _pasta_existente(), _pasta_para_traducao() (+2 more)

### Community 69 - "re"
Cohesion: 0.18
Nodes (8): _achar(), extrair_pares(), _gravar_registro(), _ler_registro(), _num(), para_prompt(), preparar(), _tira_cbz()

### Community 70 - "asura.py"
Cohesion: 0.23
Nodes (5): baixar_imagem(), buscar(), capitulos(), _get(), paginas()

### Community 71 - "ia_local.py"
Cohesion: 0.22
Nodes (9): _ler_pt(), _chat(), _estilo_pelos_pixels(), _json(), ler_falas(), _medir(), _recorte_png(), traduzir() (+1 more)

### Community 74 - "diagramacao.py"
Cohesion: 0.25
Nodes (4): diagramar(), inclinacao(), _layout(), _quebrar()

### Community 75 - "TelegramManhwaScraper"
Cohesion: 0.18
Nodes (5): carregar_amostra(), LegacyScraper, main(), medir(), TelegramManhwaScraper

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.13
Nodes (11): check(), FakeFilenameAttr, FakeMessage, FakeScraper, instalar_scraper_falso(), ler_banco(), main_async(), preparar_banco() (+3 more)

### Community 78 - "📚 Manhwa Tracker"
Cohesion: 0.16
Nodes (13): Backend (FastAPI / Python), Frontend (Next.js / React Web), Manhwa Tracker Architecture Overview, fastapi==0.109.0, API Endpoints (resumido), API (resumo), Autor, Estrutura do Projeto (+5 more)

### Community 79 - "Painel de controle"
Cohesion: 0.50
Nodes (3): Abas, Painel de controle, Regras

### Community 80 - "Arquitetura do app mobile (leitura offline)"
Cohesion: 0.19
Nodes (6): Mobile (Expo / React Native), Arquitetura do app mobile (leitura offline), Expo SDK 54 (mobile), mobile/CLAUDE.md (aponta para AGENTS.md), Welcome to your Expo app (README starter), Leitor .cbz integrado (web e mobile)

### Community 82 - "test_timestamp_sync.py"
Cohesion: 0.28
Nodes (9): cenarios(), check(), forcar_updated_at(), forcar_updated_at_scroll(), get_scroll(), ler_manhwa(), patch_chapter(), put_scroll() (+1 more)

### Community 83 - "init_db.py"
Cohesion: 0.25
Nodes (5): create_tables(), drop_tables(), check_database_connection(), initialize_database(), main()

### Community 85 - "devDependencies"
Cohesion: 0.22
Nodes (9): devDependencies, eslint@^9.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2, eslint, @types/react, typescript (+1 more)

### Community 86 - "eslint.config.js"
Cohesion: 0.33
Nodes (4): { defineConfig }, expoConfig, eslint-config-expo@~10.0.0, eslint-config-expo

### Community 87 - "test_auto_mark_read.py"
Cohesion: 0.27
Nodes (6): check(), criar_cbz(), lidos(), patch_chapter(), registros(), rodar()

### Community 90 - "log_error"
Cohesion: 0.08
Nodes (12): get_db(), is_connection_closed_error(), is_transient_db_error(), safe_rollback(), log_error(), _buscar_titulos_existentes(), _persist_sync_updates(), review_all_manhwas() (+4 more)

### Community 91 - "chapter_progress_dedup.py"
Cohesion: 0.28
Nodes (3): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas()

### Community 92 - "asyncio"
Cohesion: 0.22
Nodes (3): _connect_with_retry(), run(), snapshot()

### Community 100 - "network.ts"
Cohesion: 0.29
Nodes (8): expo@~54.0.0, canDetectConnection(), ConnectionKind, ExpoNetworkModule, getConnectionKind(), getModule(), useIsOnCellular(), expo

### Community 105 - "delete_manhwa"
Cohesion: 0.21
Nodes (6): delete_manhwa(), restaurar_ignorado(), add_ignore(), mudar(), _alterar_ignore(), remove_ignore()

## Knowledge Gaps
- **11 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 644 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Manhwa` connect `Manhwa` to `title_utils.py`, `saude.py`, `test_telegram_import.py`, `models.py`, `test_delete_ignora_import.py`, `test_timestamp_sync.py`, `test_auto_mark_read.py`, `main.py`, `tempfile`, `tempfile`, `job.py`, `test_saude.py`, `download_all_manhwas`, `TelegramManhwaScraper`, `test_review_all_partial.py`, `test_timestamp_sync.py`, `test_auto_mark_read.py`, `log_error`, `asyncio`, `delete_manhwa`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 39 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 39 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `title_utils.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07591836734693877 - nodes in this community are weakly interconnected._
- **Why does `8. Troubleshooting rápido` connect `_run_once` to `🤖 Automação Trello ↔ Claude Code`, `TrelloClient`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10476190476190476 - nodes in this community are weakly interconnected._
- **Why does `🤖 Automação Trello ↔ Claude Code` connect `🤖 Automação Trello ↔ Claude Code` to `_run_once`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._