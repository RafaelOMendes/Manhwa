# Graph Report - backend  (2026-12-12)

## Corpus Check
- 67 files · ~104,622 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: .ttf 4, .gz 3, (none) 1)

## Summary
- 1089 nodes · 2859 edges · 46 communities (43 shown, 3 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 133 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `01444194`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- saude.py
- calibracao.py
- gemini_web.py
- title_utils.py
- main.py
- TelegramManhwaScraper
- job.py
- test_db_resilience.py
- test_review_all_partial.py
- pipeline.py
- os
- exemplos.py
- test_telegram_import.py
- diagramacao.py
- Manhwa
- test_cbz_pages.py
- rodar
- gemini_api.py
- ia_situacao.py
- _rodar
- update_scroll
- typing
- ChapterProgress
- ia.py
- ia_local.py
- get
- cv2
- creditos.py
- asyncio
- is_connection_closed_error
- download_all_manhwas
- _gerar_json
- test_traducao.py
- retraduzir.py
- test_reabrir_completo.py
- numpy
- delete_manhwa
- _pasta_existente
- perfil_br.py
- init_db.py
- test_timestamp_sync.py
- sys
- re
- Manhwa Tracker — Backend
- test_delete_ignora_import.py
- para_prompt

## God Nodes (most connected - your core abstractions)
1. `Manhwa` - 72 edges
2. `ChapterProgress` - 22 edges
3. `TelegramManhwaScraper` - 22 edges
4. `traduzir_capitulos()` - 22 edges
5. `traduzir_capitulo()` - 22 edges
6. `ManhwaSaude` - 20 edges
7. `_gerar_json()` - 20 edges
8. `log_error()` - 19 edges
9. `IaIndisponivel` - 19 edges
10. `download_all_manhwas()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Endpoints` --references--> `ChapterProgress`  [INFERRED]
  README.md → models.py
- `terminou()` --indirect_call--> `titulo()`  [INFERRED]
  traducao/job.py → test_rename_manhwa.py
- `_rodar()` --uses--> `IaIndisponivel`  [INFERRED]
  traducao/retraduzir.py → ia_situacao.py
- `_rodar()` --uses--> `Manhwa`  [INFERRED]
  traducao/job.py → models.py
- `_rodar()` --uses--> `ManhwaSaude`  [INFERRED]
  traducao/job.py → models.py

## Import Cycles
- 3-file cycle: `traducao/calibracao.py -> traducao/pipeline.py -> traducao/deteccao_ia.py -> traducao/calibracao.py`

## Communities (46 total, 3 thin omitted)

### Community 0 - "saude.py"
Cohesion: 0.08
Nodes (32): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, ManhwaSaude, aplicar_veredito(), classificar(), esperar() (+24 more)

### Community 1 - "calibracao.py"
Cohesion: 0.08
Nodes (44): calib_obras(), adicionar_regra(), _agora(), ajustar(), ajustes(), aplicar(), aprovados(), _aprovar() (+36 more)

### Community 2 - "gemini_web.py"
Cohesion: 0.09
Nodes (20): _abrir_chrome_cdp(), _armazem_caminho(), _armazem_carregar(), _armazem_salvar(), _capturar_cdp(), chave(), _conectar(), _cookies_base() (+12 more)

### Community 3 - "title_utils.py"
Cohesion: 0.06
Nodes (25): _ids_mortos(), _ler_existentes(), _ler_mortos(), _marcar_como_existente(), _motivo_existente(), _motivo_morto(), _persist_telegram_import(), _resumo_simulacao() (+17 more)

### Community 4 - "main.py"
Cohesion: 0.09
Nodes (34): calib_ajuste(), calib_aplicar(), calib_balao(), _calib_erro(), calib_iniciar(), calib_nota(), calib_ocr(), calib_regra() (+26 more)

### Community 5 - "TelegramManhwaScraper"
Cohesion: 0.09
Nodes (6): carregar_amostra(), LegacyScraper, main(), medir(), classify_telegram_error(), TelegramManhwaScraper

### Community 6 - "job.py"
Cohesion: 0.07
Nodes (29): log_error(), unhandled_exception_handler(), verify_token(), check(), _retomada(), agendar_retomada(), elegivel(), _esperar_e_retomar() (+21 more)

### Community 7 - "test_db_resilience.py"
Cohesion: 0.21
Nodes (4): check(), FakeDialect, main(), tenta()

### Community 8 - "test_review_all_partial.py"
Cohesion: 0.09
Nodes (13): BareScraper, check(), FakeClient, FakeFilenameAttr, FakeMessage, FakeScraper, instalar_scraper_falso(), ler_banco() (+5 more)

### Community 9 - "pipeline.py"
Cohesion: 0.12
Nodes (21): baixar_imagem(), _baixar_tira(), capitulos_locais(), _comicinfo(), _contexto(), exemplos_da_scan(), _gravar_cbz(), gravar_registro() (+13 more)

### Community 10 - "os"
Cohesion: 0.14
Nodes (13): auditar_capitulo(), capitulos(), _log(), main(), _tira_do_cbz(), finalizar(), _texto_problemas_diag(), aplicar() (+5 more)

### Community 11 - "exemplos.py"
Cohesion: 0.24
Nodes (8): _achar(), extrair_pares(), _gravar_registro(), _ler_pt(), _ler_registro(), _num(), preparar(), _tira_cbz()

### Community 12 - "test_telegram_import.py"
Cohesion: 0.11
Nodes (20): _buscar_titulos_existentes(), import_from_telegram(), listar_ignorados(), TelegramImportRequest, check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker() (+12 more)

### Community 13 - "diagramacao.py"
Cohesion: 0.11
Nodes (13): _altura_letra(), _apagar_contornado(), _centro_do_balao(), _cor_da_letra(), diagramar(), _distancia_br(), alvo(), d() (+5 more)

### Community 14 - "Manhwa"
Cohesion: 0.13
Nodes (15): get_manhwa(), _ler_banco_para_simulacao(), ManhwaUpdate, update_manhwa(), Manhwa, check(), criar_pasta(), novo_manhwa() (+7 more)

### Community 15 - "test_cbz_pages.py"
Cohesion: 0.11
Nodes (18): dimensoes_imagem(), _jpeg(), _medir(), _valido(), bmp(), check(), gif(), jpeg() (+10 more)

### Community 16 - "rodar"
Cohesion: 0.12
Nodes (12): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), _mark_previous_chapters_read(), _remover_duplicatas_progress(), ChapterProgress, check(), estado() (+4 more)

### Community 17 - "gemini_api.py"
Cohesion: 0.12
Nodes (18): _gem_503(), _gem_dia(), chave(), _checar_chave(), configurado(), escolher_modelo(), escolher_modelos(), _espera_pedida() (+10 more)

### Community 18 - "ia_situacao.py"
Cohesion: 0.17
Nodes (10): _cli(), cli_disponivel(), _erro_geral(), esta_logado(), IaIndisponivel, interpretar_saida(), montar_prompt(), verificar() (+2 more)

### Community 19 - "_rodar"
Cohesion: 0.20
Nodes (5): _fechar(), LimiteDoDia, _loop_da_thread(), _rodar(), _spawn_loop()

### Community 20 - "update_scroll"
Cohesion: 0.10
Nodes (16): _buscar_progress(), _cliente_esta_velho(), get_manhwas(), _ordem(), get_scroll(), _iso_utc(), _parse_client_ts(), ScrollUpdate (+8 more)

### Community 21 - "typing"
Cohesion: 0.16
Nodes (9): avaliar(), _ingles(), disponivel(), _ler(), ler_blocos(), _motor(), _parece_lixo(), tamanho_relativo() (+1 more)

### Community 22 - "ChapterProgress"
Cohesion: 0.12
Nodes (11): _capitulos_nao_lidos(), _extract_chapter_number(), _list_cbz_files_async(), list_manhwa_files(), _preencher_lidos(), _scan_cbz_files(), check(), criar_cbz() (+3 more)

### Community 23 - "ia.py"
Cohesion: 0.11
Nodes (16): traducao_motor(), escolher_motor(), guia_estilo(), _marcas(), motor(), motor_escolhido(), _rodar(), sondar_limite() (+8 more)

### Community 24 - "ia_local.py"
Cohesion: 0.24
Nodes (8): _chat(), _estilo_pelos_pixels(), _json(), ler_falas(), _medir(), _recorte_png(), traduzir(), traduzir_falas()

### Community 25 - "get"
Cohesion: 0.09
Nodes (16): dimensoes_paginas(), listar_paginas(), calib_img(), calib_sessao(), calib_sugerir_status(), _cbz_path(), download_cbz_file(), get_cbz_info() (+8 more)

### Community 26 - "cv2"
Cohesion: 0.22
Nodes (6): _corte_banner(), detectar_blocos(), folhas_de_leitura(), montar_tira(), paginas_contexto(), visao_geral()

### Community 27 - "creditos.py"
Cohesion: 0.24
Nodes (9): _fonte(), info_por_data(), _jpg(), marca(), marcar_cbz(), marcar_existentes(), nome_modelo(), pagina() (+1 more)

### Community 29 - "is_connection_closed_error"
Cohesion: 0.19
Nodes (4): get_db(), is_connection_closed_error(), is_transient_db_error(), _safe_close()

### Community 30 - "download_all_manhwas"
Cohesion: 0.08
Nodes (15): safe_rollback(), download_all_manhwas(), get_telegram_scraper(), _iniciar_traducao_pos_sync(), _novos_caps_asura(), _persist_sync_updates(), _reconciliar_status(), _reconciliar_status_pos_sync() (+7 more)

### Community 31 - "_gerar_json"
Cohesion: 0.29
Nodes (6): extrair_json(), configurado(), extrair_json(), gerar(), ultimo_modelo(), _gerar_json()

### Community 32 - "test_traducao.py"
Cohesion: 0.10
Nodes (10): alinhar(), capitulos_br(), _decodificar(), _dp(), extrair(), _falas(), par_limpo(), _tira_do_cbz() (+2 more)

### Community 33 - "retraduzir.py"
Cohesion: 0.32
Nodes (9): _comecar(), estado(), _gravar(), iniciar(), _ler(), parar(), retomar(), _rodar() (+1 more)

### Community 34 - "test_reabrir_completo.py"
Cohesion: 0.26
Nodes (8): check(), recusado(), rodar(), check(), criar_pasta(), rodar(), sincronizar(), status_de()

### Community 35 - "numpy"
Cohesion: 0.29
Nodes (6): _agrupar_ia(), _agrupar_sem_ia(), detectar(), _escuro(), _linhas(), _validar()

### Community 36 - "delete_manhwa"
Cohesion: 0.33
Nodes (3): delete_manhwa(), restaurar_ignorado(), remove_ignore()

### Community 37 - "_pasta_existente"
Cohesion: 0.18
Nodes (8): _curar_pasta_download(), download_one_manhwa(), lifespan(), _manhwa_download_dir(), _pasta_do_manhwa(), _pasta_existente(), _pasta_para_traducao(), _renomear_pasta_download()

### Community 38 - "perfil_br.py"
Cohesion: 0.20
Nodes (7): de(), gerar(), medir_texto(), medir_tira(), perfil(), _resumo(), _montar()

### Community 39 - "init_db.py"
Cohesion: 0.23
Nodes (5): create_tables(), drop_tables(), check_database_connection(), initialize_database(), main()

### Community 40 - "test_timestamp_sync.py"
Cohesion: 0.28
Nodes (9): cenarios(), check(), forcar_updated_at(), forcar_updated_at_scroll(), get_scroll(), ler_manhwa(), patch_chapter(), put_scroll() (+1 more)

### Community 42 - "re"
Cohesion: 0.16
Nodes (8): buscar(), capitulos(), _get(), paginas(), checar(), consertar(), _norm(), _tem_letra()

### Community 43 - "Manhwa Tracker — Backend"
Cohesion: 0.25
Nodes (7): Detalhes técnicos, Endpoints, Estrutura do Projeto, Instalação Rápida, Manhwa Tracker — Backend, Telegram, Troubleshooting

### Community 44 - "test_delete_ignora_import.py"
Cohesion: 0.43
Nodes (6): apagar(), check(), existe(), ler(), novo(), rodar()

## Knowledge Gaps
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Manhwa` connect `Manhwa` to `saude.py`, `test_reabrir_completo.py`, `title_utils.py`, `main.py`, `TelegramManhwaScraper`, `delete_manhwa`, `job.py`, `test_review_all_partial.py`, `sys`, `test_timestamp_sync.py`, `test_delete_ignora_import.py`, `test_telegram_import.py`, `rodar`, `update_scroll`, `ChapterProgress`, `get`, `download_all_manhwas`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 40 INFERRED edges - model-reasoned connections that need verification._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0750151240169389 - nodes in this community are weakly interconnected._
- **Why does `TelegramManhwaScraper` connect `TelegramManhwaScraper` to `test_review_all_partial.py`, `title_utils.py`, `main.py`, `download_all_manhwas`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Should `calibracao.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07589285714285714 - nodes in this community are weakly interconnected._
- **Why does `ChapterProgress` connect `rodar` to `title_utils.py`, `main.py`, `test_timestamp_sync.py`, `Manhwa Tracker — Backend`, `update_scroll`, `ChapterProgress`, `download_all_manhwas`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Should `gemini_web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0907563025210084 - nodes in this community are weakly interconnected._