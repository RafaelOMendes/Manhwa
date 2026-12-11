# Graph Report - Manhwa  (2026-12-11)

## Corpus Check
- 155 files · ~179,284 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 5, .bat 5, .ttf 4)

## Summary
- 1934 nodes · 4353 edges · 117 communities (72 shown, 45 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 162 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `19710393`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- re
- saude.py
- background-download.ts
- Expo App Config (app.json)
- mistral_api.py
- Project Architecture Docs
- cache.ts
- Frontend Dependencies
- Frontend TS Config
- index.tsx
- painel/package.json
- Mobile Package Scripts
- Manhwa
- src/components/CbzReader.tsx
- test_telegram_import.py
- frontend/lib/search.ts
- sync-queue.ts
- Mobile TS Config
- watcher.py
- unhandled_exception_handler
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
- AsyncSession
- os
- state.py
- src/lib/search.ts
- ref_react
- gemini_api.py
- backend/README.md
- exemplos_br.py
- database.py
- git_ops.py
- logging_setup.py
- claude_runner.py
- 3. Mobile (Expo / React Native)
- compilerOptions
- Arquitetura do app (mobile)
- claude_prompt.py
- .topic_health
- numpy
- downloadChapter
- mobile/package.json
- extract_five_hour_window
- test_usage_guard.py
- job.py
- os
- main.py
- frontend/app/layout.tsx
- theme.ts
- json
- Backend Python requirements
- dependencies
- gpt_api.py
- referencia.py
- ocr.py
- ia_local.py
- CLAUDE.md
- .claude/CLAUDE.md
- ia.py
- test_delete_ignora_import.py
- test_review_all_partial.py
- 📚 Manhwa Tracker
- test_auto_mark_read.py
- Arquitetura do app mobile (leitura offline)
- painel/.eslintrc.json
- exemplos.py
- tempfile
- devDependencies
- expo-network@~8.0.8
- diagramacao.py
- README.md
- expo-splash-screen@~31.0.13
- @notifee/react-native
- update_current_chapter
- Manhwa Tracker — Mobile
- expo-file-system
- FakeClient
- expo-build-properties@~1.0.10
- expo-status-bar
- FakeScraper
- downloads.tsx
- BareScraper
- nativewind@^2.0.11
- FakeFilenameAttr
- Painel de controle
- expo-font@~14.0.11
- expo-symbols@~1.0.8
- expo-updates@~29.0.17
- expo-navigation-bar
- react@19.1.0
- react-dom@19.1.0
- @react-native-async-storage/async-storage
- react-native-screens@~4.16.0
- react-native-svg@15.12.1
- react-native-web@~0.21.0
- react-native-worklets@0.5.1
- @react-navigation/bottom-tabs@^7.4.0
- @react-navigation/elements@^2.9.10
- tailwindcss@^3.3.2

## God Nodes (most connected - your core abstractions)
1. `Manhwa` - 72 edges
2. `CbzReader()` - 27 edges
3. `handle_dev()` - 24 edges
4. `Changelog (mobile)` - 23 edges
5. `TelegramManhwaScraper` - 22 edges
6. `traduzir_capitulo()` - 22 edges
7. `ChapterProgress` - 21 edges
8. `TrelloClient` - 20 edges
9. `ManhwaSaude` - 20 edges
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

## Communities (117 total, 45 thin omitted)

### Community 0 - "re"
Cohesion: 0.07
Nodes (24): _buscar_titulos_existentes(), _ids_mortos(), import_from_telegram(), _ler_banco_para_simulacao(), _ler_existentes(), _ler_mortos(), _marcar_como_existente(), _motivo_existente() (+16 more)

### Community 1 - "saude.py"
Cohesion: 0.07
Nodes (32): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, ManhwaSaude, aplicar_veredito(), classificar(), esperar() (+24 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (34): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+26 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "mistral_api.py"
Cohesion: 0.23
Nodes (12): extrair_json(), extrair_json(), _gerar_json(), chave(), configurado(), _corpo(), escolher_modelo(), extrair_json() (+4 more)

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.09
Nodes (52): RootLayout(), setupDownloadNotificationPress(), addReads(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterNumberFor(), cleanupCorrupted() (+44 more)

### Community 7 - "Frontend Dependencies"
Cohesion: 0.07
Nodes (38): dependencies, axios@^1.6.2, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16 (+30 more)

### Community 8 - "Frontend TS Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 9 - "index.tsx"
Cohesion: 0.14
Nodes (20): Checkbox, FilterId, FILTERS, Home(), styles, AddManhwaModal(), AddManhwaModalProps, API_BASE (+12 more)

### Community 10 - "painel/package.json"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16, eslint@^8.56.0 (+28 more)

### Community 11 - "Mobile Package Scripts"
Cohesion: 0.29
Nodes (7): scripts, android, ios, lint, reset-project, start, web

### Community 12 - "Manhwa"
Cohesion: 0.14
Nodes (12): run(), snapshot(), get_manhwas(), Manhwa, check(), criar_pasta(), rodar(), sincronizar() (+4 more)

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.05
Nodes (58): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios(), newScrollToken() (+50 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.15
Nodes (15): check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco(), main_async(), preparar_banco() (+7 more)

### Community 15 - "frontend/lib/search.ts"
Cohesion: 0.11
Nodes (32): Home(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), ANDAMENTO_BADGE, CbzFile, ManhwaCard() (+24 more)

### Community 16 - "sync-queue.ts"
Cohesion: 0.13
Nodes (25): ANDAMENTO_BADGE, CbzFile, ManhwaCard(), adoptServerCurrentChapter(), applyReadReconcile(), dropFromJsonMap(), forgetManhwaLocal(), getLocalCoverUri() (+17 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 18 - "watcher.py"
Cohesion: 0.08
Nodes (16): network_reason(), redact(), send_telegram_message(), _build_session(), resolve_list_ids(), TrelloClient, TrelloNetworkError, card_url() (+8 more)

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 21 - "TelegramManhwaScraper"
Cohesion: 0.22
Nodes (5): carregar_amostra(), LegacyScraper, main(), medir(), TelegramManhwaScraper

### Community 22 - "models.py"
Cohesion: 0.11
Nodes (12): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), ChapterProgress, _pasta(), run(), check(), estado() (+4 more)

### Community 24 - "Instruções para Agentes 🤖"
Cohesion: 0.29
Nodes (6): Como editar este arquivo corretamente, 🔍 Como se Orientar (Instruções para Agentes), Exemplo de fluxo, Instruções para Agentes 🤖, 📝 Manutenção deste Arquivo (Obrigatório para Agentes), 🎯 Próximos Passos (Para a IA)

### Community 28 - "🤖 Automação Trello ↔ Claude Code"
Cohesion: 0.18
Nodes (10): 0. Antes de começar — checklist rápido no seu terminal, 1. Ajustar as listas do Trello, 2. Credenciais do Trello, 3. Bot do Telegram (avisos), 4. Configurar o `.env`, 5. Rodar, 6. Uso no dia a dia, 7. Limitações conhecidas (v1) (+2 more)

### Community 30 - "test_cbz_pages.py"
Cohesion: 0.19
Nodes (15): dimensoes_imagem(), dimensoes_paginas(), _jpeg(), listar_paginas(), _medir(), _valido(), bmp(), check() (+7 more)

### Community 31 - "AsyncSession"
Cohesion: 0.06
Nodes (22): _buscar_progress(), _cbz_path(), download_cbz_file(), get_cbz_info(), get_cbz_page(), get_scroll(), _mark_previous_chapters_read(), ping() (+14 more)

### Community 34 - "os"
Cohesion: 0.23
Nodes (9): _fonte(), info_por_data(), _jpg(), marca(), marcar_cbz(), marcar_existentes(), nome_modelo(), pagina() (+1 more)

### Community 36 - "state.py"
Cohesion: 0.24
Nodes (10): _default_state(), get_card(), load(), load_usage(), _read_json(), save(), save_usage(), set_card() (+2 more)

### Community 37 - "src/lib/search.ts"
Cohesion: 0.13
Nodes (21): ACRONYM_SKIP, acronymScore(), acronymsOf(), allowedTypos(), buildSearchIndex(), editDistance(), IndexedEntry, isSpelledAcronym() (+13 more)

### Community 38 - "ref_react"
Cohesion: 0.09
Nodes (46): Aba, ABAS, Painel(), DeleteModal(), data(), EditManhwaModal(), Props, VAZIO (+38 more)

### Community 40 - "gemini_api.py"
Cohesion: 0.13
Nodes (18): _gem_503(), _gem_dia(), chave(), _checar_chave(), configurado(), escolher_modelo(), escolher_modelos(), _espera_pedida() (+10 more)

### Community 41 - "backend/README.md"
Cohesion: 0.36
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 42 - "exemplos_br.py"
Cohesion: 0.19
Nodes (5): buscar(), corpus(), Indice, _norm(), _tri()

### Community 43 - "database.py"
Cohesion: 0.07
Nodes (15): _connect_with_retry(), create_tables(), drop_tables(), get_db(), is_connection_closed_error(), is_transient_db_error(), _safe_close(), safe_rollback() (+7 more)

### Community 44 - "git_ops.py"
Cohesion: 0.18
Nodes (17): automation_version(), branch_exists(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit(), delete_branch() (+9 more)

### Community 45 - "logging_setup.py"
Cohesion: 0.09
Nodes (6): get_logger(), RedactingFormatter, setup_logging(), FakeClock, ParseThresholdTests, parse_threshold()

### Community 46 - "claude_runner.py"
Cohesion: 0.09
Nodes (15): _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit(), _parse_stream_json(), _parse_usage_limit_reset(), run_claude_code(), _run_once() (+7 more)

### Community 47 - "3. Mobile (Expo / React Native)"
Cohesion: 0.18
Nodes (11): 1. Backend (FastAPI / Python), 2. Frontend (Next.js / React Web), 3. Mobile (Expo / React Native), 4. Automação Trello ↔ Claude Code, 🕒 Comparação de timestamps na sincronização (app offline ↔ banco), ⚙️ Configurações Importantes, 📶 Detecção de conectividade / modo offline, 📁 Estrutura Interna (`/mobile`) (+3 more)

### Community 48 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 49 - "Arquitetura do app (mobile)"
Cohesion: 0.20
Nodes (10): Arquitetura do app (mobile), Cache local / leitura (`src/lib/cache.ts`), 🚨 Contrato do foreground service (`registerForegroundService`) — LER antes de mexer, Download (`src/lib/download-manager.ts` + `background-download.ts`), Entregar via `eas update` (autorizado pro Claude), Fila offline (`src/lib/sync-queue.ts`), Leitor (`src/components/CbzReader.tsx` + `src/lib/reader-store.ts` + `ReaderHost.tsx`), Nativo / build (+2 more)

### Community 50 - "claude_prompt.py"
Cohesion: 0.17
Nodes (8): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft, branch_name_for_card(), slugify(), _extract_objective(), _short_summary()

### Community 52 - "numpy"
Cohesion: 0.20
Nodes (7): _corte_banner(), detectar_blocos(), folhas_de_leitura(), montar_tira(), paginas_contexto(), visao_geral(), preparar()

### Community 53 - "downloadChapter"
Cohesion: 0.18
Nodes (10): chapterDir(), downloadChapter(), getLocalChapter(), pageFile(), createLimiter(), Limiter, retryUnlessTimeout(), runPages() (+2 more)

### Community 54 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo-constants@~18.0.13, expo-device@~8.0.10, expo-system-ui@~6.0.9, react-native-gesture-handler@~2.28.0, react-native-reanimated@~4.1.1, main, name, private (+6 more)

### Community 56 - "test_usage_guard.py"
Cohesion: 0.13
Nodes (12): apply(), ApplyCallAndThresholdTests, GuardFlowTestCase, PauseResumeTests, rate_limit_info(), apply_call(), describe_config(), _fmt_pct() (+4 more)

### Community 58 - "job.py"
Cohesion: 0.10
Nodes (26): check(), _retomada(), escolher_motor(), agendar_retomada(), elegivel(), _esperar_e_retomar(), estado_vazio(), _executar() (+18 more)

### Community 59 - "os"
Cohesion: 0.12
Nodes (20): log_error(), capitulos_locais(), _comicinfo(), _contexto(), exemplos_da_scan(), finalizar(), _gravar_cbz(), gravar_registro() (+12 more)

### Community 61 - "main.py"
Cohesion: 0.05
Nodes (36): create_manhwa(), _curar_pasta_download(), download_all_manhwas(), download_one_manhwa(), _env_int(), get_telegram_scraper(), _iniciar_traducao_pos_sync(), Manhwa (+28 more)

### Community 62 - "frontend/app/layout.tsx"
Cohesion: 0.20
Nodes (3): inter, metadata, metadata

### Community 63 - "theme.ts"
Cohesion: 0.18
Nodes (6): BottomTabInset, Colors, Fonts, MaxContentWidth, Spacing, ThemeColor

### Community 64 - "json"
Cohesion: 0.24
Nodes (7): _cli(), cli_disponivel(), _erro_geral(), esta_logado(), interpretar_saida(), montar_prompt(), verificar()

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 66 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, expo@~54.0.0, expo-glass-effect@~0.1.10, expo-image@~3.0.11, expo-linking@~8.0.12, expo-router@~6.0.23, expo-web-browser@~15.0.11, jszip@^3.10.1 (+10 more)

### Community 67 - "gpt_api.py"
Cohesion: 0.22
Nodes (10): IaIndisponivel, ia_deslogada(), _mis_lim(), chave(), configurado(), escolher_modelo(), gerar(), _headers() (+2 more)

### Community 69 - "referencia.py"
Cohesion: 0.22
Nodes (8): alinhar(), capitulos_br(), _decodificar(), _dp(), extrair(), _falas(), par_limpo(), _tira_do_cbz()

### Community 70 - "ocr.py"
Cohesion: 0.22
Nodes (7): disponivel(), _ler(), ler_blocos(), _motor(), _parece_lixo(), tamanho_relativo(), usa_gpu()

### Community 71 - "ia_local.py"
Cohesion: 0.20
Nodes (9): inclinacao(), _chat(), _estilo_pelos_pixels(), _json(), ler_falas(), _medir(), _recorte_png(), traduzir() (+1 more)

### Community 74 - "ia.py"
Cohesion: 0.16
Nodes (12): traducao_motor(), escolher_slug(), guia_estilo(), _marcas(), motor(), motor_escolhido(), _rodar(), sondar_limite() (+4 more)

### Community 75 - "test_delete_ignora_import.py"
Cohesion: 0.13
Nodes (13): delete_manhwa(), listar_ignorados(), restaurar_ignorado(), apagar(), check(), existe(), ler(), novo() (+5 more)

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.21
Nodes (9): check(), FakeMessage, instalar_scraper_falso(), ler_banco(), main_async(), preparar_banco(), testar_falha_de_persistencia(), testar_get_topic_stats() (+1 more)

### Community 78 - "📚 Manhwa Tracker"
Cohesion: 0.16
Nodes (13): Backend (FastAPI / Python), Frontend (Next.js / React Web), Manhwa Tracker Architecture Overview, fastapi==0.109.0, API Endpoints (resumido), API (resumo), Autor, Estrutura do Projeto (+5 more)

### Community 79 - "test_auto_mark_read.py"
Cohesion: 0.12
Nodes (11): _capitulos_nao_lidos(), _extract_chapter_number(), _list_cbz_files_async(), list_manhwa_files(), _preencher_lidos(), _scan_cbz_files(), check(), criar_cbz() (+3 more)

### Community 80 - "Arquitetura do app mobile (leitura offline)"
Cohesion: 0.19
Nodes (6): Mobile (Expo / React Native), Arquitetura do app mobile (leitura offline), Expo SDK 54 (mobile), mobile/CLAUDE.md (aponta para AGENTS.md), Welcome to your Expo app (README starter), Leitor .cbz integrado (web e mobile)

### Community 83 - "exemplos.py"
Cohesion: 0.11
Nodes (15): baixar_imagem(), buscar(), capitulos(), _get(), paginas(), _achar(), extrair_pares(), _gravar_registro() (+7 more)

### Community 84 - "tempfile"
Cohesion: 0.20
Nodes (10): get_manhwa(), lifespan(), check(), criar_pasta(), novo_manhwa(), pasta(), renomear(), rodar() (+2 more)

### Community 85 - "devDependencies"
Cohesion: 0.13
Nodes (13): { defineConfig }, expoConfig, devDependencies, eslint@^9.0.0, eslint-config-expo@~10.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2 (+5 more)

### Community 87 - "diagramacao.py"
Cohesion: 0.14
Nodes (9): _altura_letra(), _apagar_contornado(), _centro_do_balao(), _cor_da_letra(), diagramar(), _layout(), _letras_contornadas(), _parece_letra() (+1 more)

### Community 88 - "README.md"
Cohesion: 0.20
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup, Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão)

### Community 92 - "update_current_chapter"
Cohesion: 0.11
Nodes (19): _cliente_esta_velho(), _ordem(), _iso_utc(), _parse_client_ts(), ScrollUpdate, _to_utc(), update_current_chapter(), update_scroll() (+11 more)

### Community 93 - "Manhwa Tracker — Mobile"
Cohesion: 0.33
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Mobile, Rodando em dev, Rotas, Setup

### Community 101 - "downloads.tsx"
Cohesion: 0.15
Nodes (20): buildRow(), Downloads(), formatBytes(), isNotStarted(), poolMap(), resolveCoverUri(), RowInfo, Unit (+12 more)

### Community 105 - "Painel de controle"
Cohesion: 0.50
Nodes (3): Abas, Painel de controle, Regras

## Knowledge Gaps
- **11 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 719 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **45 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TelegramManhwaScraper` connect `TelegramManhwaScraper` to `re`, `BareScraper`, `test_review_all_partial.py`, `.topic_health`, `main.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 40 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.06578947368421052 - nodes in this community are weakly interconnected._
- **Why does `react-native` connect `index.tsx` to `dependencies`, `background-download.ts`, `downloads.tsx`, `cache.ts`, `ref_react`, `src/components/CbzReader.tsx`, `sync-queue.ts`, `mobile/package.json`, `theme.ts`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07364114552893045 - nodes in this community are weakly interconnected._
- **Why does `Manhwa` connect `Manhwa` to `re`, `saude.py`, `test_delete_ignora_import.py`, `test_review_all_partial.py`, `test_telegram_import.py`, `test_auto_mark_read.py`, `tempfile`, `TelegramManhwaScraper`, `models.py`, `job.py`, `update_current_chapter`, `main.py`, `AsyncSession`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._