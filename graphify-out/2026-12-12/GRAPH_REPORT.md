# Graph Report - Manhwa  (2026-12-12)

## Corpus Check
- 171 files · ~202,606 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 5, .bat 5, .ttf 4)

## Summary
- 2184 nodes · 5041 edges · 123 communities (84 shown, 39 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 179 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `04aef301`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- title_utils.py
- saude.py
- background-download.ts
- Expo App Config (app.json)
- json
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
- test_cbz_pages.py
- Mobile TS Config
- Manhwa
- test_auto_mark_read.py
- reset-project.js
- frontend/app/page.tsx
- models.py
- Graphify Project Pointers
- Instruções para Agentes 🤖
- Frontend ESLint Config
- Next.js Config
- Frontend Tailwind Config
- 🤖 Automação Trello ↔ Claude Code
- withNotifeeForegroundServiceType.js
- test_cbz_pages.py
- watcher.py
- os
- IaIndisponivel
- src/lib/search.ts
- calibrar/page.tsx
- gemini_api.py
- backend/README.md
- AsyncSession
- memoria.py
- git_ops.py
- logging_setup.py
- claude_runner.py
- 3. Mobile (Expo / React Native)
- compilerOptions
- Arquitetura do app (mobile)
- ocr.py
- ._get_topic_stats
- image-size.ts
- page-pool.ts
- dependencies
- referencia.py
- re
- job.py
- os
- sync-queue.ts
- main.py
- link_key
- theme.ts
- json
- Backend Python requirements
- mobile/package.json
- downloads.tsx
- _capitulos_nao_lidos
- @react-native-async-storage/async-storage
- ia_local.py
- CLAUDE.md
- .claude/CLAUDE.md
- ia.py
- TelegramManhwaScraper
- test_review_all_partial.py
- 📚 Manhwa Tracker
- test_reabrir_completo.py
- Arquitetura do app mobile (leitura offline)
- painel/.eslintrc.json
- usage_guard.py
- exemplos.py
- reader-store.ts
- devDependencies
- expo-network@~8.0.8
- cv2
- README.md
- _alterar_ignore
- perfil_br.py
- database.py
- Manhwa Tracker — Mobile
- log_error
- retraduzir.py
- eslint.config.js
- expo-status-bar
- @notifee/react-native
- test_delete_ignora_import.py
- rate_limit_info
- expo-splash-screen@~31.0.13
- Relatório de qualidade da tradução
- Painel de controle
- expo-web-browser@~15.0.11
- parse_threshold
- expo-updates@~29.0.17
- extract_five_hour_window
- escolher_modelos
- @react-navigation/native@^7.1.8
- expo-constants@~18.0.13
- react@19.1.0
- react-native-reanimated@~4.1.1
- react-native-svg@15.12.1
- @react-navigation/bottom-tabs@^7.4.0
- tailwindcss@^3.3.2
- expo-linking@~8.0.12
- expo-symbols@~1.0.8
- react-dom@19.1.0
- react-native-worklets@0.5.1
- @react-navigation/elements@^2.9.10

## God Nodes (most connected - your core abstractions)
1. `Manhwa` - 72 edges
2. `CbzReader()` - 27 edges
3. `handle_dev()` - 24 edges
4. `api()` - 23 edges
5. `Changelog (mobile)` - 23 edges
6. `TelegramManhwaScraper` - 22 edges
7. `traduzir_capitulos()` - 22 edges
8. `traduzir_capitulo()` - 22 edges
9. `ChapterProgress` - 21 edges
10. `TrelloClient` - 20 edges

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
- 3-file cycle: `backend/traducao/calibracao.py -> backend/traducao/pipeline.py -> backend/traducao/deteccao_ia.py -> backend/traducao/calibracao.py`

## Hyperedges (group relationships)
- **Manhwa Tracker three-part architecture (backend, frontend, mobile)** — agent_instructions_backend, agent_instructions_frontend, agent_instructions_mobile [EXTRACTED 1.00]
- **EAS OTA delivery flow (versioning, native build, changelog)** — mobile_agents_versioning_ota, mobile_agents_native_build, mobile_agents_eas_update_delivery, mobile_changelog [INFERRED 0.85]
- **Mobile offline reading pipeline (download, cache, reader, sync-queue)** — mobile_agents_download, mobile_agents_cache, mobile_agents_reader, mobile_agents_sync_queue [INFERRED 0.85]

## Communities (123 total, 39 thin omitted)

### Community 0 - "title_utils.py"
Cohesion: 0.18
Nodes (10): _pasta(), run(), check(), main(), derive_andamento(), _fix_chars(), is_noise_line(), normalize_title() (+2 more)

### Community 1 - "saude.py"
Cohesion: 0.12
Nodes (17): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, aplicar_veredito(), classificar(), estado_vazio(), executar() (+9 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (35): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+27 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "json"
Cohesion: 0.11
Nodes (33): calib_obras(), adicionar_regra(), _agora(), ajustar(), ajustes(), aplicar(), aprovados(), _aprovar() (+25 more)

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
Cohesion: 0.14
Nodes (19): react-native-safe-area-context@~5.6.2, Checkbox, FilterId, FILTERS, Home(), styles, AddManhwaModal(), AddManhwaModalProps (+11 more)

### Community 10 - "painel/package.json"
Cohesion: 0.07
Nodes (36): dependencies, lucide-react@^0.294.0, next@14.0.4, react@^18.2.0, react-dom@^18.2.0, devDependencies, autoprefixer@^10.4.16, eslint@^8.56.0 (+28 more)

### Community 11 - "Mobile Package Scripts"
Cohesion: 0.29
Nodes (7): scripts, android, ios, lint, reset-project, start, web

### Community 12 - "test_rename_manhwa.py"
Cohesion: 0.14
Nodes (15): _curar_pasta_download(), download_one_manhwa(), lifespan(), _manhwa_download_dir(), _pasta_do_manhwa(), _pasta_existente(), _pasta_para_traducao(), check() (+7 more)

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.09
Nodes (34): expo-file-system@~19.0.22, cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), measureLocalRatios() (+26 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.14
Nodes (17): import_from_telegram(), TelegramImportRequest, check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco() (+9 more)

### Community 15 - "gemini_web.py"
Cohesion: 0.11
Nodes (15): _abrir_chrome_cdp(), _armazem_caminho(), _armazem_carregar(), _armazem_salvar(), _capturar_cdp(), chave(), configurado(), _cookies_base() (+7 more)

### Community 16 - "test_cbz_pages.py"
Cohesion: 0.19
Nodes (15): dimensoes_imagem(), dimensoes_paginas(), _jpeg(), listar_paginas(), _medir(), _valido(), bmp(), check() (+7 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 18 - "Manhwa"
Cohesion: 0.08
Nodes (25): delete_manhwa(), _ids_mortos(), _ler_banco_para_simulacao(), _ler_existentes(), _ler_mortos(), _persist_telegram_import(), saude_ia_um(), saude_listar() (+17 more)

### Community 19 - "test_auto_mark_read.py"
Cohesion: 0.16
Nodes (10): list_manhwa_files(), _preencher_lidos(), check(), criar_cbz(), lidos(), registros(), rodar(), check() (+2 more)

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 21 - "frontend/app/page.tsx"
Cohesion: 0.11
Nodes (32): Home(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), ANDAMENTO_BADGE, CbzFile, ManhwaCard() (+24 more)

### Community 22 - "models.py"
Cohesion: 0.08
Nodes (24): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), _buscar_progress(), get_scroll(), _mark_previous_chapters_read(), _remover_duplicatas_progress(), ScrollUpdate (+16 more)

### Community 24 - "Instruções para Agentes 🤖"
Cohesion: 0.29
Nodes (6): Como editar este arquivo corretamente, 🔍 Como se Orientar (Instruções para Agentes), Exemplo de fluxo, Instruções para Agentes 🤖, 📝 Manutenção deste Arquivo (Obrigatório para Agentes), 🎯 Próximos Passos (Para a IA)

### Community 28 - "🤖 Automação Trello ↔ Claude Code"
Cohesion: 0.12
Nodes (12): _manual_path_search(), resolve_command(), 0. Antes de começar — checklist rápido no seu terminal, 1. Ajustar as listas do Trello, 2. Credenciais do Trello, 3. Bot do Telegram (avisos), 4. Configurar o `.env`, 5. Rodar (+4 more)

### Community 30 - "test_cbz_pages.py"
Cohesion: 0.10
Nodes (17): arq_pares(), boa(), chrf(), conjunto(), limpo(), _norm(), preparar(), carregar() (+9 more)

### Community 31 - "watcher.py"
Cohesion: 0.08
Nodes (17): network_reason(), redact(), get_card(), set_card(), send_telegram_message(), _build_session(), resolve_list_ids(), TrelloClient (+9 more)

### Community 34 - "os"
Cohesion: 0.23
Nodes (9): _fonte(), info_por_data(), _jpg(), marca(), marcar_cbz(), marcar_existentes(), nome_modelo(), pagina() (+1 more)

### Community 36 - "IaIndisponivel"
Cohesion: 0.14
Nodes (11): IaIndisponivel, ia_deslogada(), _conectar(), _fechar(), gerar(), _gerar(), _lib(), LimiteDoDia (+3 more)

### Community 37 - "src/lib/search.ts"
Cohesion: 0.13
Nodes (21): ACRONYM_SKIP, acronymScore(), acronymsOf(), allowedTypos(), buildSearchIndex(), editDistance(), IndexedEntry, isSpelledAcronym() (+13 more)

### Community 38 - "calibrar/page.tsx"
Cohesion: 0.05
Nodes (70): inter, metadata, Aba, AbaOcr(), AbaRegras(), AbaTraducao(), AbaVerificacao(), Calibrar() (+62 more)

### Community 40 - "gemini_api.py"
Cohesion: 0.10
Nodes (22): _gem_503(), _gem_dia(), chave(), _checar_chave(), configurado(), escolher_modelo(), escolher_modelos(), _espera_pedida() (+14 more)

### Community 41 - "backend/README.md"
Cohesion: 0.36
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 42 - "AsyncSession"
Cohesion: 0.09
Nodes (17): calib_img(), calib_sessao(), _cbz_path(), download_cbz_file(), get_cbz_info(), get_cbz_page(), get_manhwa(), ping() (+9 more)

### Community 43 - "memoria.py"
Cohesion: 0.17
Nodes (10): atualizar(), contexto(), criar_ficha(), ficha(), _glossario_relevante(), gravar_textos(), ler_textos(), _sem_acento() (+2 more)

### Community 44 - "git_ops.py"
Cohesion: 0.14
Nodes (21): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+13 more)

### Community 45 - "logging_setup.py"
Cohesion: 0.09
Nodes (9): get_logger(), RedactingFormatter, setup_logging(), _default_state(), load(), _read_json(), save(), _write_json() (+1 more)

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

### Community 50 - "ocr.py"
Cohesion: 0.13
Nodes (12): _agrupar_ia(), _agrupar_sem_ia(), detectar(), _escuro(), _linhas(), _validar(), _ler(), ler_blocos() (+4 more)

### Community 52 - "image-size.ts"
Cohesion: 0.21
Nodes (15): activeProbeSessions, ascii(), B64_LOOKUP, base64ToBytes(), i32le(), ImageSize, jpegSize(), parseImageSize() (+7 more)

### Community 53 - "page-pool.ts"
Cohesion: 0.25
Nodes (6): createLimiter(), Limiter, retryUnlessTimeout(), runPages(), TimeoutError, withTimeout()

### Community 54 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, expo-build-properties@~1.0.10, expo-font@~14.0.11, expo-glass-effect@~0.1.10, expo-image@~3.0.11, expo-navigation-bar@~5.0.10, expo-system-ui@~6.0.9, lucide-react-native@^1.16.0 (+10 more)

### Community 55 - "referencia.py"
Cohesion: 0.20
Nodes (8): alinhar(), capitulos_br(), _decodificar(), _dp(), extrair(), _falas(), par_limpo(), _tira_do_cbz()

### Community 56 - "re"
Cohesion: 0.12
Nodes (12): baixar_imagem(), buscar(), capitulos(), _get(), paginas(), checar(), consertar(), _norm() (+4 more)

### Community 58 - "job.py"
Cohesion: 0.10
Nodes (25): check(), _retomada(), escolher_motor(), agendar_retomada(), elegivel(), _esperar_e_retomar(), estado_vazio(), _executar() (+17 more)

### Community 59 - "os"
Cohesion: 0.08
Nodes (31): auditar_capitulo(), capitulos(), _log(), main(), _tira_do_cbz(), capitulos_locais(), _comicinfo(), _contexto() (+23 more)

### Community 60 - "sync-queue.ts"
Cohesion: 0.23
Nodes (14): adoptServerCurrentChapter(), saveLocalScroll(), ChapterReadOp, drainQueue(), DrainResult, enqueueChapterRead(), enqueueScroll(), loadQueue() (+6 more)

### Community 61 - "main.py"
Cohesion: 0.07
Nodes (39): calib_ajuste(), calib_aplicar(), calib_balao(), _calib_erro(), calib_iniciar(), calib_nota(), calib_ocr(), calib_regra() (+31 more)

### Community 62 - "link_key"
Cohesion: 0.16
Nodes (7): _marcar_como_existente(), _motivo_existente(), _motivo_morto(), _resumo_simulacao(), _titulo_final(), link_key(), title_parts_keys()

### Community 63 - "theme.ts"
Cohesion: 0.18
Nodes (6): BottomTabInset, Colors, Fonts, MaxContentWidth, Spacing, ThemeColor

### Community 64 - "json"
Cohesion: 0.16
Nodes (11): _cli(), cli_disponivel(), _erro_geral(), esta_logado(), interpretar_saida(), montar_prompt(), verificar(), escolher_slug() (+3 more)

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 66 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo@~54.0.0, expo-device@~8.0.10, jszip@^3.10.1, nativewind@^2.0.11, react-native-screens@~4.16.0, main, name, private (+6 more)

### Community 67 - "downloads.tsx"
Cohesion: 0.13
Nodes (27): buildRow(), Downloads(), formatBytes(), isNotStarted(), poolMap(), resolveCoverUri(), RowInfo, Unit (+19 more)

### Community 69 - "_capitulos_nao_lidos"
Cohesion: 0.17
Nodes (6): _capitulos_nao_lidos(), _extract_chapter_number(), _list_cbz_files_async(), _reconciliar_status(), _reconciliar_status_pos_sync(), _scan_cbz_files()

### Community 71 - "ia_local.py"
Cohesion: 0.22
Nodes (8): _chat(), _estilo_pelos_pixels(), _json(), ler_falas(), _medir(), _recorte_png(), traduzir(), traduzir_falas()

### Community 74 - "ia.py"
Cohesion: 0.13
Nodes (14): traducao_motor(), guia_estilo(), _marcas(), motor(), motor_escolhido(), traduzir_lote(), ultimo_uso(), _validar_lote() (+6 more)

### Community 75 - "TelegramManhwaScraper"
Cohesion: 0.22
Nodes (5): carregar_amostra(), LegacyScraper, main(), medir(), TelegramManhwaScraper

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.09
Nodes (13): BareScraper, check(), FakeClient, FakeFilenameAttr, FakeMessage, FakeScraper, instalar_scraper_falso(), ler_banco() (+5 more)

### Community 78 - "📚 Manhwa Tracker"
Cohesion: 0.16
Nodes (13): Backend (FastAPI / Python), Frontend (Next.js / React Web), Manhwa Tracker Architecture Overview, fastapi==0.109.0, API Endpoints (resumido), API (resumo), Autor, Estrutura do Projeto (+5 more)

### Community 79 - "test_reabrir_completo.py"
Cohesion: 0.13
Nodes (15): _cliente_esta_velho(), get_manhwas(), _ordem(), _iso_utc(), _parse_client_ts(), _to_utc(), update_current_chapter(), UpdateCurrentChapter (+7 more)

### Community 80 - "Arquitetura do app mobile (leitura offline)"
Cohesion: 0.19
Nodes (6): Mobile (Expo / React Native), Arquitetura do app mobile (leitura offline), Expo SDK 54 (mobile), mobile/CLAUDE.md (aponta para AGENTS.md), Welcome to your Expo app (README starter), Leitor .cbz integrado (web e mobile)

### Community 82 - "usage_guard.py"
Cohesion: 0.17
Nodes (11): load_usage(), save_usage(), GuardFlowTestCase, PauseResumeTests, rate_limit_info(), _clear_pause(), describe_config(), _fmt_pct() (+3 more)

### Community 83 - "exemplos.py"
Cohesion: 0.18
Nodes (9): _achar(), extrair_pares(), _gravar_registro(), _ler_pt(), _ler_registro(), _num(), para_prompt(), preparar() (+1 more)

### Community 84 - "reader-store.ts"
Cohesion: 0.19
Nodes (16): expo-router@~6.0.23, RootLayout(), ReaderHost(), setupDownloadNotificationPress(), closeReader(), emit(), getState(), listeners (+8 more)

### Community 85 - "devDependencies"
Cohesion: 0.22
Nodes (9): devDependencies, eslint@^9.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2, eslint, @types/react, typescript (+1 more)

### Community 87 - "cv2"
Cohesion: 0.09
Nodes (21): _corte_banner(), detectar_blocos(), folhas_de_leitura(), montar_tira(), paginas_contexto(), visao_geral(), _altura_letra(), _apagar_contornado() (+13 more)

### Community 88 - "README.md"
Cohesion: 0.20
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup, Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão)

### Community 89 - "_alterar_ignore"
Cohesion: 0.33
Nodes (4): add_ignore(), mudar(), _alterar_ignore(), remove_ignore()

### Community 91 - "perfil_br.py"
Cohesion: 0.27
Nodes (6): de(), gerar(), medir_texto(), medir_tira(), perfil(), _resumo()

### Community 92 - "database.py"
Cohesion: 0.07
Nodes (16): _connect_with_retry(), create_tables(), drop_tables(), get_db(), is_connection_closed_error(), is_transient_db_error(), _safe_close(), safe_rollback() (+8 more)

### Community 93 - "Manhwa Tracker — Mobile"
Cohesion: 0.33
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Mobile, Rodando em dev, Rotas, Setup

### Community 94 - "log_error"
Cohesion: 0.06
Nodes (17): run(), snapshot(), log_error(), download_all_manhwas(), get_telegram_scraper(), _iniciar_traducao_pos_sync(), _novos_caps_asura(), _persist_sync_updates() (+9 more)

### Community 95 - "retraduzir.py"
Cohesion: 0.32
Nodes (9): _comecar(), estado(), _gravar(), iniciar(), _ler(), parar(), retomar(), _rodar() (+1 more)

### Community 96 - "eslint.config.js"
Cohesion: 0.33
Nodes (4): { defineConfig }, expoConfig, eslint-config-expo@~10.0.0, eslint-config-expo

### Community 101 - "test_delete_ignora_import.py"
Cohesion: 0.19
Nodes (9): listar_ignorados(), restaurar_ignorado(), apagar(), check(), existe(), ler(), novo(), rodar() (+1 more)

### Community 102 - "rate_limit_info"
Cohesion: 0.36
Nodes (3): apply(), ApplyCallAndThresholdTests, should_pause()

### Community 104 - "Relatório de qualidade da tradução"
Cohesion: 0.29
Nodes (6): Como foi medido, Diagramação dos capítulos traduzidos (nota 0–100), Exemplos lado a lado, Por obra (nota contra a scan crua), Relatório de qualidade da tradução, Resultado por motor

### Community 105 - "Painel de controle"
Cohesion: 0.50
Nodes (3): Abas, Painel de controle, Regras

### Community 109 - "extract_five_hour_window"
Cohesion: 0.24
Nodes (3): ExtractFiveHourWindowTests, apply_call(), extract_five_hour_window()

### Community 110 - "escolher_modelos"
Cohesion: 0.50
Nodes (3): escolher_modelos(), prio(), _versao()

## Knowledge Gaps
- **11 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 803 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **39 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TelegramManhwaScraper` connect `TelegramManhwaScraper` to `test_review_all_partial.py`, `._get_topic_stats`, `telegram_scraper.py`, `main.py`, `log_error`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 40 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11553030303030302 - nodes in this community are weakly interconnected._
- **Why does `record_call()` connect `usage_guard.py` to `rate_limit_info`, `extract_five_hour_window`, `claude_runner.py`, `watcher.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `background-download.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.09957325746799431 - nodes in this community are weakly interconnected._
- **Why does `Manhwa` connect `Manhwa` to `title_utils.py`, `saude.py`, `_capitulos_nao_lidos`, `test_delete_ignora_import.py`, `AsyncSession`, `TelegramManhwaScraper`, `test_rename_manhwa.py`, `test_review_all_partial.py`, `test_telegram_import.py`, `test_reabrir_completo.py`, `test_auto_mark_read.py`, `models.py`, `job.py`, `main.py`, `log_error`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._