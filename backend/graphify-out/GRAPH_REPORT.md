# Graph Report - backend  (2026-12-12)

## Corpus Check
- 66 files · ~104,500 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: .ttf 4, .gz 3, (none) 1)

## Summary
- 1085 nodes · 2852 edges · 47 communities (44 shown, 3 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 132 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `04aef301`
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
- database.py
- test_review_all_partial.py
- pipeline.py
- os
- re
- test_telegram_import.py
- diagramacao.py
- Manhwa
- test_cbz_pages.py
- rodar
- gemini_api.py
- ia_situacao.py
- tempfile
- update_scroll
- typing
- ChapterProgress
- ia.py
- ia_local.py
- get
- cv2
- creditos.py
- exemplos_br.py
- is_connection_closed_error
- download_all_manhwas
- _gerar_json
- referencia.py
- retraduzir.py
- test_reabrir_completo.py
- numpy
- delete_manhwa
- _pasta_existente
- perfil_br.py
- init_db.py
- test_timestamp_sync.py
- test_traducao.py
- checagens.py
- Manhwa Tracker — Backend
- test_delete_ignora_import.py
- unhandled_exception_handler
- _scan_cbz_files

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

## Communities (47 total, 3 thin omitted)

### Community 0 - "saude.py"
Cohesion: 0.07
Nodes (34): criar_fontes(), detectar_tipo(), escolher_fonte(), TelegramFonte, saude_ia_um(), saude_listar(), ManhwaSaude, aplicar_veredito() (+26 more)

### Community 1 - "calibracao.py"
Cohesion: 0.08
Nodes (43): calib_obras(), calib_regra(), adicionar_regra(), _agora(), ajustar(), ajustes(), aplicar(), aprovados() (+35 more)

### Community 2 - "gemini_web.py"
Cohesion: 0.07
Nodes (27): _abrir_chrome_cdp(), _armazem_caminho(), _armazem_carregar(), _armazem_salvar(), _capturar_cdp(), chave(), _conectar(), configurado() (+19 more)

### Community 3 - "title_utils.py"
Cohesion: 0.08
Nodes (21): _ids_mortos(), _ler_banco_para_simulacao(), _ler_existentes(), _ler_mortos(), _marcar_como_existente(), _motivo_existente(), _motivo_morto(), _persist_telegram_import() (+13 more)

### Community 4 - "main.py"
Cohesion: 0.10
Nodes (29): calib_ajuste(), calib_aplicar(), calib_balao(), _calib_erro(), calib_iniciar(), calib_nota(), calib_ocr(), calib_sugerir() (+21 more)

### Community 5 - "TelegramManhwaScraper"
Cohesion: 0.08
Nodes (6): carregar_amostra(), LegacyScraper, main(), medir(), classify_telegram_error(), TelegramManhwaScraper

### Community 6 - "job.py"
Cohesion: 0.08
Nodes (29): traducao_parar(), ManhwaTraducao, check(), _retomada(), escolher_motor(), agendar_retomada(), elegivel(), _esperar_e_retomar() (+21 more)

### Community 7 - "database.py"
Cohesion: 0.10
Nodes (9): _connect_with_retry(), run(), snapshot(), _pasta(), run(), check(), FakeDialect, main() (+1 more)

### Community 8 - "test_review_all_partial.py"
Cohesion: 0.08
Nodes (16): review_all_manhwas(), read_stats_with_retry(), review_one_manhwa(), BareScraper, check(), FakeClient, FakeFilenameAttr, FakeMessage (+8 more)

### Community 9 - "pipeline.py"
Cohesion: 0.11
Nodes (19): log_error(), capitulos_locais(), _comicinfo(), _contexto(), exemplos_da_scan(), _gravar_cbz(), gravar_registro(), _itens() (+11 more)

### Community 10 - "os"
Cohesion: 0.11
Nodes (14): auditar_capitulo(), capitulos(), _log(), main(), _tira_do_cbz(), gravar_textos(), finalizar(), _texto_problemas_diag() (+6 more)

### Community 11 - "re"
Cohesion: 0.12
Nodes (15): baixar_imagem(), buscar(), capitulos(), _get(), paginas(), _achar(), extrair_pares(), _gravar_registro() (+7 more)

### Community 12 - "test_telegram_import.py"
Cohesion: 0.14
Nodes (17): import_from_telegram(), TelegramImportRequest, check(), FakeScraper, instalar_scraper_falso(), instalar_session_maker(), _maker(), ler_banco() (+9 more)

### Community 13 - "diagramacao.py"
Cohesion: 0.11
Nodes (13): _altura_letra(), _apagar_contornado(), _centro_do_balao(), _cor_da_letra(), diagramar(), _distancia_br(), alvo(), d() (+5 more)

### Community 14 - "Manhwa"
Cohesion: 0.14
Nodes (15): get_manhwa(), list_manhwa_files(), ManhwaUpdate, update_manhwa(), Manhwa, check(), criar_pasta(), novo_manhwa() (+7 more)

### Community 15 - "test_cbz_pages.py"
Cohesion: 0.18
Nodes (15): dimensoes_imagem(), dimensoes_paginas(), _jpeg(), listar_paginas(), _medir(), _valido(), bmp(), check() (+7 more)

### Community 16 - "rodar"
Cohesion: 0.09
Nodes (13): _main(), remover_duplicatas_progress(), _stmt_remover_duplicatas(), lifespan(), _list_cbz_files_async(), _mark_previous_chapters_read(), _remover_duplicatas_progress(), check() (+5 more)

### Community 17 - "gemini_api.py"
Cohesion: 0.14
Nodes (16): _gem_dia(), chave(), _checar_chave(), configurado(), escolher_modelo(), escolher_modelos(), _espera_pedida(), gerar() (+8 more)

### Community 18 - "ia_situacao.py"
Cohesion: 0.17
Nodes (10): _cli(), cli_disponivel(), _erro_geral(), esta_logado(), IaIndisponivel, interpretar_saida(), montar_prompt(), verificar() (+2 more)

### Community 19 - "tempfile"
Cohesion: 0.14
Nodes (10): _buscar_progress(), _cbz_path(), create_manhwa(), download_cbz_file(), get_cbz_info(), get_cbz_page(), get_scroll(), check() (+2 more)

### Community 20 - "update_scroll"
Cohesion: 0.14
Nodes (11): _cliente_esta_velho(), get_manhwas(), _ordem(), _iso_utc(), _parse_client_ts(), ScrollUpdate, _to_utc(), traducao_configurar() (+3 more)

### Community 21 - "typing"
Cohesion: 0.15
Nodes (10): avaliar(), _ingles(), disponivel(), _ler(), ler_blocos(), _motor(), _parece_lixo(), tamanho_relativo() (+2 more)

### Community 22 - "ChapterProgress"
Cohesion: 0.14
Nodes (9): _capitulos_nao_lidos(), _preencher_lidos(), _reconciliar_status(), ChapterProgress, check(), criar_cbz(), lidos(), registros() (+1 more)

### Community 23 - "ia.py"
Cohesion: 0.16
Nodes (11): traducao_motor(), guia_estilo(), _marcas(), motor(), motor_escolhido(), _rodar(), sondar_limite(), traduzir() (+3 more)

### Community 24 - "ia_local.py"
Cohesion: 0.22
Nodes (8): _chat(), _estilo_pelos_pixels(), _json(), ler_falas(), _medir(), _recorte_png(), traduzir(), traduzir_falas()

### Community 25 - "get"
Cohesion: 0.12
Nodes (11): calib_img(), calib_sessao(), listar_ignorados(), ping(), retraduzir_status(), root(), saude_status(), test_telegram_config() (+3 more)

### Community 26 - "cv2"
Cohesion: 0.22
Nodes (6): _corte_banner(), detectar_blocos(), folhas_de_leitura(), montar_tira(), paginas_contexto(), visao_geral()

### Community 27 - "creditos.py"
Cohesion: 0.23
Nodes (9): _fonte(), info_por_data(), _jpg(), marca(), marcar_cbz(), marcar_existentes(), nome_modelo(), pagina() (+1 more)

### Community 28 - "exemplos_br.py"
Cohesion: 0.21
Nodes (5): buscar(), corpus(), Indice, _norm(), _tri()

### Community 29 - "is_connection_closed_error"
Cohesion: 0.15
Nodes (7): get_db(), is_connection_closed_error(), is_transient_db_error(), _safe_close(), safe_rollback(), _buscar_titulos_existentes(), _persist_sync_updates()

### Community 30 - "download_all_manhwas"
Cohesion: 0.13
Nodes (8): download_all_manhwas(), get_telegram_scraper(), _iniciar_traducao_pos_sync(), _novos_caps_asura(), _reconciliar_status_pos_sync(), _resumo_asura(), _resumo_status(), telegram_topic_info()

### Community 31 - "_gerar_json"
Cohesion: 0.18
Nodes (9): extrair_json(), extrair_json(), ultimo_modelo(), _gerar_json(), disponivel(), revisar_pares(), revisar_traducao(), _validar_pares() (+1 more)

### Community 32 - "referencia.py"
Cohesion: 0.22
Nodes (8): alinhar(), capitulos_br(), _decodificar(), _dp(), extrair(), _falas(), par_limpo(), _tira_do_cbz()

### Community 33 - "retraduzir.py"
Cohesion: 0.29
Nodes (10): retraduzir_iniciar(), _comecar(), estado(), _gravar(), iniciar(), _ler(), parar(), retomar() (+2 more)

### Community 34 - "test_reabrir_completo.py"
Cohesion: 0.24
Nodes (9): update_current_chapter(), UpdateCurrentChapter, patch_chapter(), check(), criar_pasta(), rodar(), sincronizar(), status_de() (+1 more)

### Community 35 - "numpy"
Cohesion: 0.29
Nodes (6): _agrupar_ia(), _agrupar_sem_ia(), detectar(), _escuro(), _linhas(), _validar()

### Community 36 - "delete_manhwa"
Cohesion: 0.21
Nodes (6): delete_manhwa(), restaurar_ignorado(), add_ignore(), mudar(), _alterar_ignore(), remove_ignore()

### Community 37 - "_pasta_existente"
Cohesion: 0.24
Nodes (7): _curar_pasta_download(), download_one_manhwa(), _manhwa_download_dir(), _pasta_do_manhwa(), _pasta_existente(), _pasta_para_traducao(), _renomear_pasta_download()

### Community 38 - "perfil_br.py"
Cohesion: 0.24
Nodes (6): de(), gerar(), medir_texto(), medir_tira(), perfil(), _resumo()

### Community 39 - "init_db.py"
Cohesion: 0.25
Nodes (5): create_tables(), drop_tables(), check_database_connection(), initialize_database(), main()

### Community 40 - "test_timestamp_sync.py"
Cohesion: 0.33
Nodes (7): cenarios(), check(), forcar_updated_at(), forcar_updated_at_scroll(), get_scroll(), ler_manhwa(), rodar()

### Community 42 - "checagens.py"
Cohesion: 0.24
Nodes (5): checar(), consertar(), _norm(), _tem_letra(), _alertas()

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

- **Why does `Manhwa` connect `Manhwa` to `saude.py`, `test_reabrir_completo.py`, `title_utils.py`, `main.py`, `TelegramManhwaScraper`, `delete_manhwa`, `database.py`, `test_review_all_partial.py`, `test_timestamp_sync.py`, `job.py`, `test_delete_ignora_import.py`, `test_telegram_import.py`, `rodar`, `tempfile`, `update_scroll`, `ChapterProgress`, `is_connection_closed_error`, `download_all_manhwas`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Manhwa` (e.g. with `carregar_amostra()` and `run()`) actually correct?**
  _`Manhwa` has 40 INFERRED edges - model-reasoned connections that need verification._
- **Should `saude.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06980433632998413 - nodes in this community are weakly interconnected._
- **Why does `TelegramManhwaScraper` connect `TelegramManhwaScraper` to `test_review_all_partial.py`, `title_utils.py`, `main.py`, `download_all_manhwas`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `calibracao.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07667900581702802 - nodes in this community are weakly interconnected._
- **Why does `log_error()` connect `pipeline.py` to `saude.py`, `main.py`, `job.py`, `test_review_all_partial.py`, `os`, `test_telegram_import.py`, `unhandled_exception_handler`, `rodar`, `download_all_manhwas`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Should `gemini_web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07123034227567067 - nodes in this community are weakly interconnected._