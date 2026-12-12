# Graph Report - Manhwa  (2026-12-11)

## Corpus Check
- 163 files · ~188,625 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 5, .bat 5, .ttf 4)

## Summary
- 2019 nodes · 4529 edges · 123 communities (84 shown, 39 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 168 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `26a4c348`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- re
- saude.py
- background-download.ts
- Expo App Config (app.json)
- _gerar_json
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
- gemini_web.py
- test_saude.py
- Mobile TS Config
- TrelloClient
- _capitulos_nao_lidos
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
- AsyncSession
- database.py
- git_ops.py
- logging_setup.py
- claude_runner.py
- 3. Mobile (Expo / React Native)
- compilerOptions
- Arquitetura do app (mobile)
- re
- ._get_topic_stats
- image-size.ts
- page-pool.ts
- dependencies
- extract_five_hour_window
- typing
- job.py
- os
- Manhwa
- main.py
- frontend/app/layout.tsx
- theme.ts
- json
- Backend Python requirements
- mobile/package.json
- downloads.tsx
- IaIndisponivel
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
- typing
- reader-store.ts
- devDependencies
- expo-network@~8.0.8
- cv2
- README.md
- models.py
- test_timestamp_sync.py
- perfil_br.py
- init_db.py
- Manhwa Tracker — Mobile
- review_all_manhwas
- expo-linking@~8.0.12
- FakeClient
- expo-status-bar
- _rodar
- test_delete_ignora_import.py
- parse_threshold
- expo-splash-screen@~31.0.13
- Relatório de qualidade da tradução
- Painel de controle
- expo-web-browser@~15.0.11
- jszip@^3.10.1
- expo-updates@~29.0.17
- eslint.config.js
- expo-constants@~18.0.13
- react-dom@19.1.0
- @react-native-async-storage/async-storage
- react-native-worklets@0.5.1
- expo-file-system
- react-native-web@~0.21.0
- @react-navigation/bottom-tabs@^7.4.0
- tailwindcss@^3.3.2
- @react-navigation/elements@^2.9.10
- expo-font@~14.0.11
- nativewind@^2.0.11
- react@19.1.0
- react-native-svg@15.12.1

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

## Communities (123 total, 39 thin omitted)

### Community 0 - "re"
Cohesion: 0.07
Nodes (25): _ids_mortos(), import_from_telegram(), _ler_banco_para_simulacao(), _ler_existentes(), _ler_mortos(), _marcar_como_existente(), _motivo_existente(), _motivo_morto() (+17 more)

### Community 1 - "saude.py"
Cohesion: 0.12
Nodes (16): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, aplicar_veredito(), classificar(), estado_vazio(), executar() (+8 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (33): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+25 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "_gerar_json"
Cohesion: 0.29
Nodes (5): disponivel(), revisar_pares(), revisar_traducao(), _validar_pares(), _validar_revisao()

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.09
Nodes (51): addReads(), applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterNumberFor(), cleanupCorrupted(), cleanupExpired() (+43 more)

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

### Community 12 - "Manhwa"
Cohesion: 0.13
Nodes (17): run(), snapshot(), get_manhwa(), list_manhwa_files(), ManhwaUpdate, update_manhwa(), Manhwa, check() (+9 more)

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.09
Nodes (31): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios(), newScrollToken() (+23 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.15
Nodes (15): check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco(), main_async(), preparar_banco() (+7 more)

### Community 15 - "gemini_web.py"
Cohesion: 0.11
Nodes (18): _abrir_chrome_cdp(), _armazem_caminho(), _armazem_carregar(), _armazem_salvar(), _capturar_cdp(), chave(), _conectar(), _cookies_base() (+10 more)

### Community 16 - "test_saude.py"
Cohesion: 0.14
Nodes (17): saude_listar(), ManhwaSaude, esperar(), iniciar(), check(), contar_manhwas(), dias(), FakeScraper (+9 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 18 - "TrelloClient"
Cohesion: 0.21
Nodes (3): resolve_list_ids(), TrelloClient, handle_doing()

### Community 19 - "_capitulos_nao_lidos"
Cohesion: 0.11
Nodes (12): _capitulos_nao_lidos(), _curar_pasta_download(), download_one_manhwa(), _extract_chapter_number(), _list_cbz_files_async(), _manhwa_download_dir(), _pasta_do_manhwa(), _pasta_existente() (+4 more)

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
Cohesion: 0.07
Nodes (30): arq_pares(), boa(), chrf(), conjunto(), limpo(), _norm(), preparar(), carregar() (+22 more)

### Community 31 - "usage_guard.py"
Cohesion: 0.08
Nodes (16): network_reason(), send_telegram_message(), _build_session(), TrelloNetworkError, _clear_pause(), describe_config(), _fmt_pct(), _fmt_time() (+8 more)

### Community 34 - "os"
Cohesion: 0.23
Nodes (7): _fonte(), info_por_data(), _jpg(), marca(), nome_modelo(), pagina(), _quebrar()

### Community 36 - "state.py"
Cohesion: 0.28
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

### Community 42 - "AsyncSession"
Cohesion: 0.10
Nodes (12): dimensoes_paginas(), listar_paginas(), _cbz_path(), download_cbz_file(), get_cbz_info(), get_cbz_page(), listar_ignorados(), ping() (+4 more)

### Community 43 - "database.py"
Cohesion: 0.13
Nodes (6): _connect_with_retry(), _safe_close(), check(), FakeDialect, main(), tenta()

### Community 44 - "git_ops.py"
Cohesion: 0.14
Nodes (21): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+13 more)

### Community 45 - "logging_setup.py"
Cohesion: 0.12
Nodes (8): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft, get_logger(), redact(), RedactingFormatter, setup_logging()

### Community 46 - "claude_runner.py"
Cohesion: 0.09
Nodes (16): _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit(), _parse_stream_json(), _parse_usage_limit_reset(), run_claude_code(), _run_once() (+8 more)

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
Cohesion: 0.08
Nodes (6): carregar_amostra(), LegacyScraper, main(), medir(), classify_telegram_error(), TelegramManhwaScraper

### Community 52 - "image-size.ts"
Cohesion: 0.19
Nodes (16): activeProbeSessions, ascii(), B64_LOOKUP, base64ToBytes(), i32le(), ImageSize, jpegSize(), parseImageSize() (+8 more)

### Community 53 - "page-pool.ts"
Cohesion: 0.18
Nodes (10): chapterDir(), downloadChapter(), getLocalChapter(), pageFile(), createLimiter(), Limiter, retryUnlessTimeout(), runPages() (+2 more)

### Community 54 - "dependencies"
Cohesion: 0.12
Nodes (17): dependencies, expo@~54.0.0, expo-glass-effect@~0.1.10, expo-symbols@~1.0.8, expo-system-ui@~6.0.9, @notifee/react-native@^9.1.8, react-native-gesture-handler@~2.28.0, react-native-reanimated@~4.1.1 (+9 more)

### Community 55 - "extract_five_hour_window"
Cohesion: 0.24
Nodes (3): ExtractFiveHourWindowTests, apply_call(), extract_five_hour_window()

### Community 56 - "typing"
Cohesion: 0.11
Nodes (16): baixar_imagem(), buscar(), capitulos(), _get(), paginas(), detectar_blocos(), _achar(), extrair_pares() (+8 more)

### Community 58 - "job.py"
Cohesion: 0.10
Nodes (26): check(), _retomada(), escolher_motor(), agendar_retomada(), elegivel(), _esperar_e_retomar(), estado_vazio(), _executar() (+18 more)

### Community 59 - "os"
Cohesion: 0.11
Nodes (23): log_error(), marcar_cbz(), marcar_existentes(), capitulos_locais(), _comicinfo(), _contexto(), exemplos_da_scan(), finalizar() (+15 more)

### Community 60 - "Manhwa"
Cohesion: 0.18
Nodes (9): check(), recusado(), rodar(), check(), criar_pasta(), rodar(), sincronizar(), status_de() (+1 more)

### Community 61 - "main.py"
Cohesion: 0.07
Nodes (24): create_manhwa(), download_all_manhwas(), _env_int(), get_telegram_scraper(), _iniciar_traducao_pos_sync(), Manhwa, ManhwaBase, ManhwaCreate (+16 more)

### Community 62 - "frontend/app/layout.tsx"
Cohesion: 0.20
Nodes (3): inter, metadata, metadata

### Community 63 - "theme.ts"
Cohesion: 0.18
Nodes (6): BottomTabInset, Colors, Fonts, MaxContentWidth, Spacing, ThemeColor

### Community 64 - "json"
Cohesion: 0.19
Nodes (9): _cli(), cli_disponivel(), _erro_geral(), esta_logado(), interpretar_saida(), montar_prompt(), verificar(), escolher_slug() (+1 more)

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 66 - "mobile/package.json"
Cohesion: 0.15
Nodes (12): expo-build-properties@~1.0.10, expo-device@~8.0.10, expo-navigation-bar@~5.0.10, @react-navigation/native@^7.1.8, main, name, private, version (+4 more)

### Community 67 - "downloads.tsx"
Cohesion: 0.10
Nodes (36): expo-image@~3.0.11, react-native@0.81.5, react-native-safe-area-context@~5.6.2, buildRow(), Downloads(), formatBytes(), isNotStarted(), poolMap() (+28 more)

### Community 69 - "IaIndisponivel"
Cohesion: 0.16
Nodes (10): IaIndisponivel, ia_deslogada(), extrair_json(), configurado(), extrair_json(), gerar(), modelo(), modelos() (+2 more)

### Community 70 - "sync-queue.ts"
Cohesion: 0.17
Nodes (18): expo-router@~6.0.23, RootLayout(), setupDownloadNotificationPress(), adoptServerCurrentChapter(), saveLocalScroll(), ChapterReadOp, drainQueue(), DrainResult (+10 more)

### Community 71 - "ia_local.py"
Cohesion: 0.20
Nodes (9): _ler_pt(), _chat(), _estilo_pelos_pixels(), _json(), ler_falas(), _medir(), _recorte_png(), traduzir() (+1 more)

### Community 74 - "ia.py"
Cohesion: 0.18
Nodes (10): traducao_motor(), guia_estilo(), _marcas(), motor(), motor_escolhido(), _rodar(), traduzir(), traduzir_lote() (+2 more)

### Community 75 - "test_delete_ignora_import.py"
Cohesion: 0.21
Nodes (6): delete_manhwa(), restaurar_ignorado(), add_ignore(), mudar(), _alterar_ignore(), remove_ignore()

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.12
Nodes (12): BareScraper, check(), FakeFilenameAttr, FakeMessage, FakeScraper, instalar_scraper_falso(), ler_banco(), main_async() (+4 more)

### Community 78 - "📚 Manhwa Tracker"
Cohesion: 0.16
Nodes (13): Backend (FastAPI / Python), Frontend (Next.js / React Web), Manhwa Tracker Architecture Overview, fastapi==0.109.0, API Endpoints (resumido), API (resumo), Autor, Estrutura do Projeto (+5 more)

### Community 79 - "test_timestamp_sync.py"
Cohesion: 0.07
Nodes (22): _buscar_progress(), _cliente_esta_velho(), get_manhwas(), _ordem(), get_scroll(), _iso_utc(), _mark_previous_chapters_read(), _parse_client_ts() (+14 more)

### Community 80 - "Arquitetura do app mobile (leitura offline)"
Cohesion: 0.19
Nodes (6): Mobile (Expo / React Native), Arquitetura do app mobile (leitura offline), Expo SDK 54 (mobile), mobile/CLAUDE.md (aponta para AGENTS.md), Welcome to your Expo app (README starter), Leitor .cbz integrado (web e mobile)

### Community 82 - "test_usage_guard.py"
Cohesion: 0.12
Nodes (8): apply(), ApplyCallAndThresholdTests, FakeClock, GuardFlowTestCase, PauseResumeTests, rate_limit_info(), record_call(), should_pause()

### Community 83 - "typing"
Cohesion: 0.12
Nodes (10): _corte_banner(), folhas_de_leitura(), montar_tira(), paginas_contexto(), visao_geral(), _gravar_registro(), _ler_registro(), _num() (+2 more)

### Community 84 - "reader-store.ts"
Cohesion: 0.28
Nodes (11): ReaderHost(), closeReader(), emit(), getState(), listeners, navigateReader(), ReaderFile, ReaderRequest (+3 more)

### Community 85 - "devDependencies"
Cohesion: 0.22
Nodes (9): devDependencies, eslint@^9.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2, eslint, @types/react, typescript (+1 more)

### Community 87 - "cv2"
Cohesion: 0.11
Nodes (15): _altura_letra(), _apagar_contornado(), _centro_do_balao(), _cor_da_letra(), diagramar(), _distancia_br(), alvo(), d() (+7 more)

### Community 88 - "README.md"
Cohesion: 0.20
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup, Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão)

### Community 89 - "models.py"
Cohesion: 0.12
Nodes (5): lifespan(), ChapterProgress, check(), criar_cbz(), registros()

### Community 90 - "test_timestamp_sync.py"
Cohesion: 0.30
Nodes (8): cenarios(), check(), forcar_updated_at(), forcar_updated_at_scroll(), get_scroll(), ler_manhwa(), put_scroll(), rodar()

### Community 91 - "perfil_br.py"
Cohesion: 0.27
Nodes (6): de(), gerar(), medir_texto(), medir_tira(), perfil(), _resumo()

### Community 92 - "init_db.py"
Cohesion: 0.25
Nodes (5): create_tables(), drop_tables(), check_database_connection(), initialize_database(), main()

### Community 93 - "Manhwa Tracker — Mobile"
Cohesion: 0.33
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Mobile, Rodando em dev, Rotas, Setup

### Community 94 - "review_all_manhwas"
Cohesion: 0.09
Nodes (11): get_db(), is_connection_closed_error(), is_transient_db_error(), safe_rollback(), _buscar_titulos_existentes(), _persist_sync_updates(), review_all_manhwas(), read_stats_with_retry() (+3 more)

### Community 100 - "_rodar"
Cohesion: 0.20
Nodes (5): _fechar(), LimiteDoDia, _loop_da_thread(), _rodar(), _spawn_loop()

### Community 101 - "test_delete_ignora_import.py"
Cohesion: 0.43
Nodes (6): apagar(), check(), existe(), ler(), novo(), rodar()

### Community 104 - "Relatório de qualidade da tradução"
Cohesion: 0.29
Nodes (6): Como foi medido, Diagramação dos capítulos traduzidos (nota 0–100), Exemplos lado a lado, Por obra (nota contra a scan crua), Relatório de qualidade da tradução, Resultado por motor

### Community 105 - "Painel de controle"
Cohesion: 0.50
Nodes (3): Abas, Painel de controle, Regras

### Community 109 - "eslint.config.js"
Cohesion: 0.33
Nodes (4): { defineConfig }, expoConfig, eslint-config-expo@~10.0.0, eslint-config-expo

## Knowledge Gaps
- **11 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 756 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **39 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Manhwa` connect `Manhwa` to `re`, `saude.py`, `job.py`, `test_delete_ignora_import.py`, `AsyncSession`, `test_delete_ignora_import.py`, `test_review_all_partial.py`, `test_telegram_import.py`, `test_timestamp_sync.py`, `test_saude.py`, `_capitulos_nao_lidos`, `._get_topic_stats`, `models.py`, `models.py`, `test_timestamp_sync.py`, `Manhwa`, `main.py`, `review_all_manhwas`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 40 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.07450980392156863 - nodes in this community are weakly interconnected._
- **Why does `TelegramManhwaScraper` connect `._get_topic_stats` to `re`, `models.py`, `test_review_all_partial.py`, `main.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12258064516129032 - nodes in this community are weakly interconnected._
- **Why does `react-native` connect `downloads.tsx` to `mobile/package.json`, `background-download.ts`, `sync-queue.ts`, `ref_react`, `index.tsx`, `src/components/CbzReader.tsx`, `theme.ts`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._