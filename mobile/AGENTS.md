# Expo HAS CHANGED

This project uses **Expo SDK 54**. Read the exact versioned docs at https://docs.expo.dev/versions/v54.0.0/ before writing any code.

When bumping the SDK, update both `mobile/package.json` (`"expo": "~XX.0.0"`) and this file at the same time.

## ⚠️ Versão do app + OTA (LER antes de bumpar versão)
A versão exibida na home vem de **`mobile/src/lib/version.ts` (`APP_VERSION`)** — uma constante no
**bundle JS**. Bumpe ELA a cada mudança; o `eas update` (OTA) a atualiza. NÃO usar
`Constants.expoConfig.version` (é gravada no build nativo e não muda via OTA).

🚨 **`app.json` `expo.version` FAZ PARTE do fingerprint** (`runtimeVersion: fingerprint`). Mudar ele
muda o `runtimeVersion` → o `eas update` passa a publicar pra um runtime que o APK instalado NÃO tem
→ o update **não chega**. Regras:
- Em update **só-JS** (`eas update`): **NÃO** toque no `expo.version` do `app.json`. Bumpe só o `version.ts`.
- `app.json` `expo.version` só muda junto com um **`eas build`**, e deve ficar **igual à build instalada**.
- Outras mudanças que também alteram o fingerprint e exigem rebuild: plugins, permissões, splash
  (`imageWidth` etc.), dependências nativas, qualquer coisa em `android`/`ios` do `app.json`.

🚨 **`package.json` também faz parte do fingerprint — o arquivo INTEIRO, não só as `dependencies`.**
Verificado empiricamente: adicionar um simples `"type-check": "tsc --noEmit"` em `scripts` já muda o
hash (`9089fdd1…` → `01952b8b…`), o que basta pra o `eas update` não chegar no APK instalado. **Não
edite `package.json` em entregas só-JS** (nem scripts). Pra rodar type-check use `npx tsc --noEmit`.

Pra conferir se um update vai chegar: compare `eas update:list --branch preview` (runtimeVersion) com
o runtimeVersion da build em `eas build:list`. Se diferirem, ou rebuilda, ou reverte a mudança nativa
pra casar o fingerprint da build instalada. Pra checar ANTES de publicar:
`npx @expo/fingerprint .` (de dentro de `mobile/`) e comparar com o hash da build.

---

# Arquitetura do app (mobile)

App de leitura de manhwa (Expo Router, NativeWind). Foco em **leitura offline**: capítulos são
baixados (.cbz extraído em páginas) e podem ser lidos sem internet. O backend (FastAPI em `../backend`)
serve a lista, os arquivos `.cbz` e o progresso (`current_chapter`).

## Telas / rotas (`src/app`)
- `index.tsx` — home (grid de manhwas, filtros). FAB de download abre menu **Sincronizar** / **Ver downloads** (animação só no submenu, via `Animated` nativo). FAB de adicionar.
  **Busca** no cabeçalho (v1.8.0): motor em `src/lib/search.ts` (puro, sem rede; cópia
  idêntica em `frontend/lib/search.ts`, teste `src/lib/__tests__/search.test.mjs` confere as duas). Normaliza acento,
  tolera erro de digitação (distância de edição), prefixo e palavras grudadas, e expande sinônimos PT↔EN
  (`SYNONYMS`, tirado dos títulos "PT - EN" do acervo). Siglas (v1.8.1, `acronymsOf`): por parte e trecho entre ":", com e sem artigos, e com "t" na frente
  (o "The" que o título perdeu: "tbate"). Busca em `manhwas` (offline = os baixados) e ignora a aba.
  O cabeçalho é passado como ELEMENTO (`renderHeader()`), não função: com a função ele remontava a cada render
  e o `TextInput` perdia o foco a cada letra.
- `downloads.tsx` — gerência de downloads: armazenamento usado, "falta baixar" (toque alterna caps/MB), Baixar tudo, download individual, barra de progresso ao vivo, remover (apaga só arquivos locais). Carrega pesado via `InteractionManager.runAfterInteractions` (abre instantâneo).
  Manhwa **não iniciado** (0 capítulos no aparelho E 0 lidos, `isNotStarted`) fica no acordeão "Não iniciados" (logo abaixo do "Baixar tudo", antes da lista): fora do "Baixar tudo" e dos totais; só baixa pelo botão individual (v1.7.0).
- `_layout.tsx` — Stack + `<ReaderHost/>` na raiz + side-effect import do `background-download`.

## Leitor (`src/components/CbzReader.tsx` + `src/lib/reader-store.ts` + `ReaderHost.tsx`)
- O leitor é renderizado **UMA vez na raiz** (`ReaderHost` no `_layout`), **NÃO** em `Modal`.
  Motivo: no Android o `Modal` é janela separada e ignora os comandos de esconder barras. Como View
  na raiz, o modo imersivo (`setStatusBarHidden` + `NavigationBar.setVisibilityAsync('hidden')`) vale
  pra activity. Telas abrem via `openReader(...)` do store; `navigateReader`/`closeReader` controlam.
- Botão voltar do Android fechado via `BackHandler` (não há mais `onRequestClose`).
- Páginas locais carregam 100% offline (file://); **nunca** toca no backend se o capítulo está baixado.
- Marca como lido quando o usuário chega ao fim **e o conteúdo já tem a altura final** — evita marcar
  lido cedo enquanto as imagens ainda carregam (o conteúdo fica curto e o "fim" dispara antes da hora).
  Duas formas de saber que a altura é a final: (a) todas as páginas decodificaram (`loadedIdsRef.size
  >= totalPages`) — leitura normal; (b) o pré-cálculo já sabe a altura total (`totalContentHeightRef`)
  e a FlatList alcançou ≥98% dela — necessário depois do botão "ir pro fim", que pula páginas e
  portanto **nunca** decodifica todas.
- `removeClippedSubviews={false}` no FlatList (senão Android mostra "tela preta" em imagens altas).
- **📐 Layout EXATO antes de montar a lista (v1.5.15) — o que resolveu o botão de descer e a volta pro
  ponto de leitura.** Sem `getItemLayout`, a `VirtualizedList` limita o espaço reservado ao que ela já
  MEDIU (`constrainToMeasured` no último espaçador): um `scrollToOffset` pra além disso clampa "onde a
  lista terminou de carregar", e ao tocar a tela mais páginas montavam e o fim mudava de lugar. O
  `stepScrollTo` abaixo era o contorno disso, e nunca foi confiável. Agora:
  - Antes de `loading` cair, o leitor descobre a altura de TODAS as páginas: **baixado** =
    `measureLocalRatios` (cabeçalho de cada arquivo via `readImageSize`, 6 por vez, teto
    `LOCAL_LAYOUT_TIMEOUT_MS` 4s); **remoto** = `page_sizes` da rota de info (backend `cbz_pages.py`).
    `buildLayout` (`src/lib/reader-layout.ts`, puro e testado em
    `src/lib/__tests__/reader-layout.test.mjs`) vira alturas + topos.
  - A FlatList recebe `getItemLayout` e cada `ReaderPage` recebe `fixedHeight`: **a altura nunca muda no
    `onLoad`** (senão o layout informado mentiria e todos os topos abaixo ficariam errados). Página que
    não deu pra medir usa `FALLBACK_RATIO` (0.7) nos DOIS lugares; a imagem fica em `contain`.
  - **Restore** = UM `scrollToOffset` sem animação pro offset salvo, passando por `clampRestoreOffset`
    (nunca além de `total - viewport - END_SAFE_GAP`). **"Ir pro fim"** = UM salto sem animação pra
    `bottomTarget` + a mesma chamada manual de `handleEndReached`. Nada de boost: só a janela de destino
    monta (animar o salto montaria e decodificaria TODAS as páginas do caminho).
  - `handleEndReached` considera a altura final quando há layout (critério (c)).
  - **Sem layout** (backend antigo sem `page_sizes`, medição local estourou o teto, `page_sizes` com
    tamanho diferente de `total_pages`), tudo continua no caminho antigo descrito abaixo: pré-cálculo em
    segundo plano, `stepScrollTo` e `renderBoost`. Não remova esse caminho enquanto houver backend antigo.
  - **Teleporte (card "Bug de teleporte", só em capítulo baixado):** a causa era a mesma — as alturas
    das páginas baixadas mudavam logo depois do mount (pré-cálculo instantâneo + `onLoad`) enquanto o
    restore empurrava o scroll, e um offset salvo maior que o conteúdo medido mandava pro fim. Com o
    layout pronto antes do mount e o offset limitado por `clampRestoreOffset`, os dois somem.
  - Log: `[reader] layout exato #id/arquivo: N páginas, Xdp (cabeçalho local | page_sizes do servidor)`.
    Sem essa linha ao abrir um capítulo = caiu no caminho antigo.
- **Scroll automático (`stepScrollTo`) — caminho SEM layout exato.** Restore E botão "ir pro fim" usam o
  MESMO motor. A FlatList
  só mantém `windowSize` viewports montadas, então **um `scrollToOffset` único pra um offset muito à
  frente não funciona**: o conteúdo à frente ainda não existe/não foi medido, o scroll morre no meio
  ou engasga enquanto as páginas decodificam. `stepScrollTo(token, getTarget, opts)` empurra em
  etapas — a cada tick vai até a borda do conteúdo já montado, o que força a FlatList a montar a
  próxima leva, o `onContentSizeChange` atualiza `contentHeightRef`, e repete até haver conteúdo
  suficiente. Só então o salto/pouso final. Detalhes:
  - `getTarget()` pode devolver `null` = "alvo desconhecido ainda" (pré-cálculo não terminou): aí
    empurra até o conteúdo **parar de crescer** (fim real) e resolve pelo `resolveTarget()` de
    fallback (`contentHeightRef`). Não trava nem faz scroll cego.
  - **Critério de saída duplo** (v1.2.5): sai do loop quando (a) `contentHeight >= alvo + viewport`
    **E** (b), se `opts.requireNearFullRender`, `contentHeight >= totalContentHeightRef * 0.95`
    (`RENDER_COMPLETE_RATIO`). Sem (b) o loop saía só por (a) — que já é o alvo do "ir pro fim",
    ANTES do fim real por causa do `END_SAFE_GAP` — deixando dezenas de páginas seguintes nunca
    montadas pela FlatList (bug da v1.2.4: usuário tocava a tela depois e via mais conteúdo carregar,
    porque a lista nunca tinha renderizado tudo). `requireNearFullRender` só é usado pelo "ir pro fim"
    — o restore não precisa (o offset salvo pode ser bem menor que o capítulo inteiro).
  - **Tolerância de estagnação depende de o alvo ser conhecido**: `STAGNANT_LIMIT_KNOWN_TARGET = 15`
    ticks quando `getTarget()` devolveu um valor não-null (sabemos exatamente aonde ir — a FlatList
    pode só estar decodificando devagar, vale esperar mais); `STAGNANT_LIMIT_FALLBACK = 8` quando o
    alvo ainda é `null` (aí a própria estagnação É o sinal de "chegou ao fim", esperar mais não ajuda).
  - **Nudge por `scrollToIndex`** (só com `requireNearFullRender`, a cada 3 ticks): pula pra
    `índice atual estimado + 10` (estimativa por altura média = `totalContentHeightRef / totalPages`,
    sem `getItemLayout`) e volta pro offset progressivo. `scrollToOffset` sozinho só empurra a borda
    do que já foi renderizado (meia tela por tick); o nudge força a FlatList a montar um índice bem à
    frente do viewport atual, acelerando a cobertura de páginas que a subida gradual demoraria a
    alcançar. Envolto em try/catch — sem `getItemLayout` a estimativa pode errar o índice exato, mas
    isso é inofensivo (o próximo tick corrige).
  - `animatedFinal` salta sem animação pra ~1 viewport antes do alvo (conteúdo já montado) e faz só
    o último trecho animado → pouso suave sem depender de conteúdo não-renderizado.
  - Roda dentro de `InteractionManager.runAfterInteractions` pra não competir com o mount da FlatList.
  - **Pouso final travado no conteúdo PROVADAMENTE renderizado (v1.5.5, fix de teleporte).** Depois
    do loop, o código sempre fazia `scrollToOffset({ offset: target })` — mesmo quando o loop tinha
    DESISTIDO (estagnação/`MAX_ATTEMPTS`) sem nunca ter alcançado `target`. Sem `getItemLayout`, pedir
    um offset além do `contentSize` que a FlatList já mediu faz ela CLAMPAR pra borda do pouco que
    renderizou — ou seja, o leitor "pousava" no fim do trecho pequeno que carregou, dando a impressão
    de ter pulado pro final do capítulo sem renderizar o meio. Batia bem mais em **capítulos
    baixados**: o pré-cálculo em `file://` resolve quase instantâneo (leitura de
    disco, sem rede), então as páginas já montam na altura REAL (pode ser bem mais alta que o
    fallback 0.7) em vez de crescer aos poucos via `onLoad` — cada página tomando um pedaço maior do
    orçamento de `windowSize` (medido em alturas de viewport, não em nº de itens), o que reduz quantas
    páginas cabem na janela renderizada e aumenta a chance de estagnar antes de alcançar o offset
    salvo. Reabrir o capítulo "resolvia" porque o disco/cache já estava quente na segunda tentativa.
    Fix: `safeTarget = Math.min(target, contentHeightRef.current)` — o pouso final NUNCA ultrapassa o
    que já foi medido de verdade. Quando o loop alcançou o alvo normalmente isso é um no-op (o
    conteúdo medido já é `>= target`); quando desistiu, o leitor pousa no fim do que renderizou (e o
    próximo `onScroll` do usuário salva essa posição real) em vez de saltar pra um offset fantasma.
  - **Sanitização do offset salvo.** `savedScrollOffset` (merge local/servidor) passa por
    `sanitizeOffset()` — descarta valores não-numéricos, não-finitos ou ≤0, virando `0` (chapter abre
    do topo) em vez de virar o `target` de um restore para um offset corrompido.
  - **O resultado do pré-cálculo também é validado com `Number.isFinite`** (além de `w > 0 && h > 0`)
    antes de alimentar `totalContentHeightRef`/`aspectRatiosRef` — já observado vindo `NaN` pra
    arquivos `file://` ainda sendo escritos/indexados.
- **`renderBoost`: janela de renderização temporária.** Durante scroll automático, `windowSize` 3→18,
  `maxToRenderPerBatch` 1→5 e `updateCellsBatchingPeriod` 100→20 (v1.2.5 — 9/3/30 da v1.2.4 não bastava
  pra cobrir capítulos inteiros antes do `stepScrollTo` desistir por estagnação). Trade-off: mais
  memória ENQUANTO o boost dura (só o "ir pro fim"/restore, poucos segundos, com overlay cobrindo a
  tela). **É revertido assim que o scroll termina** (e o offset é reafirmado ~150ms depois, já que
  desmontar os itens fora da janela apertada pode fazer a altura medida oscilar) — durante a leitura
  manual a janela apertada continua valendo, que é o que segura a memória com páginas de 800×10000.
  Quem desliga é só o scroll automático **ainda ativo** (`autoScrollTokenRef.current === token`): um
  "ir pro fim" substituído por um toque novo no botão não derruba o boost do scroll novo (v1.5.10).
  **Todo caminho de saída passa por `stopAutoScroll()` ou `finishAutoScroll(token)`** (v1.5.12), que
  desligam `restoring`/`autoScrolling`/`renderBoost` juntos. `stopAutoScroll` serve pra toque do usuário,
  topo, fechar, trocar de capítulo e mount. `finishAutoScroll` é o `finally` do restore e do "ir pro
  fim", e só mexe na UI se nenhum outro scroll assumiu (antes o `finally` do scroll substituído escondia
  o overlay do novo). Não espalhe `setRenderBoost(false)` solto: use um desses dois.
- **🚨 Memória do leitor: o pré-cálculo NUNCA decodifica imagem (v1.5.10).** Sintoma: abrir
  capítulos (sobretudo baixados) fazia a RAM subir até o Android matar processos (VPN/Bluetooth
  caindo). Causa: o pré-cálculo usava `RNImage.getSize`, que no Android (RN 0.81,
  `ImageLoaderModule.getSize` → `fetchDecodedImage` sem `ResizeOptions`) decodifica a página
  **inteira** no **Fresco**, um segundo pipeline de imagem separado do Glide do expo-image. Eram 6
  por vez, e mais na prática: o timeout de 2s liberava o worker enquanto o decode nativo seguia. O
  bitmap ia pro cache de memória do Fresco, que o RN não liga a trim nenhum (só limpa no
  `onHostDestroy`) e que o `Image.clearMemoryCache()` do expo-image **não alcança** (só limpa o
  Glide). Em capítulo baixado a leitura de disco é instantânea, então o capítulo inteiro era
  decodificado em segundos, no mesmo momento do restore em boost. Regras:
  - **Não usar `RNImage.getSize` nem `<Image>` do `react-native` no leitor.** O leitor era o único
    usuário do Fresco no app; qualquer uso religa o segundo pipeline e o cache que nada libera.
  - Dimensões vêm só do **cabeçalho** (`src/lib/image-size.ts`): JPEG/PNG/GIF/WebP/BMP pelos magic
    bytes (em disco tudo se chama `page_N.jpg`). Local: `LegacyFS.readAsStringAsync` com
    `position`/`length` (assíncrono e só-leitura; o `File.open()` da API nova é síncrono e abre com
    `"rw"`, o que CRIA o arquivo se ele faltar). Remoto: o backend não aceita Range, então
    `RemoteImageSizeProbe` baixa a página pra `Paths.cache/reader-probe/<sessão>/`, mede e apaga
    (timeout 15s, concorrência 3, pasta da sessão apagada no fim/unmount).
  - Páginas: `cachePolicy` **`none` pra `file://`** e `disk` pra remota, nunca cache de memória. Com
    `disk`, o Glide (`DiskCacheStrategy.AUTOMATIC`, que pra dado local cacheia o resource transformado)
    re-encodava cada página local decodificada em JPEG q100 no cache dele.
  - O expo-image **nunca amplia** no decode (`ContentFitDownsampleStrategy` = `min(1, escala)`): cada
    página decodifica no máximo na resolução original (800×10000 ARGB ≈ 32MB). Não sobra resolução
    pra cortar sem perder nitidez; o que controla a memória é **quantas páginas estão montadas**
    (`windowSize`). Por isso a janela normal fica em 3 e o boost só dura o scroll automático.
  - Logs `[reader]` (logcat, tag `ReactNativeJS`): `abrir` (nº de páginas, baixado/remoto, heap JS),
    `pré-cálculo` (medidas/total e ms), `boost ligado/desligado`, saída (`fechar`, `trocar capítulo
    #id/atual → próximo` ou `desmontar`, pra saída externa) e `memória de imagem liberada (motivo)`.
    `boost` e a saída trazem `montadas`, `decodificadas (~X MB de bitmap)` (montadas com bitmap pronto,
    largura × altura × 4 do drawable decodificado), `já decodificadas X/N` e `js X MB` (heap do Hermes,
    quando a VM expõe). `boost ligado` sem o `desligado` correspondente = boost preso; `montadas` alto na
    saída = janela que não encolheu; `js` subindo entre aberturas = vazamento do lado JS, não de bitmap.
- **🚨 Liberação de memória ao sair do capítulo (v1.5.12).** Sintoma: a RAM subia a cada capítulo e
  não voltava ao trocar de capítulo nem ao fechar o leitor. Como funciona a liberação: o Glide do
  expo-image só solta o bitmap de uma página quando a view nativa dela é destruída (`OnViewDestroys` →
  `setImageDrawable(null)` + `requestManager.clear` nos dois targets). O que cabe no **bitmap pool** do
  Glide (bitmap mutável ≤ ~1 tela) vai pra lá em vez de ser reciclado. Ao desmontar, o Fabric só
  **enfileira** a remoção das views (`addMountItem`, aplicada no próximo frame do Choreographer),
  enquanto `Image.clearMemoryCache()` vira um Runnable na fila MAIN que costuma rodar **antes**. Os dois
  `clearMemoryCache()` antigos (unmount e mount do capítulo seguinte) limpavam o pool antes de as páginas
  saírem, e o que elas soltavam depois ficava lá. Regras:
  - **Toda liberação passa por `releaseImageMemory(motivo)`**: limpa na hora e de novo
    `RELEASE_SETTLE_MS` (1s) depois, quando as views já foram destruídas. O timer é de módulo de
    propósito (sobrevive ao unmount sem referenciar nada do leitor). Chamado no **unmount** (fechar,
    trocar de capítulo, `closeReader`/`openReader` externo) e no **fim do boost** (`renderBoost`
    true→false: a janela volta de 18 pra 3 e as páginas de fora desmontam). Não chame
    `clearMemoryCache()` solto no mount: roda antes de o Fabric destruir as views antigas e não solta nada.
  - **Trocar de capítulo desmonta antes de montar.** O `ReaderHost` troca a key: o leitor antigo sai
    inteiro no mesmo commit (deleção antes da inserção, cleanups antes dos efeitos novos) e as páginas
    do próximo só montam depois do carregamento assíncrono dele, então os DELETE das views antigas já
    estão na frente na fila de mount items. Não reaproveite a instância entre capítulos.
  - **O unmount zera o estado do capítulo** (`aspectRatiosRef`, `loadedIdsRef`, contadores, alturas):
    se algum closure ainda pendente (fetch de scroll, flush do último offset) segurar os refs, segura
    containers vazios. Timers de UI (toast) passam por `later()` e morrem no unmount.
  - **Nada de cache em disco é apagado**: só memória. `Paths.document/manhwas/...` fica intacto.
  - O que **continua montado durante a leitura** (e é solto no unmount): a janela (`WINDOW_NORMAL` = 3
    viewports) **mais as `initialNumToRender` (2) primeiras páginas**, que a `VirtualizedList` nunca
    desmonta (otimização de "scroll-to-top", ver `_initialRenderRegion`). Num capítulo de páginas
    800×10000 isso dá até ~64MB fixos. Baixar `initialNumToRender` reduz, mas a página seguinte passa a
    aparecer um lote depois na abertura.
- **🚨 Imagem NUNCA é alvo de toque (v1.5.14) — a causa real da RAM enchendo até o aparelho resetar.**
  As tentativas anteriores (v1.5.10, v1.5.12, v1.5.13) mexeram em coisas reais mas secundárias; o
  crescimento sem fim vinha daqui. É um **bug do React Native 0.81 no Android/Fabric** (o `main` do RN já
  corrige; a 0.81.5 instalada não):
  1. No `ACTION_DOWN`, `JSTouchDispatcher` marca a view tocada (`markActiveTouchForTag`).
  2. Quando o dedo arrasta e a ScrollView assume o gesto, `onChildStartedNativeGesture` zera o
     `targetTag` **sem** chamar `sweepActiveTouchForTag`, e o `ACTION_UP` seguinte é ignorado
     (`childIsHandlingNativeGesture`). A marca fica pra sempre.
  3. `SurfaceMountingManager.deleteView` não destrói view marcada: joga em
     `mViewsToDeleteAfterTouchFinishes` esperando um fim de toque que nunca chega. O
     `onDropViewInstance` nunca roda.
  4. O expo-image só solta o bitmap no `OnViewDestroys` (= `onDropViewInstance`). Sem ele, o bitmap fica
     preso numa view viva e órfã. `Image.clearMemoryCache()` não alcança: não é cache, é recurso em uso.

  No leitor, a view React mais funda sob o dedo era a própria imagem da página, então **toda página em
  que o dedo encostou pra rolar vazava o bitmap inteiro**. Medido nos `.cbz` reais (amostra de 54
  capítulos em `D:\Manhwas`): página de 800×15000 = 46MB, a maior 1080×20461 = 84MB; um capítulo
  inteiro decodificado tem mediana de **~490MB** e chega a **1,1GB**. Alguns capítulos lidos e o Android
  começa a matar tudo (VPN, Bluetooth, launcher). Regras:
  - **`CellRendererComponent={ReaderCell}`** na FlatList: a célula tem `pointerEvents="none"`. O alvo
    do toque vira o contêiner de conteúdo da lista (uma view só, sem bitmap, que dura o capítulo).
  - **`ReaderPage` envolve a `Image` numa `View pointerEvents="none"`** (segunda trava). Tem que ser uma
    `View` do RN: a view nativa do expo-image (`ExpoView`) não implementa `ReactPointerEventsView`, então
    `pointerEvents` direto na `Image` é ignorado na busca do alvo (`TouchTargetHelper`).
  - **Nada de `TouchableOpacity`/`Pressable`/`onPress` dentro da página.** O toque de mostrar/esconder
    controles é detectado por `onTouchStart`/`onTouchMove`/`onTouchEnd` numa `View` em volta da FlatList
    (`tapRef`, `TAP_SLOP`, `TAP_MAX_MS`): toque curto e parado alterna; quando a ScrollView assume o
    gesto chega `touchCancel` e nada acontece.
  - **🚨 NUNCA um responder como ANCESTRAL da lista** (`Pressable`, `Touchable*`,
    `onStartShouldSetResponder`, `PanResponder`). A v1.5.14 pôs um `Pressable` em volta da FlatList e o
    scroll passou a travar: no Android a view que vira JS responder INTERCEPTA os `MOVE` seguintes
    (`JSResponderHandler.onInterceptTouchEvent` devolve `view.id == currentJSResponder`), antes de eles
    chegarem na ScrollView de dentro. O grant do responder vem do JS, então era uma corrida: arrasto
    rápido a ScrollView ganhava, arrasto lento o `Pressable` ganhava e a lista não descia. Touchable
    DENTRO da lista (botões do rodapé) não tem esse problema: a ScrollView intercepta antes dele.
    Corrigido na v1.5.14.1.
  - Vale pra **qualquer `Image` do expo-image dentro de lista rolável** no app: capa no `ManhwaCard` e
    na tela de Downloads também ficam em contêiner `pointerEvents="none"`. Ao criar uma lista nova com
    imagem, faça igual.
  - O que ainda vaza depois disso é a view-alvo em si (uma `ViewGroup` vazia por gesto, alguns bytes).
    Só some de vez com RN corrigido: no próximo `eas build`, subir o Expo SDK/RN ou aplicar um patch em
    `JSTouchDispatcher.onChildStartedNativeGesture` (chamar `sweepActiveTouchForTag` antes de zerar).
  - **Como conferir:** o log `[reader] memória de imagem liberada` traz `app X · livre Y`
    (`src/lib/memory.ts`, lido de `/proc/self/status` `VmRSS` e `/proc/meminfo` `MemAvailable`). O `app`
    **não** conta memória gráfica (bitmap de hardware do Glide fica fora do RSS); o número que acusa o
    vazamento é o **`livre`**, que não pode ir caindo capítulo após capítulo. O indicador de RAM na
    tela (home e cabeçalho do leitor) existiu da v1.5.14 à v1.6.0 só pra validar a correção; o dono
    confirmou que resolveu e pediu pra tirar (v1.6.1). **Não recolocar na interface** sem ele pedir.
- **Cancelamento por token.** `autoScrollTokenRef` guarda o scroll automático em andamento.
  `onScrollBeginDrag` (toque do usuário), `scrollToTop`, troca de capítulo, fechar e unmount cancelam — o
  cancelamento funciona mesmo com o boost já desligado (não depende de `renderBoost`, só do token).
  Enquanto o token existe, `handleEndReached` fica **suspenso** — senão os pulos intermediários (que
  encostam na borda do conteúdo montado, não no fim do capítulo) marcariam o capítulo como lido no meio.
  Desde a v1.5.12 o token carrega `onCancel`: os sleeps do `stepScrollTo` (`tokenSleep`) e o handle do
  `InteractionManager` são registrados nele, e `cancelScrollToken` acorda/cancela tudo **na hora**. Nada
  do scroll automático sobrevive ao unmount: antes, o loop seguia até 360ms com `setTimeout` vivo e o
  `runAfterInteractions` do "ir pro fim" rodava depois do fechamento. O `RemoteImageSizeProbe.dispose()`
  faz o mesmo com as medições remotas pendentes (antes um worker ficava até 15s preso no timeout).
- **`scrollToBottomSafe` chama `handleEndReached()` manualmente ao pousar** (v1.2.5). Antes disso, só
  o `onScroll`/`onEndReached` nativos da FlatList disparavam a checagem de "fim" — mas depois de um
  pouso 100% programático não sobra nenhum evento de scroll do usuário pra acioná-los, então o
  capítulo só marcava como lido se o usuário tocasse a tela depois. A chamada manual roda de forma
  síncrona logo após o token ser limpo (sem `await` entre as duas linhas), então um toque do usuário
  não consegue se intercalar; só dispara se o pouso não foi cancelado no meio do caminho.
- O botão "ir pro fim" para em `END_SAFE_GAP` (220px) **de propósito**: o `onScroll` marca como lido
  em `contentSize - 120`, então o botão te leva pra perto do fim sem marcar; a chamada manual acima
  é quem marca (via critério (b) do `handleEndReached`, altura ≥98% do total pré-calculado).
- ⚠️ `pages` (useMemo) tem que ficar declarado **antes** do efeito de pré-cálculo — ele usa `pages` na
  dep array, que é avaliada durante o render (declarar depois = TDZ/`ReferenceError` a cada render).
  A mesma regra vale pra qualquer `const`/`useCallback` referenciado na dep array de outro hook: pra
  refs (não entram em dep arrays), a ordem de declaração não importa.
- **Restaurar scroll = max(local, servidor).** Ao abrir um capítulo, lê o scroll local (AsyncStorage) E
  o do servidor (`GET .../scroll`) e usa o MAIOR. Se o local está mais adiantado, faz `PUT` (enfileira
  via `sync-queue` se falhar). Se o servidor está mais adiantado, atualiza o local. Offline → usa o local
  direto; o push pro servidor sai depois via `drainQueue`. Vale também pra capítulos baixados — eles
  CONSULTAM o servidor pra essa comparação (mas as páginas continuam 100% locais).
- **Flush de scroll no unmount.** `saveScrollPosition` tem debounce de 500ms; ao fechar o leitor ou
  trocar de capítulo, o cleanup do `useEffect` força o flush do último offset visto (local + servidor /
  fila) — antes o `setTimeout` pendente era engolido pela desmontagem e perdia o final do scroll.

## Cache local / leitura (`src/lib/cache.ts`)
- Índice em AsyncStorage por manhwa: `pending`/`cached` (entradas baixadas) + `read` (set de filenames lidos).
- **Retenção: só o último capítulo lido fica em disco (`MAX_CACHED = 1`), por até 7 dias.** `trimCached`
  mantém apenas o cached de MAIOR `chapter_number`; os demais são apagados do disco (mas continuam em
  `read`, que é permanente — não afeta o histórico de leitura, só o que fica baixado). `cleanupExpired`
  ainda apaga o último capítulo cacheado se `readAt` passar de 7 dias.
- **`withIndexLock()` serializa todo load→mutate→save do índice.** Como "Baixar tudo" roda vários
  manhwas em paralelo (`MANHWA_CONCURRENCY`), cada `syncManhwaLocal` faz ciclos curtos de load/save
  (reconciliação no início, um `commitDownloadedChapter` por capítulo baixado, trim no fim) em vez de
  segurar o índice inteiro carregado durante todo o download — sem isso, quem salvasse por último
  sobrescrevia o índice inteiro e apagava os `pending`/`cached` que outros manhwas tinham acabado de
  gravar (perda silenciosa, files no disco mas fora do índice). Os downloads de capítulo em si
  continuam 100% paralelos; só o load/save do índice é atômico. Qualquer nova função que faça
  load→mutate→save do índice deve passar pelo `withIndexLock`.
- **Capítulo entra em `pending` assim que termina de baixar** (`commitDownloadedChapter`, v1.5.13).
  Antes só entrava no fim do sync do manhwa inteiro: se o processo morresse no meio (OOM, app fechado à
  força), todos os já baixados ficavam no disco fora do índice, ocupando espaço sem aparecer em lugar
  nenhum e sendo baixados de novo depois. A fase 2 não re-adiciona: um capítulo lido nesse meio-tempo
  (pending→cached) voltaria pra `pending`.
- **Quem apaga ou grava o índice a partir de uma leitura dele usa `loadIndexStrict()`** (propaga a
  falha). O `loadIndex()` devolve `{}` quando a leitura falha: pra uma limpeza isso significa "nada
  baixado" (apagaria tudo), e um `saveIndex` em seguida gravaria o índice vazio por cima do real.
  `trimAllCached`, `cleanupExpired`, `cleanupCorrupted`, `cleanupOrphanedStorage` e
  `pruneRemovedManhwas` usam a versão estrita. As limpezas também pulam com índice vazio e pastas em disco.
- Páginas extraídas em disco: `Paths.document/manhwas/{id}/{filename}/page_N.jpg` (+ `cover.jpg`).
- **"Lido" vem do servidor** (`current_chapter` = posição na lista ordenada completa, 1-based, mesma
  convenção da web). O `GET /files` manda `read` em cada arquivo (posição ≤ `current_chapter` OU
  `ChapterProgress` existente, menos o capítulo em andamento; regra em `_preencher_lidos` no backend).
  `reconcileReadsWithServer()`/`applyReadReconcile` reescrevem o set `read` pra exatamente esses
  arquivos ao sincronizar e ao abrir online. A fila é drenada antes, pra não regredir leitura offline
  ainda não enviada. Backend antigo, sem `read`, cai em `1..current_chapter`.
- **Offline-first: ler o capítulo N marca 1..N-1 localmente.** `markChapterReadLocal` também acrescenta
  os anteriores (posição no snapshot `loadManhwaFiles`), espelhando o `_mark_previous_chapters_read`.
  O drain da fila chama `markReadThroughLocal(id, N)` quando o servidor ACEITA o PATCH. As duas funções
  só acrescentam; quem remove é a reconciliação online. O `ManhwaCard` ainda infere lido por
  `chapter_number ≤ current_chapter`, exceto no fallback offline sem snapshot, onde a numeração é só a
  ordem dos baixados (lá `currentChapter` fica 0).
- Ler um cap anterior faz o `current_chapter` regredir (igual ao back), mas os capítulos com
  `ChapterProgress` continuam lidos (nada é apagado no servidor).
- **Número do capítulo = POSIÇÃO na lista completa**, nunca o índice da lista filtrada (offline só tem
  os baixados). Offline a posição vem do índice no snapshot completo (`saveManhwaFiles`/`loadManhwaFiles`).
- **`getStorageUsage()`/`getManhwaStorage()` são assíncronas e NÃO tocam a thread JS.** A soma
  recursiva sai do `LegacyFS.getInfoAsync(uri)` — que faz o `walk` no nativo, dentro de um
  `AsyncFunction`. A versão antiga varria a árvore em JS (`dir.list()` + `entry.size`, ambos
  síncronos = milhares de chamadas JSI) e **congelava o app** justamente quando um download
  terminava e a tela de Downloads recalculava a linha. Mesma lógica do `deleteChapterDirAsync`:
  **operação de disco em massa vai pra API legacy assíncrona, nunca pra API nova síncrona.**
- O resultado fica memorizado por manhwa (`storageCache`, guarda a *Promise* → chamadas
  concorrentes compartilham uma varredura). Quem mexe no disco tem que chamar
  `invalidateStorageCache(manhwaId?)` — já é feito em `downloadChapter`, `downloadCover`,
  `deleteChapterDirAsync`, `removeManhwaLocal`, `cleanupCorrupted`, `cleanupExpired` e
  `cleanupOrphanedStorage`.

### 🚨 Armazenamento: o que é limitado, o que é limpo, o que NUNCA é apagado (v1.5.13)
O que o app grava no aparelho, e o teto de cada um:
- **Capítulos baixados** (`Paths.document/manhwas/{id}/{filename}/`): `pending` (não lidos) é
  **ilimitado por design**: é o que o usuário mandou baixar. `cached` (lidos) = `MAX_CACHED` (1) por
  manhwa, por até 7 dias. **Download nunca come os últimos `MIN_FREE_SPACE_BYTES` (500MB) livres**: o
  worker do `syncManhwaLocal` checa `Paths.availableDiskSpace` antes de cada capítulo, contando o pico
  de ~2× o tamanho (`.cbz` + páginas extraídas). Abaixo disso, para o sync daquele manhwa e conta o
  resto como erro (log `[cache] ⚠️ espaço livre insuficiente`).
- **Disk cache de imagens do expo-image** (`cacheDir/image_manager_disk_cache`, páginas remotas com
  `cachePolicy="disk"` + capas): o Glide 4.16 já limita a **250MB** num LRU próprio
  (`DiskCache.Factory.DEFAULT_DISK_CACHE_SIZE`; o expo-image não sobrescreve). O app mede a pasta no
  startup e ao fechar o leitor (`enforceImageDiskCacheLimit`) e chama `Image.clearDiskCache()` se ela
  passar de `IMAGE_DISK_CACHE_MAX_BYTES` (300MB): rede de segurança pra arquivo que o Glide perdeu de
  vista. `Image.clearMemoryCache()` (leitor) **não** mexe no disco.
- **Sessões de medição do leitor** (`cacheDir/reader-probe/<sessão>`, ver `RemoteImageSizeProbe`):
  apagadas no `dispose()` e, se o processo morreu antes, na inicialização (`sweepStaleProbeSessions`,
  que pula as sessões vivas deste processo).
- Fora do controle do app, mas limitados: `cacheDir/http-cache` (OkHttp do RN, 10MB). O disk cache do
  Fresco, de versões antigas que usavam `RNImage.getSize`, é ≤40MB e não recebe mais nada.
- AsyncStorage: índice, snapshots (`manhwa-files-v1`, `manhwa-list-v1`), scroll por capítulo
  (`manhwa-scroll-v1`, ~80 bytes por capítulo aberto, nunca podado) e fila offline (dedupe por chave).

**Limpeza de inicialização** (`runStartupStorageCleanup`, chamada no `_layout` depois da abertura da
home, na fila do lock atrás de `cleanupExpired`/`trimAllCached`). `cleanupOrphanedStorage` apaga de
`Paths.document/manhwas` só o que o índice NÃO conhece:
- pasta (ou arquivo solto) na raiz sem entrada de manhwa no índice;
- dentro de manhwa indexado: pasta de capítulo fora de `pending`/`cached` (download morto: `_chapter.cbz`
  parcial + páginas soltas) e `.cbz` solto.

**Nunca apaga**: pasta de capítulo listada em `pending`/`cached` (nem olha dentro), `cover.jpg` e
arquivos desconhecidos de manhwa indexado. **Pula tudo** com sync em andamento (`activeSyncs > 0`: a
pasta de um capítulo baixando ainda não está no índice) e com índice ilegível ou vazio com pastas em
disco. Roda dentro do `withIndexLock` e espera cada deleção: um sync que começar agora espera na fila do
lock, então nunca baixa numa pasta sendo apagada. Tudo assíncrono (`readDirectoryAsync`/`getInfoAsync`/
`deleteAsync` da API legacy), idempotente, erros só em `console.warn`. Diferente do `cleanupCorrupted`
(tela de Downloads), não remove capítulo indexado, nem o que está sem páginas.

**Saída da biblioteca:**
- Excluir o manhwa pelo app (`ManhwaCard.deleteManhwa`) chama `forgetManhwaLocal` depois do `DELETE`
  ok: disco, índice, scroll, snapshot da lista e último lido. Antes nada local era apagado, e os
  capítulos ficavam invisíveis (a tela de Downloads lista a partir do servidor).
- Excluído por fora (web): a home chama `pruneRemovedManhwas(ids)` com a lista fresca do
  `GET /api/manhwas` (todos, sem filtro). Sem capítulo baixado, esquece tudo (capa inclusive). **Com
  `pending`/`cached`, mantém** (regra do índice) e loga uma vez por sessão o tamanho. Esses ficam sem UI
  pra apagar: pendência conhecida.

Logs pra conferir no logcat (tag `ReactNativeJS`):
- `[cache] limpeza de inicialização: N órfãos em manhwas/, M sessões de medição, X MB liberados em Yms`
- `[cache] disco de imagens X MB (teto 300.0 MB), cacheDir total Y MB` (no startup), e
  `[cache] disco de imagens X MB > teto ... — limpo, X MB liberados` quando limpa.
- `[cache] limpeza de órfãos pulada: ...`, `[cache] ⚠️ espaço livre insuficiente ...` e
  `[cache] manhwa #id saiu da biblioteca ...`

## Download (`src/lib/download-manager.ts` + `background-download.ts`)
- `download-manager`: store observável (`useDownloadProgress`) de progresso por manhwa (caps + MB).
  `downloadManhwa`/`downloadAll` chamam `syncManhwaLocal`. Só baixa capítulos **não lidos**.
- `background-download`: foreground service (Android) via **@notifee/react-native** com notificação de
  barra de progresso; download continua com o app fechado. Fila **dinâmica** (`startBackgroundDownload`):
  vários downloads individuais em paralelo, novos itens entram na fila durante a execução.
  notifee é carregado de forma **lazy/protegida** (try/catch) — sem o módulo nativo (Expo Go / build
  antigo), cai no download in-app sem quebrar.
- **Baixar é só pela tela de Downloads** (Baixar tudo / individual). O botão **Sincronizar** (home) faz
  APENAS o sync do servidor (`drainQueue` + `POST /download-all`), igual à web — NÃO baixa no celular.
- **Parar** (`stopBackgroundDownload` / `requestCancel`): esvazia a fila e cancela; o capítulo em
  andamento termina e é salvo, o resto é abortado (`syncManhwaLocal` checa `shouldCancel` entre caps).
  Status `cancelled` no store. Botão "Parar" aparece na tela de Downloads enquanto baixa.

### 🚨 Contrato do foreground service (`registerForegroundService`) — LER antes de mexer
A promise devolvida pelo handler é o que **mantém o serviço vivo**. Enquanto ela estiver pendente, o
Android segura o processo em foreground com wake lock. Se ela nunca resolver, o serviço roda
indefinidamente — foi assim que o app derrubava o aparelho depois de ~1h de uso (soft reboot do
`system_server`: VPN, Bluetooth e Wi-Fi resetavam). Regras que **não** podem ser quebradas:

1. **Todo caminho tem que chegar em `resolve()`.** O `resolve()` fica no `finally` do `finish()`, que é
   idempotente (`settled`). Erro no meio do encerramento não pode pular o resolve.
2. **Nenhuma chamada nativa do notifee é esperada sem teto.** `settleWithin()` envolve
   `stopForegroundService`/`cancelNotification`/`displayNotification` com timeout de 10s e **nunca
   rejeita**. Se `stopForegroundService` não completa, o fallback é `cancelNotification` (cancelar a
   notificação também derruba o serviço). Os dois logam se completaram ou não.
3. **Dois watchdogs.** `FGS_STALL_TIMEOUT_MS` (10min sem nenhum progresso no store → aborta) e
   `FGS_MAX_RUNTIME_MS` (5h de teto absoluto). O de inatividade é o que salva do caso real: operação
   de rede nativa que trava (a VPN cai e o host do backend some).
4. **Notificação de progresso é THROTTLED (`NOTIF_THROTTLE_MS`, 2s) — não remover.** Rodam até
   `MANHWA_CONCURRENCY × CHAPTER_CONCURRENCY` = 20 downloads em paralelo e cada capítulo concluído
   emite no store. Postar `displayNotification` a cada emit são dezenas de chamadas binder por segundo
   por horas a fio dentro do `NotificationManagerService` — **essa era a causa direta do reset do
   aparelho**. `scheduleProgressNotification()` coalesce tudo num post que lê o `aggregate()` fresco na
   hora de disparar, e ainda deduplica por `done/total`.
5. **Guarda de reentrância (`fgsActive`).** O Android pode reentregar o start do serviço. Sem a guarda,
   uma segunda instância do handler criava um segundo `drainQueue` e um **segundo listener do store**
   (que só saía no `finally` da própria instância) — multiplicando o flood.
6. **`queueGeneration`.** Incrementada ao encerrar/parar. Os workers do `drainQueue` comparam a geração
   a cada volta e saem se a sessão deles morreu; senão um worker preso numa operação nativa voltaria a
   consumir a fila da sessão seguinte.
7. **`running`/`fgsActive` só são liberados no fim do teardown**, senão um toque durante os aguardos
   subiria uma sessão nova que o `stopForegroundService` da anterior derrubaria.

Timeouts de rede que sustentam tudo isso (o `fetch` do RN e o `File.downloadFileAsync` **não têm
timeout padrão** — promise pendente pra sempre num socket travado):
`FILES_FETCH_TIMEOUT_MS` (30s, `download-manager.ts`), `CHAPTER_INFO_TIMEOUT_MS` (30s) e `PAGE_TIMEOUT_MS`
(3min por página, `cache.ts`), e `INFO_TIMEOUT_MS` (30s, info do capítulo no leitor).

### Aviso de dados móveis (`src/lib/network.ts`, v1.6.0)
- `getConnectionKind()` / `useIsOnCellular()` leem o tipo de conexão do módulo nativo `ExpoNetwork`
  (pacote `expo-network`), carregado com `requireOptionalNativeModule`. **O APK de 25/08 não tem esse
  módulo**: nele tudo devolve `'unknown'`/`false` e nenhum aviso aparece. O aviso só passa a funcionar
  num APK construído com `expo-network` no `package.json` (dependência nativa → `eas build`, muda o
  fingerprint). Não importe `expo-network` direto: quebraria o bundle no APK sem o módulo.
- Na tela de Downloads: faixa amarela no topo enquanto estiver nos dados móveis, e um `Alert` de
  confirmação (com o tamanho estimado) antes de "Baixar tudo" e do download individual. O handler do
  botão "Baixar tudo" mudou; o layout/className dele não.
- Com VPN (Tailscale) funciona igual: no Android 10+ o módulo testa `TRANSPORT_CELLULAR` primeiro, e a
  rede da VPN carrega os transportes da rede de baixo (conferido no fonte do expo-network 8.0.8).
Ao mexer em download, **toda** operação de rede nova precisa de teto.

Pra depurar: os logs são prefixados `[fgs]` — `handler iniciado` → `encerrando (motivo)` →
`stopForegroundService completou/NÃO completou` → `promise resolvida`. Um `handler iniciado` sem o
`promise resolvida` correspondente é exatamente o bug de serviço pendurado.
- **Limpeza** (`cleanupCorrupted`): remove do disco o que está órfão/corrompido (pastas de manhwa/cap
  fora do índice, capítulos sem `page_0.jpg`, `_chapter.cbz` residual). Roda na tela de Downloads
  quando NÃO há download ativo — resolve o caso "X GB usado mas 0 baixado" de downloads interrompidos.
  Desde a v1.5.13 os órfãos também saem na inicialização (`cleanupOrphanedStorage`, ver "Armazenamento"
  acima), sem depender de abrir a tela de Downloads.
- **🚨 Capítulo é baixado PÁGINA A PÁGINA, nunca descompactado em JS (v1.5.15).** Sintoma (card "Ajuste
  no download"): "quando termina de enviar o arquivo, o app trava inteiro". Causa: `downloadChapter`
  baixava o `.cbz` e, ao chegar, fazia `cbzTemp.bytes()` (o capítulo inteiro, 5–70MB, no heap JS),
  `JSZip.loadAsync` e `File.write` SÍNCRONO por página — tudo na thread JS, com até 20 capítulos ao
  mesmo tempo (4 manhwas × 5). Agora:
  - `GET /read/{f}` → `total_pages`, depois `File.downloadFileAsync` de cada `/read/{f}/page/{i}` direto
    pra `page_{i}.jpg` (OkHttp no nativo, em stream): memória constante, zero CPU na thread JS. As rotas
    são as do leitor remoto, então a ordem das páginas é a mesma (`listar_paginas` no backend).
  - Concorrência: `PAGES_PER_CHAPTER` (3) por capítulo, `CHAPTER_CONCURRENCY` (2, era 5) por manhwa e um
    teto GLOBAL `MAX_PAGE_DOWNLOADS` (6) no app inteiro (`pageLimiter`), pra "Baixar tudo" não abrir
    dezenas de conexões no backend (cada página abre o `.cbz` lá). Medido no servidor real: ~0,6s por
    página; 135 páginas em ~16s com 6 de cada vez, mesmo total de bytes do `.cbz`.
  - **Conexão lenta (v1.6.0): não existe teto pro capítulo inteiro.** O antigo `CHAPTER_TIMEOUT_MS`
    (5min) contava também a espera na fila global, então em rede fraca capítulos grandes estouravam sem
    estarem travados, eram apagados e recomeçavam do zero, em laço. Agora: `CHAPTER_INFO_TIMEOUT_MS`
    (30s) pra info e `PAGE_TIMEOUT_MS` (3min) **por página, contado só depois que ela ganha a vez**.
    Conexão MORTA quem pega é o OkHttp do `downloadFileAsync` (10s sem receber nada → erro), e erro de
    rede é repetido: `PAGE_RETRIES` (2) com `retryUnlessTimeout`. **Timeout não é repetido**: a tentativa
    anterior continua viva no nativo escrevendo no mesmo arquivo, e duas escritas juntas corromperiam a
    página. O progresso em MB anda **a cada página** (`onPage` → `emitProgress`, no máximo um aviso a
    cada `PARTIAL_PROGRESS_MS`), e é isso que mantém vivo o watchdog de 10min do foreground service num
    download lento. A notificação não muda (deduplica por capítulos concluídos).
  - Uma página que esgota as tentativas derruba o capítulo inteiro (`runPages` para na primeira
    falha, `abandoned` impede as outras de repetirem) e a pasta é apagada com `LegacyFS.deleteAsync` (assíncrono); se não der tempo, a limpeza de
    órfãos da inicialização pega. Capítulo com página faltando NUNCA entra no índice.
  - Peças puras em `src/lib/page-pool.ts` (`createLimiter`, `runPages`, `withTimeout`), testadas em
    `src/lib/__tests__/page-pool.test.mjs` (`node <arquivo>`, Node 22.6+).
  - Pico de disco = 1× o capítulo (não há mais `.cbz` temporário). O `jszip` continua no `package.json`
    só porque mexer nele muda o fingerprint; não use.
  - O backend continua filtrando `.cbz` abaixo de `MIN_CBZ_SIZE_BYTES` (100KB) da listagem; no app esse
    limiar só marca capítulo suspeito na tela de Downloads (`possiblyCorrupted`).
- Tela de Downloads carrega **progressivamente** (linhas aparecem conforme prontas) e lê o índice uma
  única vez (`getManhwasWithLocalData`) pra abrir rápido.
- ⚠️ **NÃO mexer no botão "Baixar tudo" (`downloads.tsx`) sem pedir permissão ao usuário.** O usuário
  ajustou manualmente as classes desse botão (ex.: `pb-2 ml-1`) pra centralização correta — alterar
  className/layout dele desalinha e empurra o texto. Pergunte antes de tocar nesse botão.

## Fila offline (`src/lib/sync-queue.ts`)
- Leituras/scroll feitos offline são enfileirados e drenados (`drainQueue`) ao reconectar / foreground /
  sincronizar. Dedupe por manhwa mantendo o MAIOR `chapNum`.

## Nativo / build
- **@notifee/react-native** é dependência nativa → exige **`eas build`** (não basta `eas update`).
- O notifee declara o foreground service como `shortService` (limite ~3 min no Android 14+). O config
  plugin `plugins/withNotifeeForegroundServiceType.js` sobrescreve para `dataSync` (downloads longos).
  Permissões em `app.json`: `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_DATA_SYNC`, `POST_NOTIFICATIONS`, `WAKE_LOCK`.
- **`WAKE_LOCK` fica.** Foi cogitado removê-la ao investigar o reset do aparelho, mas: (a) ela não era a
  causa — o problema era o serviço **nunca encerrar**, e o wake lock só é segurado enquanto ele roda,
  então corrigir o ciclo de vida já elimina o wake lock indefinido; (b) a task headless que o notifee
  roda adquire um partial wake lock, e sem a permissão o serviço nativo quebra; (c) mexer em
  `permissions` muda o **fingerprint** → exigiria `eas build`, e a correção não chegaria por OTA.
- Perfil que gera **APK**: `preview` (`eas build -p android --profile preview`). `production` gera `.aab`.
- **Regra prática:** mudou só JS/TS → `eas update --branch preview` (abrir/fechar/reabrir o app aplica).
  Mudou dependência nativa, `app.json` ou plugins → `eas build`.
- `runtimeVersion` é `fingerprint`: um update OTA só chega num build com o mesmo fingerprint.

## Performance
- `ManhwaCard` e `Checkbox` são `React.memo`; callbacks passados (ex.: `fetchManhwas`) usam `useCallback`
  pra não re-renderizar a grade inteira a cada toque.

## Entregar via `eas update` (autorizado pro Claude)
O usuário liberou rodar `eas update` automaticamente para mudanças **só-JS/TS**. Procedimento por entrega:

1. Bumpar `APP_VERSION` em `mobile/src/lib/version.ts` (ex.: `1.1.10` → `1.1.11`).
   - Patch (`x.y.Z`) pra fix/ajuste; minor (`x.Y.0`) pra feature.
   - NÃO mexer no `expo.version` do `app.json` (fingerprint — quebra o update).
2. Documentar a mudança no topo do `mobile/CHANGELOG.md`, na nova versão.
3. Rodar do diretório `mobile/`:

   ```bash
   eas update --branch preview --message "vX.Y.Z: <resumo curto>"
   ```

4. Reportar a URL/ID do update no fim.

Quando NÃO rodar automaticamente (pedir antes):
- Mudou dependência nativa, plugin, `app.json` (qualquer campo), permissões, splash, ícones, ou
  qualquer arquivo em `android/` ou `ios/` → exige `eas build`, não `eas update`. Sempre confirmar.
- Branch diferente de `preview` (ex.: `production`) → confirmar.
- Rollback / republish / mudanças em segredos do EAS → confirmar.
