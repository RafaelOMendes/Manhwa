# Graph Report - Manhwa  (2026-12-11)

## Corpus Check
- 159 files · ~183,637 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 5, .bat 5, .ttf 4)

## Summary
- 1976 nodes · 4435 edges · 118 communities (77 shown, 41 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 165 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `49abbc87`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- re
- saude.py
- background-download.ts
- Expo App Config (app.json)
- IaIndisponivel
- Project Architecture Docs
- cache.ts
- Frontend Dependencies
- Frontend TS Config
- index.tsx
- painel/package.json
- Mobile Package Scripts
- test_rename_manhwa.py
- src/components/CbzReader.tsx
- test_telegram_import.py
- gemini_web.py
- re
- Mobile TS Config
- watcher.py
- unhandled_exception_handler
- reset-project.js
- frontend/lib/search.ts
- models.py
- Graphify Project Pointers
- Instruções para Agentes 🤖
- Frontend ESLint Config
- Next.js Config
- Frontend Tailwind Config
- 🤖 Automação Trello ↔ Claude Code
- withNotifeeForegroundServiceType.js
- test_cbz_pages.py
- usage_guard.py
- os
- state.py
- src/lib/search.ts
- ref_react
- gemini_api.py
- backend/README.md
- test_saude.py
- database.py
- git_ops.py
- expo-build-properties@~1.0.10
- claude_runner.py
- 3. Mobile (Expo / React Native)
- compilerOptions
- Arquitetura do app (mobile)
- re
- ._get_topic_stats
- downloads.tsx
- page-pool.ts
- mobile/package.json
- extract_five_hour_window
- referencia.py
- test_traducao.py
- job.py
- os
- Manhwa
- main.py
- frontend/app/layout.tsx
- theme.ts
- json
- Backend Python requirements
- dependencies
- buscar
- expo-navigation-bar
- sync-queue.ts
- ia_local.py
- CLAUDE.md
- .claude/CLAUDE.md
- ia.py
- test_delete_ignora_import.py
- test_review_all_partial.py
- 📚 Manhwa Tracker
- test_timestamp_sync.py
- Arquitetura do app mobile (leitura offline)
- painel/.eslintrc.json
- test_usage_guard.py
- exemplos.py
- expo-symbols@~1.0.8
- devDependencies
- expo-network@~8.0.8
- cv2
- README.md
- AsyncSession
- init_db.py
- perfil_br.py
- @notifee/react-native
- Manhwa Tracker — Mobile
- network.ts
- react-native-screens@~4.16.0
- FakeClient
- expo-status-bar
- proc_utils.py
- parse_threshold
- expo-file-system
- expo-font@~14.0.11
- Painel de controle
- nativewind@^2.0.11
- react@19.1.0
- expo-updates@~29.0.17
- expo-splash-screen@~31.0.13
- react-native-svg@15.12.1
- react-dom@19.1.0
- @react-native-async-storage/async-storage
- react-native-web@~0.21.0
- react-native-worklets@0.5.1
- @react-navigation/elements@^2.9.10
- @react-navigation/bottom-tabs@^7.4.0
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

## Communities (118 total, 41 thin omitted)

### Community 0 - "re"
Cohesion: 0.06
Nodes (29): get_db(), is_connection_closed_error(), safe_rollback(), _buscar_titulos_existentes(), _ids_mortos(), import_from_telegram(), _ler_banco_para_simulacao(), _ler_existentes() (+21 more)

### Community 1 - "saude.py"
Cohesion: 0.11
Nodes (18): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, saude_ia_um(), aplicar_veredito(), classificar(), estado_vazio() (+10 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (35): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+27 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "IaIndisponivel"
Cohesion: 0.22
Nodes (6): IaIndisponivel, ia_deslogada(), extrair_json(), extrair_json(), ultimo_modelo(), _gerar_json()

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.09
Nodes (52): RootLayout(), setupDownloadNotificationPress(), addReads(), applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterDir() (+44 more)

### Community 7 - "Frontend Dependencies"
Cohesion: 0.07
Nodes (38): dependencies, axios@^1.6.2, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16 (+30 more)

### Community 8 - "Frontend TS Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 9 - "index.tsx"
Cohesion: 0.14
Nodes (19): Checkbox, FilterId, FILTERS, Home(), styles, AddManhwaModal(), AddManhwaModalProps, API_BASE (+11 more)

### Community 10 - "painel/package.json"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16, eslint@^8.56.0 (+28 more)

### Community 11 - "Mobile Package Scripts"
Cohesion: 0.29
Nodes (7): scripts, android, ios, lint, reset-project, start, web

### Community 12 - "test_rename_manhwa.py"
Cohesion: 0.11
Nodes (18): _curar_pasta_download(), download_one_manhwa(), lifespan(), _manhwa_download_dir(), ManhwaUpdate, _pasta_do_manhwa(), _pasta_existente(), _pasta_para_traducao() (+10 more)

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.05
Nodes (58): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios(), newScrollToken() (+50 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.15
Nodes (15): check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco(), main_async(), preparar_banco() (+7 more)

### Community 15 - "gemini_web.py"
Cohesion: 0.11
Nodes (19): chave(), _conectar(), configurado(), _cookies_do_cabecalho(), escolher_modelos(), prio(), _extras_do_cabecalho(), _fechar() (+11 more)

### Community 16 - "re"
Cohesion: 0.14
Nodes (11): boa(), chrf(), conjunto(), limpo(), _norm(), preparar(), baixar_imagem(), buscar() (+3 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 18 - "watcher.py"
Cohesion: 0.10
Nodes (13): redact(), resolve_list_ids(), TrelloClient, TrelloNetworkError, _describe_network_error(), _extract_objective(), handle_doing(), handle_done() (+5 more)

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 21 - "frontend/lib/search.ts"
Cohesion: 0.11
Nodes (32): Home(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), ANDAMENTO_BADGE, CbzFile, ManhwaCard() (+24 more)

### Community 22 - "models.py"
Cohesion: 0.15
Nodes (9): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), check(), estado(), linha(), novo_banco(), rodar() (+1 more)

### Community 24 - "Instruções para Agentes 🤖"
Cohesion: 0.29
Nodes (6): Como editar este arquivo corretamente, 🔍 Como se Orientar (Instruções para Agentes), Exemplo de fluxo, Instruções para Agentes 🤖, 📝 Manutenção deste Arquivo (Obrigatório para Agentes), 🎯 Próximos Passos (Para a IA)

### Community 28 - "🤖 Automação Trello ↔ Claude Code"
Cohesion: 0.20
Nodes (9): 0. Antes de começar — checklist rápido no seu terminal, 1. Ajustar as listas do Trello, 2. Credenciais do Trello, 3. Bot do Telegram (avisos), 4. Configurar o `.env`, 5. Rodar, 6. Uso no dia a dia, 7. Limitações conhecidas (v1) (+1 more)

### Community 30 - "test_cbz_pages.py"
Cohesion: 0.28
Nodes (12): dimensoes_imagem(), _jpeg(), _valido(), bmp(), check(), gif(), jpeg(), png() (+4 more)

### Community 31 - "usage_guard.py"
Cohesion: 0.09
Nodes (9): get_logger(), network_reason(), RedactingFormatter, setup_logging(), send_telegram_message(), _build_session(), _clear_pause(), describe_config() (+1 more)

### Community 34 - "os"
Cohesion: 0.23
Nodes (9): _fonte(), info_por_data(), _jpg(), marca(), marcar_cbz(), marcar_existentes(), nome_modelo(), pagina() (+1 more)

### Community 36 - "state.py"
Cohesion: 0.29
Nodes (9): _default_state(), get_card(), load(), load_usage(), _read_json(), save(), save_usage(), set_card() (+1 more)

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

### Community 42 - "test_saude.py"
Cohesion: 0.16
Nodes (16): saude_listar(), ManhwaSaude, esperar(), check(), contar_manhwas(), dias(), FakeScraper, ler() (+8 more)

### Community 43 - "database.py"
Cohesion: 0.10
Nodes (9): _connect_with_retry(), is_transient_db_error(), _safe_close(), run(), snapshot(), check(), FakeDialect, main() (+1 more)

### Community 44 - "git_ops.py"
Cohesion: 0.16
Nodes (20): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+12 more)

### Community 46 - "claude_runner.py"
Cohesion: 0.09
Nodes (18): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft, _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit() (+10 more)

### Community 47 - "3. Mobile (Expo / React Native)"
Cohesion: 0.18
Nodes (11): 1. Backend (FastAPI / Python), 2. Frontend (Next.js / React Web), 3. Mobile (Expo / React Native), 4. Automação Trello ↔ Claude Code, 🕒 Comparação de timestamps na sincronização (app offline ↔ banco), ⚙️ Configurações Importantes, 📶 Detecção de conectividade / modo offline, 📁 Estrutura Interna (`/mobile`) (+3 more)

### Community 48 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 49 - "Arquitetura do app (mobile)"
Cohesion: 0.20
Nodes (10): Arquitetura do app (mobile), Cache local / leitura (`src/lib/cache.ts`), 🚨 Contrato do foreground service (`registerForegroundService`) — LER antes de mexer, Download (`src/lib/download-manager.ts` + `background-download.ts`), Entregar via `eas update` (autorizado pro Claude), Fila offline (`src/lib/sync-queue.ts`), Leitor (`src/components/CbzReader.tsx` + `src/lib/reader-store.ts` + `ReaderHost.tsx`), Nativo / build (+2 more)

### Community 50 - "re"
Cohesion: 0.16
Nodes (9): avaliar(), _ingles(), disponivel(), _ler(), ler_blocos(), _motor(), _parece_lixo(), tamanho_relativo() (+1 more)

### Community 51 - "._get_topic_stats"
Cohesion: 0.09
Nodes (6): carregar_amostra(), LegacyScraper, main(), medir(), classify_telegram_error(), TelegramManhwaScraper

### Community 52 - "downloads.tsx"
Cohesion: 0.15
Nodes (26): buildRow(), Downloads(), formatBytes(), isNotStarted(), poolMap(), resolveCoverUri(), RowInfo, Unit (+18 more)

### Community 53 - "page-pool.ts"
Cohesion: 0.29
Nodes (5): createLimiter(), Limiter, runPages(), TimeoutError, withTimeout()

### Community 54 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo-constants@~18.0.13, expo-device@~8.0.10, expo-system-ui@~6.0.9, react-native-gesture-handler@~2.28.0, react-native-reanimated@~4.1.1, main, name, private (+6 more)

### Community 55 - "extract_five_hour_window"
Cohesion: 0.24
Nodes (3): ExtractFiveHourWindowTests, apply_call(), extract_five_hour_window()

### Community 56 - "referencia.py"
Cohesion: 0.22
Nodes (8): alinhar(), capitulos_br(), _decodificar(), _dp(), extrair(), _falas(), par_limpo(), _tira_do_cbz()

### Community 57 - "test_traducao.py"
Cohesion: 0.13
Nodes (3): dimensoes_paginas(), listar_paginas(), _medir()

### Community 58 - "job.py"
Cohesion: 0.10
Nodes (26): check(), _retomada(), escolher_motor(), agendar_retomada(), elegivel(), _esperar_e_retomar(), estado_vazio(), _executar() (+18 more)

### Community 59 - "os"
Cohesion: 0.12
Nodes (20): log_error(), capitulos_locais(), _comicinfo(), _contexto(), exemplos_da_scan(), finalizar(), _gravar_cbz(), gravar_registro() (+12 more)

### Community 60 - "Manhwa"
Cohesion: 0.11
Nodes (15): _cbz_path(), download_cbz_file(), get_cbz_page(), Manhwa, check(), recusado(), rodar(), check() (+7 more)

### Community 61 - "main.py"
Cohesion: 0.05
Nodes (37): create_manhwa(), download_all_manhwas(), _env_int(), get_manhwa(), get_telegram_scraper(), _iniciar_traducao_pos_sync(), listar_ignorados(), Manhwa (+29 more)

### Community 62 - "frontend/app/layout.tsx"
Cohesion: 0.20
Nodes (3): inter, metadata, metadata

### Community 63 - "theme.ts"
Cohesion: 0.18
Nodes (6): BottomTabInset, Colors, Fonts, MaxContentWidth, Spacing, ThemeColor

### Community 64 - "json"
Cohesion: 0.25
Nodes (6): _cli(), cli_disponivel(), esta_logado(), interpretar_saida(), montar_prompt(), verificar()

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 66 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, expo@~54.0.0, expo-glass-effect@~0.1.10, expo-image@~3.0.11, expo-linking@~8.0.12, expo-router@~6.0.23, expo-web-browser@~15.0.11, jszip@^3.10.1 (+10 more)

### Community 67 - "buscar"
Cohesion: 0.23
Nodes (5): buscar(), corpus(), Indice, _norm(), _tri()

### Community 70 - "sync-queue.ts"
Cohesion: 0.17
Nodes (18): adoptServerCurrentChapter(), clearLocalScrollFor(), getLocalScrollEntry(), loadScrollMap(), saveLocalScroll(), saveScrollMap(), ChapterReadOp, drainQueue() (+10 more)

### Community 71 - "ia_local.py"
Cohesion: 0.19
Nodes (10): inclinacao(), _ler_pt(), _chat(), _estilo_pelos_pixels(), _json(), ler_falas(), _medir(), _recorte_png() (+2 more)

### Community 74 - "ia.py"
Cohesion: 0.15
Nodes (13): _erro_geral(), traducao_motor(), escolher_slug(), guia_estilo(), _marcas(), motor(), motor_escolhido(), _rodar() (+5 more)

### Community 75 - "test_delete_ignora_import.py"
Cohesion: 0.15
Nodes (12): delete_manhwa(), restaurar_ignorado(), apagar(), check(), existe(), ler(), novo(), rodar() (+4 more)

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.12
Nodes (12): BareScraper, check(), FakeFilenameAttr, FakeMessage, FakeScraper, instalar_scraper_falso(), ler_banco(), main_async() (+4 more)

### Community 78 - "📚 Manhwa Tracker"
Cohesion: 0.16
Nodes (13): Backend (FastAPI / Python), Frontend (Next.js / React Web), Manhwa Tracker Architecture Overview, fastapi==0.109.0, API Endpoints (resumido), API (resumo), Autor, Estrutura do Projeto (+5 more)

### Community 79 - "test_timestamp_sync.py"
Cohesion: 0.11
Nodes (18): _cliente_esta_velho(), get_manhwas(), _ordem(), _iso_utc(), _parse_client_ts(), _to_utc(), update_current_chapter(), UpdateCurrentChapter (+10 more)

### Community 80 - "Arquitetura do app mobile (leitura offline)"
Cohesion: 0.19
Nodes (6): Mobile (Expo / React Native), Arquitetura do app mobile (leitura offline), Expo SDK 54 (mobile), mobile/CLAUDE.md (aponta para AGENTS.md), Welcome to your Expo app (README starter), Leitor .cbz integrado (web e mobile)

### Community 82 - "test_usage_guard.py"
Cohesion: 0.12
Nodes (10): apply(), ApplyCallAndThresholdTests, FakeClock, GuardFlowTestCase, PauseResumeTests, rate_limit_info(), _fmt_time(), record_call() (+2 more)

### Community 83 - "exemplos.py"
Cohesion: 0.14
Nodes (8): _achar(), extrair_pares(), _gravar_registro(), _ler_registro(), _num(), para_prompt(), preparar(), _tira_cbz()

### Community 85 - "devDependencies"
Cohesion: 0.13
Nodes (13): { defineConfig }, expoConfig, devDependencies, eslint@^9.0.0, eslint-config-expo@~10.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2 (+5 more)

### Community 87 - "cv2"
Cohesion: 0.09
Nodes (20): _corte_banner(), detectar_blocos(), folhas_de_leitura(), montar_tira(), paginas_contexto(), visao_geral(), _altura_letra(), _apagar_contornado() (+12 more)

### Community 88 - "README.md"
Cohesion: 0.20
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup, Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão)

### Community 89 - "AsyncSession"
Cohesion: 0.08
Nodes (20): _buscar_progress(), _capitulos_nao_lidos(), _extract_chapter_number(), get_cbz_info(), get_scroll(), _list_cbz_files_async(), list_manhwa_files(), _mark_previous_chapters_read() (+12 more)

### Community 90 - "init_db.py"
Cohesion: 0.25
Nodes (5): create_tables(), drop_tables(), check_database_connection(), initialize_database(), main()

### Community 91 - "perfil_br.py"
Cohesion: 0.27
Nodes (6): de(), gerar(), medir_texto(), medir_tira(), perfil(), _resumo()

### Community 93 - "Manhwa Tracker — Mobile"
Cohesion: 0.33
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Mobile, Rodando em dev, Rotas, Setup

### Community 94 - "network.ts"
Cohesion: 0.39
Nodes (6): canDetectConnection(), ConnectionKind, ExpoNetworkModule, getConnectionKind(), getModule(), useIsOnCellular()

### Community 100 - "proc_utils.py"
Cohesion: 0.40
Nodes (3): _manual_path_search(), resolve_command(), 8. Troubleshooting rápido

### Community 105 - "Painel de controle"
Cohesion: 0.50
Nodes (3): Abas, Painel de controle, Regras

## Knowledge Gaps
- **11 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 736 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TelegramManhwaScraper` connect `._get_topic_stats` to `re`, `telegram_scraper.py`, `test_review_all_partial.py`, `main.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 40 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.060285563194077206 - nodes in this community are weakly interconnected._
- **Why does `Manhwa` connect `Manhwa` to `re`, `saude.py`, `test_saude.py`, `database.py`, `test_delete_ignora_import.py`, `test_rename_manhwa.py`, `test_review_all_partial.py`, `test_timestamp_sync.py`, `test_telegram_import.py`, `._get_topic_stats`, `models.py`, `AsyncSession`, `job.py`, `main.py`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10756302521008404 - nodes in this community are weakly interconnected._
- **Why does `react-native` connect `index.tsx` to `dependencies`, `background-download.ts`, `cache.ts`, `ref_react`, `src/components/CbzReader.tsx`, `downloads.tsx`, `mobile/package.json`, `network.ts`, `theme.ts`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._