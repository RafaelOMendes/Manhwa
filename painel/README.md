# Painel de controle

App web separado (Next.js 14 + Tailwind, porta **3001**) para sincronizar e gerir o acervo. Usa a mesma API do
backend (`:8000`). Por enquanto só existe na web — o app mobile não tem painel.

```powershell
cd painel; npm install; npm run dev
```

Ou `iniciaPainel.bat` na raiz. Abre em `http://localhost:3001`.

## Abas

- **Sincronizar**
  - *Importar novos do Telegram* — `POST /api/telegram/import`. Tópico índice padrão
    `https://t.me/c/2296450302/9` (o último usado fica salvo no navegador). **Simular** manda `dry_run: true`:
    mostra o que entraria, os pulados por motivo, suspeitas de repostagem e posts que sumiram do índice, sem gravar.
  - *Verificar fontes* — `POST /api/saude/verificar` em segundo plano (barra de progresso via `GET /api/saude/status`):
    tópico morto/vazio/parado há mais de 14 dias vira **ponto de atenção**; nos parados, a IA (Claude Code com busca
    na web) descobre se está em hiato, finalizado ou cancelado e troca o rótulo. "Máx. pesquisas por rodada" limita a IA.
    **Só IA nos parados** pula o Telegram e usa a última checagem (ex.: depois de logar de novo no Claude Code).
  - *Revisar contagens* — `POST /api/manhwas/review-all` (`?limit=N` opcional). Lista os atualizados e os que
    falharam, com o `error_type` de cada um.
  - *Baixar capítulos* — `POST /api/manhwas/download-all`, o mesmo "Sincronizar" do site.
- **Manhwas** — busca (nome, id, post ou link), filtros (sem fonte, baixando, adicionados à mão), adicionar,
  editar, apagar e ligar/desligar o download. No editar, a **fonte** (link do tópico de capítulos, gravado em
  `notes`) tem **Verificar**, que chama `GET /api/telegram/topic-info` e mostra quantos `.cbz` o tópico tem e
  os primeiros/últimos arquivos antes de salvar.
- **Atenção** (filtro na aba Manhwas) — cards com ⚠ e o motivo. No editar, o bloco *Saúde da fonte* mostra o último
  capítulo, o veredito da IA (resumo + links) e **Pesquisar com IA agora** (`POST /api/saude/{id}/ia`, ~1 min).
  Tópico morto sai da atenção sozinho quando o import acha um post novo do manhwa (re-vínculo).
- **Ignorados** — `GET /api/telegram/ignorados`: posts do índice que o import pula (repostagens e manhwas
  apagados). **Restaurar** (`DELETE /api/telegram/ignorados/{post}`) faz o próximo import trazer o post de volta.

## Regras

- **O painel manda no Telegram.** Renomear: o import reconhece o manhwa pelo post (id na capa) e pelo link,
  então o nome do painel fica. Apagar: `DELETE /api/manhwas/{id}` põe o post no `ignore` do
  `backend/telegram_overrides.json` (padrão; `?ignorar_no_import=false` deixa reimportar), senão o próximo
  import traria o manhwa de volta. Manhwa adicionado à mão (capa sem `_<post>.jpg`) não tem post para ignorar.
- **Editar parte do estado fresco do servidor.** O `PUT /api/manhwas/{id}` substitui a linha inteira; o painel
  faz `GET /api/manhwas/{id}` logo antes e só troca os campos do formulário, para não regredir o
  `current_chapter` que o app pode ter avançado depois que a lista carregou.
- O site principal (`frontend/`) ficou só com leitura, status e **Sincronizar**; adicionar e apagar saíram de lá
  e o botão **Painel** leva para cá (`NEXT_PUBLIC_PAINEL_URL`, padrão `http://<host>:3001`).
- Token: igual ao site, `NEXT_PUBLIC_API_TOKEN` (= `API_TOKEN` do backend). Vazio em dev local.
