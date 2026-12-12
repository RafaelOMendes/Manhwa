# Graph Report - Manhwa  (2026-12-11)

## Corpus Check
- 170 files · ~198,675 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 5, .bat 5, .ttf 4)

## Summary
- 2158 nodes · 4988 edges · 127 communities (83 shown, 44 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 178 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e1b70815`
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
- TrelloClient
- test_auto_mark_read.py
- reset-project.js
- frontend/app/page.tsx
- Manhwa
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
- frontend/lib/search.ts
- src/lib/search.ts
- ManhwaTable.tsx
- gemini_api.py
- backend/README.md
- _cbz_path
- ref_react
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
- SyncPanel.tsx
- re
- test_traducao.py
- job.py
- os
- verificacao.py
- main.py
- frontend/app/layout.tsx
- theme.ts
- json
- Backend Python requirements
- mobile/package.json
- downloads.tsx
- _gerar_json
- @react-native-async-storage/async-storage
- ia_local.py
- CLAUDE.md
- .claude/CLAUDE.md
- ia.py
- TelegramManhwaScraper
- test_review_all_partial.py
- 📚 Manhwa Tracker
- AsyncSession
- Arquitetura do app mobile (leitura offline)
- painel/.eslintrc.json
- usage_guard.py
- typing
- reader-store.ts
- devDependencies
- expo-network@~8.0.8
- cv2
- README.md
- state.py
- expo-build-properties@~1.0.10
- perfil_br.py
- log_error
- Manhwa Tracker — Mobile
- review_all_manhwas
- retraduzir.py
- expo-navigation-bar
- expo-status-bar
- @notifee/react-native
- test_delete_ignora_import.py
- rate_limit_info
- expo-splash-screen@~31.0.13
- Relatório de qualidade da tradução
- Painel de controle
- expo-web-browser@~15.0.11
- jszip@^3.10.1
- expo-updates@~29.0.17
- extract_five_hour_window
- react-native-screens@~4.16.0
- @react-navigation/native@^7.1.8
- react-native
- FakeClient
- FakeScraper
- react-native-web@~0.21.0
- @react-navigation/bottom-tabs@^7.4.0
- tailwindcss@^3.3.2
- BareScraper
- FakeFilenameAttr
- para_prompt
- expo-linking@~8.0.12
- expo-symbols@~1.0.8
- react-dom@19.1.0
- react-native-gesture-handler@~2.28.0
- react-native-worklets@0.5.1
- @react-navigation/elements@^2.9.10

## God Nodes (most connected - your core abstractions)
1. `Manhwa` - 72 edges
2. `CbzReader()` - 27 edges
3. `handle_dev()` - 24 edges
4. `Changelog (mobile)` - 23 edges
5. `TelegramManhwaScraper` - 22 edges
6. `traduzir_capitulos()` - 22 edges
7. `traduzir_capitulo()` - 22 edges
8. `ChapterProgress` - 21 edges
9. `TrelloClient` - 20 edges
10. `ManhwaSaude` - 20 edges

## Surprising Connections (you probably didn't know these)
- `Leitor .cbz integrado (web e mobile)` --semantically_similar_to--> `Leitor (CbzReader + reader-store + ReaderHost)`  [INFERRED] [semantically similar]
  README.md → mobile/AGENTS.md
- `Modo Tela Cheia (Imersivo) no Leitor CBZ` --semantically_similar_to--> `Leitor (CbzReader + reader-store + ReaderHost)`  [INFERRED] [semantically similar]
  AGENT_INSTRUCTIONS.md → mobile/AGENTS.md
- `Persistência de progresso de leitura (scroll por capítulo)` --semantically_similar_to--> `Leitor (CbzReader + reader-store + ReaderHost)`  [INFERRED] [semantically similar]
  AGENT_INSTRUCTIONS.md → mobile/AGENTS.md
- `8. Troubleshooting rápido` --references--> `resolve_command()`  [INFERRED]
  automation/SETUP.md → automation/proc_utils.py
- `terminou()` --indirect_call--> `titulo()`  [INFERRED]
  backend/traducao/job.py → backend/test_rename_manhwa.py

## Import Cycles
- 3-file cycle: `backend/traducao/calibracao.py -> backend/traducao/pipeline.py -> backend/traducao/deteccao_ia.py -> backend/traducao/calibracao.py`

## Hyperedges (group relationships)
- **Manhwa Tracker three-part architecture (backend, frontend, mobile)** — agent_instructions_backend, agent_instructions_frontend, agent_instructions_mobile [EXTRACTED 1.00]
- **EAS OTA delivery flow (versioning, native build, changelog)** — mobile_agents_versioning_ota, mobile_agents_native_build, mobile_agents_eas_update_delivery, mobile_changelog [INFERRED 0.85]
- **Mobile offline reading pipeline (download, cache, reader, sync-queue)** — mobile_agents_download, mobile_agents_cache, mobile_agents_reader, mobile_agents_sync_queue [INFERRED 0.85]

## Communities (127 total, 44 thin omitted)

### Community 0 - "title_utils.py"
Cohesion: 0.07
Nodes (24): _buscar_titulos_existentes(), _ids_mortos(), import_from_telegram(), _ler_banco_para_simulacao(), _ler_existentes(), _ler_mortos(), _marcar_como_existente(), _motivo_existente() (+16 more)

### Community 1 - "saude.py"
Cohesion: 0.07
Nodes (34): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, saude_listar(), ManhwaSaude, aplicar_veredito(), classificar() (+26 more)

### Community 2 - "background-download.ts"
Cohesion: 0.10
Nodes (35): aggregate(), AndroidForegroundServiceType, AndroidImportance, clearNotifTimer(), currentQueue, drainQueue(), ensureChannel(), EventType (+27 more)

### Community 3 - "Expo App Config (app.json)"
Cohesion: 0.05
Nodes (37): backgroundColor, backgroundImage, foregroundImage, monochromeImage, adaptiveIcon, package, permissions, predictiveBackGestureEnabled (+29 more)

### Community 4 - "json"
Cohesion: 0.12
Nodes (32): calib_obras(), adicionar_regra(), _agora(), ajustar(), ajustes(), aplicar(), aprovados(), _aprovar() (+24 more)

### Community 5 - "Project Architecture Docs"
Cohesion: 0.09
Nodes (23): 1.1.10, 1.1.11, 1.1.12, 1.2.0, 1.2.1, 1.2.2, 1.2.3, 1.2.4 (+15 more)

### Community 6 - "cache.ts"
Cohesion: 0.09
Nodes (55): addReads(), applyReadReconcile(), CachedEntry, CacheIndex, CbzFileSnapshot, chapterDir(), chapterNumberFor(), cleanupCorrupted() (+47 more)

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

### Community 12 - "test_rename_manhwa.py"
Cohesion: 0.14
Nodes (16): _curar_pasta_download(), download_one_manhwa(), _manhwa_download_dir(), ManhwaUpdate, _pasta_do_manhwa(), _pasta_existente(), _pasta_para_traducao(), _renomear_pasta_download() (+8 more)

### Community 13 - "src/components/CbzReader.tsx"
Cohesion: 0.09
Nodes (38): cancelScrollToken(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), jsHeapSuffix(), newScrollToken(), ReaderPage (+30 more)

### Community 14 - "test_telegram_import.py"
Cohesion: 0.15
Nodes (15): check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco(), main_async(), preparar_banco() (+7 more)

### Community 15 - "gemini_web.py"
Cohesion: 0.07
Nodes (27): _abrir_chrome_cdp(), _armazem_caminho(), _armazem_carregar(), _armazem_salvar(), _capturar_cdp(), chave(), _conectar(), configurado() (+19 more)

### Community 16 - "test_cbz_pages.py"
Cohesion: 0.19
Nodes (15): dimensoes_imagem(), dimensoes_paginas(), _jpeg(), listar_paginas(), _medir(), _valido(), bmp(), check() (+7 more)

### Community 17 - "Mobile TS Config"
Cohesion: 0.25
Nodes (7): compilerOptions, paths, strict, extends, include, @/assets/*, expo/tsconfig.base

### Community 18 - "TrelloClient"
Cohesion: 0.17
Nodes (3): _build_session(), TrelloClient, handle_doing()

### Community 19 - "test_auto_mark_read.py"
Cohesion: 0.10
Nodes (13): _capitulos_nao_lidos(), _extract_chapter_number(), _list_cbz_files_async(), list_manhwa_files(), _preencher_lidos(), _reconciliar_status(), _reconciliar_status_pos_sync(), _scan_cbz_files() (+5 more)

### Community 20 - "reset-project.js"
Cohesion: 0.17
Nodes (7): exampleDirPath, fs, oldDirs, path, readline, rl, root

### Community 21 - "frontend/app/page.tsx"
Cohesion: 0.20
Nodes (16): Home(), CbzReader(), CbzReaderProps, ChapterFile, extractChapterNumber(), ANDAMENTO_BADGE, CbzFile, ManhwaCard() (+8 more)

### Community 22 - "Manhwa"
Cohesion: 0.06
Nodes (27): _connect_with_retry(), run(), snapshot(), ChapterProgress, Manhwa, _pasta(), run(), estado() (+19 more)

### Community 24 - "Instruções para Agentes 🤖"
Cohesion: 0.29
Nodes (6): Como editar este arquivo corretamente, 🔍 Como se Orientar (Instruções para Agentes), Exemplo de fluxo, Instruções para Agentes 🤖, 📝 Manutenção deste Arquivo (Obrigatório para Agentes), 🎯 Próximos Passos (Para a IA)

### Community 28 - "🤖 Automação Trello ↔ Claude Code"
Cohesion: 0.18
Nodes (10): 0. Antes de começar — checklist rápido no seu terminal, 1. Ajustar as listas do Trello, 2. Credenciais do Trello, 3. Bot do Telegram (avisos), 4. Configurar o `.env`, 5. Rodar, 6. Uso no dia a dia, 7. Limitações conhecidas (v1) (+2 more)

### Community 30 - "test_cbz_pages.py"
Cohesion: 0.10
Nodes (17): arq_pares(), boa(), chrf(), conjunto(), limpo(), _norm(), preparar(), carregar() (+9 more)

### Community 31 - "watcher.py"
Cohesion: 0.10
Nodes (13): network_reason(), redact(), resolve_list_ids(), TrelloNetworkError, card_url(), _describe_network_error(), _extract_objective(), log() (+5 more)

### Community 34 - "os"
Cohesion: 0.23
Nodes (7): _fonte(), info_por_data(), _jpg(), marca(), nome_modelo(), pagina(), _quebrar()

### Community 36 - "frontend/lib/search.ts"
Cohesion: 0.21
Nodes (16): ACRONYM_SKIP, acronymScore(), acronymsOf(), allowedTypos(), buildSearchIndex(), editDistance(), IndexedEntry, isSpelledAcronym() (+8 more)

### Community 37 - "src/lib/search.ts"
Cohesion: 0.13
Nodes (21): ACRONYM_SKIP, acronymScore(), acronymsOf(), allowedTypos(), buildSearchIndex(), editDistance(), IndexedEntry, isSpelledAcronym() (+13 more)

### Community 38 - "ManhwaTable.tsx"
Cohesion: 0.17
Nodes (22): DeleteModal(), data(), EditManhwaModal(), Props, VAZIO, Filtro, FILTROS, ManhwaTable() (+14 more)

### Community 40 - "gemini_api.py"
Cohesion: 0.13
Nodes (17): _gem_dia(), chave(), _checar_chave(), configurado(), escolher_modelo(), escolher_modelos(), _espera_pedida(), gerar() (+9 more)

### Community 41 - "backend/README.md"
Cohesion: 0.36
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 42 - "_cbz_path"
Cohesion: 0.19
Nodes (7): _cbz_path(), download_cbz_file(), get_cbz_info(), get_cbz_page(), check(), recusado(), rodar()

### Community 43 - "ref_react"
Cohesion: 0.21
Nodes (9): Aba, ABAS, Painel(), IgnoredList(), api(), API_BASE, API_TOKEN, authHeaders() (+1 more)

### Community 44 - "git_ops.py"
Cohesion: 0.15
Nodes (20): automation_version(), branch_exists(), branch_name_for_card(), changed_areas(), changed_areas_since(), commit_all_if_dirty(), current_branch(), current_commit() (+12 more)

### Community 45 - "logging_setup.py"
Cohesion: 0.08
Nodes (8): get_logger(), RedactingFormatter, setup_logging(), _manual_path_search(), resolve_command(), FakeClock, ParseThresholdTests, parse_threshold()

### Community 46 - "claude_runner.py"
Cohesion: 0.09
Nodes (17): build_prompt(), _choose_model_and_effort(), _parse_choice(), PromptDraft, _as_text(), ClaudeRunResult, _log(), _looks_like_usage_limit() (+9 more)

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
Cohesion: 0.15
Nodes (18): measureLocalRatios(), activeProbeSessions, ascii(), B64_LOOKUP, base64ToBytes(), i32le(), ImageSize, jpegSize() (+10 more)

### Community 53 - "page-pool.ts"
Cohesion: 0.29
Nodes (5): createLimiter(), Limiter, runPages(), TimeoutError, withTimeout()

### Community 54 - "dependencies"
Cohesion: 0.11
Nodes (18): dependencies, expo-constants@~18.0.13, expo-device@~8.0.10, expo-file-system@~19.0.22, expo-glass-effect@~0.1.10, expo-image@~3.0.11, lucide-react-native@^1.16.0, nativewind@^2.0.11 (+10 more)

### Community 55 - "SyncPanel.tsx"
Cohesion: 0.25
Nodes (15): Barra(), SaudeSection(), Banner(), DownloadResult(), fmt(), ImportResult(), Job, List() (+7 more)

### Community 56 - "re"
Cohesion: 0.09
Nodes (17): buscar(), capitulos(), checar(), consertar(), _norm(), _tem_letra(), atualizar(), contexto() (+9 more)

### Community 58 - "job.py"
Cohesion: 0.08
Nodes (27): ManhwaTraducao, check(), _retomada(), escolher_motor(), agendar_retomada(), elegivel(), _esperar_e_retomar(), estado_vazio() (+19 more)

### Community 59 - "os"
Cohesion: 0.08
Nodes (30): log_error(), auditar_capitulo(), capitulos(), _log(), main(), _tira_do_cbz(), marcar_cbz(), marcar_existentes() (+22 more)

### Community 60 - "verificacao.py"
Cohesion: 0.19
Nodes (6): aplicar(), encurtar(), transcrito_ok(), _validar(), _validar_curto(), verificar()

### Community 61 - "main.py"
Cohesion: 0.05
Nodes (53): calib_ajuste(), calib_aplicar(), calib_balao(), _calib_erro(), calib_img(), calib_iniciar(), calib_nota(), calib_ocr() (+45 more)

### Community 62 - "frontend/app/layout.tsx"
Cohesion: 0.20
Nodes (3): inter, metadata, metadata

### Community 63 - "theme.ts"
Cohesion: 0.18
Nodes (6): BottomTabInset, Colors, Fonts, MaxContentWidth, Spacing, ThemeColor

### Community 64 - "json"
Cohesion: 0.19
Nodes (9): _cli(), cli_disponivel(), _erro_geral(), esta_logado(), IaIndisponivel, interpretar_saida(), montar_prompt(), verificar() (+1 more)

### Community 65 - "Backend Python requirements"
Cohesion: 0.24
Nodes (11): Schema do Banco (tabela manhwas), PostgreSQL, Manhwa Tracker Backend (setup e endpoints), Telethon (cliente Telegram), Backend Python requirements, asyncpg==0.29.0, pydantic==2.5.3, sqlalchemy==2.0.36 (+3 more)

### Community 66 - "mobile/package.json"
Cohesion: 0.13
Nodes (14): expo@~54.0.0, expo-font@~14.0.11, expo-system-ui@~6.0.9, react-native-reanimated@~4.1.1, react-native-safe-area-context@~5.6.2, main, name, private (+6 more)

### Community 67 - "downloads.tsx"
Cohesion: 0.13
Nodes (27): buildRow(), Downloads(), formatBytes(), isNotStarted(), poolMap(), resolveCoverUri(), RowInfo, Unit (+19 more)

### Community 69 - "_gerar_json"
Cohesion: 0.17
Nodes (10): extrair_json(), extrair_json(), ultimo_modelo(), _gerar_json(), _alertas(), disponivel(), revisar_pares(), revisar_traducao() (+2 more)

### Community 71 - "ia_local.py"
Cohesion: 0.22
Nodes (8): _chat(), _estilo_pelos_pixels(), _json(), ler_falas(), _medir(), _recorte_png(), traduzir(), traduzir_falas()

### Community 74 - "ia.py"
Cohesion: 0.16
Nodes (11): traducao_motor(), guia_estilo(), _marcas(), motor(), motor_escolhido(), _rodar(), sondar_limite(), traduzir() (+3 more)

### Community 75 - "TelegramManhwaScraper"
Cohesion: 0.22
Nodes (5): carregar_amostra(), LegacyScraper, main(), medir(), TelegramManhwaScraper

### Community 77 - "test_review_all_partial.py"
Cohesion: 0.21
Nodes (9): check(), FakeMessage, instalar_scraper_falso(), ler_banco(), main_async(), preparar_banco(), testar_falha_de_persistencia(), testar_get_topic_stats() (+1 more)

### Community 78 - "📚 Manhwa Tracker"
Cohesion: 0.16
Nodes (13): Backend (FastAPI / Python), Frontend (Next.js / React Web), Manhwa Tracker Architecture Overview, fastapi==0.109.0, API Endpoints (resumido), API (resumo), Autor, Estrutura do Projeto (+5 more)

### Community 79 - "AsyncSession"
Cohesion: 0.08
Nodes (24): _buscar_progress(), _cliente_esta_velho(), get_manhwas(), _ordem(), get_scroll(), _iso_utc(), _mark_previous_chapters_read(), _parse_client_ts() (+16 more)

### Community 80 - "Arquitetura do app mobile (leitura offline)"
Cohesion: 0.19
Nodes (6): Mobile (Expo / React Native), Arquitetura do app mobile (leitura offline), Expo SDK 54 (mobile), mobile/CLAUDE.md (aponta para AGENTS.md), Welcome to your Expo app (README starter), Leitor .cbz integrado (web e mobile)

### Community 82 - "usage_guard.py"
Cohesion: 0.15
Nodes (10): load_usage(), send_telegram_message(), GuardFlowTestCase, PauseResumeTests, _clear_pause(), describe_config(), _fmt_pct(), _fmt_time() (+2 more)

### Community 83 - "typing"
Cohesion: 0.09
Nodes (27): baixar_imagem(), _get(), paginas(), _corte_banner(), detectar_blocos(), folhas_de_leitura(), montar_tira(), paginas_contexto() (+19 more)

### Community 84 - "reader-store.ts"
Cohesion: 0.19
Nodes (16): expo-router@~6.0.23, RootLayout(), ReaderHost(), setupDownloadNotificationPress(), closeReader(), emit(), getState(), listeners (+8 more)

### Community 85 - "devDependencies"
Cohesion: 0.13
Nodes (13): { defineConfig }, expoConfig, devDependencies, eslint@^9.0.0, eslint-config-expo@~10.0.0, @expo/ngrok@^4.1.0, @types/react@~19.1.10, typescript@~5.9.2 (+5 more)

### Community 87 - "cv2"
Cohesion: 0.11
Nodes (13): _altura_letra(), _apagar_contornado(), _centro_do_balao(), _cor_da_letra(), diagramar(), _distancia_br(), alvo(), d() (+5 more)

### Community 88 - "README.md"
Cohesion: 0.20
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Frontend, Setup, Expo HAS CHANGED, ⚠️ Versão do app + OTA (LER antes de bumpar versão)

### Community 89 - "state.py"
Cohesion: 0.33
Nodes (8): _default_state(), get_card(), load(), _read_json(), save(), save_usage(), set_card(), _write_json()

### Community 91 - "perfil_br.py"
Cohesion: 0.27
Nodes (6): de(), gerar(), medir_texto(), medir_tira(), perfil(), _resumo()

### Community 92 - "log_error"
Cohesion: 0.12
Nodes (9): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), create_tables(), drop_tables(), check_database_connection(), initialize_database(), main() (+1 more)

### Community 93 - "Manhwa Tracker — Mobile"
Cohesion: 0.33
Nodes (6): Estrutura, Funcionalidades, Manhwa Tracker — Mobile, Rodando em dev, Rotas, Setup

### Community 94 - "review_all_manhwas"
Cohesion: 0.09
Nodes (11): get_db(), is_connection_closed_error(), is_transient_db_error(), _safe_close(), safe_rollback(), _persist_sync_updates(), review_all_manhwas(), read_stats_with_retry() (+3 more)

### Community 95 - "retraduzir.py"
Cohesion: 0.32
Nodes (9): _comecar(), estado(), _gravar(), iniciar(), _ler(), parar(), retomar(), _rodar() (+1 more)

### Community 101 - "test_delete_ignora_import.py"
Cohesion: 0.15
Nodes (12): delete_manhwa(), restaurar_ignorado(), apagar(), check(), existe(), ler(), novo(), rodar() (+4 more)

### Community 102 - "rate_limit_info"
Cohesion: 0.38
Nodes (4): apply(), ApplyCallAndThresholdTests, rate_limit_info(), should_pause()

### Community 104 - "Relatório de qualidade da tradução"
Cohesion: 0.29
Nodes (6): Como foi medido, Diagramação dos capítulos traduzidos (nota 0–100), Exemplos lado a lado, Por obra (nota contra a scan crua), Relatório de qualidade da tradução, Resultado por motor

### Community 105 - "Painel de controle"
Cohesion: 0.50
Nodes (3): Abas, Painel de controle, Regras

### Community 109 - "extract_five_hour_window"
Cohesion: 0.24
Nodes (3): ExtractFiveHourWindowTests, apply_call(), extract_five_hour_window()

### Community 112 - "react-native"
Cohesion: 0.33
Nodes (8): releaseImageMemory(), formatMB(), formatMemory(), kbFieldToMB(), MemorySample, readMemory(), readProc(), react-native

## Knowledge Gaps
- **11 isolated node(s):** `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals`, `.claude/CLAUDE.md graphify skill pointer`, `graphify (instruções do projeto)` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 788 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TelegramManhwaScraper` connect `TelegramManhwaScraper` to `title_utils.py`, `test_review_all_partial.py`, `._get_topic_stats`, `BareScraper`, `main.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 40 INFERRED edges - model-reasoned connections that need verification._
- **What connects `next/core-web-vitals`, `expo/tsconfig.base`, `next/core-web-vitals` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `title_utils.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06578947368421052 - nodes in this community are weakly interconnected._
- **Why does `record_call()` connect `usage_guard.py` to `state.py`, `rate_limit_info`, `extract_five_hour_window`, `claude_runner.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07049180327868852 - nodes in this community are weakly interconnected._
- **Why does `Manhwa` connect `Manhwa` to `title_utils.py`, `saude.py`, `test_delete_ignora_import.py`, `_cbz_path`, `TelegramManhwaScraper`, `test_rename_manhwa.py`, `test_review_all_partial.py`, `test_telegram_import.py`, `AsyncSession`, `test_auto_mark_read.py`, `job.py`, `main.py`, `review_all_manhwas`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._