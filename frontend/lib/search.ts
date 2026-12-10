// Busca de manhwas tolerante a erro de digitação, PT-BR e inglês.
//
// Roda 100% no cliente (sem backend), então no app funciona offline em cima da
// lista que já fica no cache. CÓPIA IDÊNTICA em frontend/lib/search.ts e mobile/src/lib/search.ts — o teste
// mobile/src/lib/__tests__/search.test.mjs falha se as duas divergirem.
//
// Como casa a consulta com o título:
//   - normaliza os dois (minúsculas, sem acento, só letras/números);
//   - cada palavra da consulta procura a melhor palavra do título: igual, começo
//     da palavra (digitação incompleta), plural/sufixo, ou com até 1-3 erros de
//     digitação (troca, falta, sobra ou inversão de letras, conforme o tamanho);
//   - palavras do título são expandidas com sinônimos PT↔EN (SYNONYMS), então
//     "rei demonio" acha "Demon King" mesmo quando o título só está em inglês;
//   - palavras grudadas ou separadas: "sololeveling" acha "Solo Leveling" e
//     "view point" acha "Viewpoint";
//   - artigos/preposições ("o", "de", "the", "of") pesam pouco.
// O título entra se as palavras da consulta cobrirem o bastante dele (MIN_SCORE);
// consulta toda errada não traz nada. O resultado vem do mais parecido ao menos.

/** Grupos de palavras equivalentes (já normalizadas: sem acento, minúsculas).
 *  Tirados dos títulos do acervo que têm PT e EN (" - ") e revisados à mão. */
const SYNONYMS: string[][] = [
    ['rei', 'reis', 'king', 'kings'],
    ['rainha', 'queen'],
    ['principe', 'prince'],
    ['princesa', 'princess'],
    ['imperador', 'emperor'],
    ['imperatriz', 'empress'],
    ['imperial', 'imperio', 'empire'],
    ['duque', 'duke', 'grao duque', 'graoduque', 'grandduke'],
    ['duquesa', 'duchess'],
    ['ducado', 'dukedom', 'duchy'],
    ['conde', 'count', 'earl'],
    ['condessa', 'countess'],
    ['lorde', 'senhor', 'lord'],
    ['dama', 'senhorita', 'lady', 'miss'],
    ['monarca', 'monarch'],
    ['tirano', 'tirana', 'tyrant'],
    ['demonio', 'demonios', 'demon', 'demons', 'demoniaco', 'demoniaca', 'demonic'],
    ['diabo', 'devil'],
    ['deus', 'deuses', 'god', 'gods'],
    ['deusa', 'goddess'],
    ['divino', 'divina', 'divine'],
    ['celestial', 'celestiais', 'heavenly', 'heaven', 'ceu'],
    ['anjo', 'angel'],
    ['santa', 'santo', 'saint'],
    ['sacerdote', 'padre', 'priest'],
    ['bruxa', 'witch'],
    ['mago', 'maga', 'mage', 'wizard', 'feiticeiro', 'sorcerer'],
    ['arquimago', 'archmage'],
    ['magia', 'magica', 'magico', 'magic', 'feitico', 'spell'],
    ['necromante', 'necromancer'],
    ['invocador', 'summoner'],
    ['cavaleiro', 'cavaleiros', 'knight', 'knights'],
    ['paladino', 'paladin'],
    ['guerreiro', 'guerreira', 'warrior'],
    ['soldado', 'soldier'],
    ['mercenario', 'mercenary'],
    ['assassino', 'assassina', 'assassin'],
    ['cacador', 'cacadora', 'hunter', 'hunters'],
    ['espada', 'sword'],
    ['espadachim', 'swordsman', 'swordmaster'],
    ['lamina', 'blade'],
    ['arma', 'armas', 'weapon', 'weapons'],
    ['heroi', 'heroina', 'hero', 'heroine'],
    ['vilao', 'viloes', 'villain', 'villains'],
    ['vila', 'villainess'],
    ['protagonista', 'lead', 'protagonist'],
    ['masculino', 'male'],
    ['feminina', 'feminino', 'female'],
    ['jogador', 'jogadora', 'player', 'players'],
    ['jogo', 'game'],
    ['nivel', 'level'],
    ['classe', 'rank', 'class'],
    ['sistema', 'system'],
    ['habilidade', 'habilidades', 'skill', 'skills'],
    ['masmorra', 'masmorras', 'dungeon', 'dungeons'],
    ['torre', 'tower'],
    ['academia', 'academy'],
    ['escola', 'school'],
    ['mestre', 'mestres', 'master', 'masters'],
    ['discipulo', 'discipula', 'discipulas', 'disciple', 'disciples'],
    ['seita', 'sect'],
    ['cla', 'clan'],
    ['culto', 'cult'],
    ['grupo', 'group', 'guilda', 'guild'],
    ['lider', 'leader'],
    ['chefe', 'boss'],
    ['marcial', 'marciais', 'martial'],
    ['artes', 'arte', 'arts', 'art'],
    ['cultivo', 'cultivation'],
    ['cultivador', 'cultivator'],
    ['imortal', 'immortal'],
    ['invencivel', 'invincible'],
    ['supremo', 'suprema', 'supreme', 'ultimate'],
    ['absoluto', 'absoluta', 'absolute'],
    ['forte', 'mais forte', 'strong', 'strongest'],
    ['fraco', 'weak', 'weakest'],
    ['genio', 'genial', 'genius'],
    ['prodigio', 'prodigy'],
    ['lenda', 'legend'],
    ['lendario', 'lendaria', 'legendary'],
    ['heroico', 'heroic'],
    ['perfeito', 'perfeita', 'perfect'],
    ['infinito', 'infinitos', 'infinite'],
    ['regressao', 'regression'],
    ['regressor', 'regressado', 'regressed', 'regressor'],
    ['reencarnacao', 'reincarnation'],
    ['reencarnado', 'reencarnada', 'reincarnated'],
    ['renascimento', 'renascido', 'renascida', 'rebirth', 'reborn'],
    ['retorno', 'retorna', 'retornou', 'volta', 'return', 'returns', 'returned'],
    ['evolucao', 'evolution'],
    ['despertar', 'despertou', 'awakening', 'awakened'],
    ['sobrevivendo', 'surviving'],
    ['sobrevivencia', 'survival'],
    ['sobreviver', 'survive'],
    ['apocalipse', 'apocalypse'],
    ['apocaliptico', 'apocalyptic'],
    ['mundo', 'world'],
    ['reino', 'realm', 'kingdom'],
    ['terra', 'earth'],
    ['norte', 'northern', 'north'],
    ['sul', 'south', 'southern'],
    ['fantasia', 'fantasy'],
    ['vida', 'life'],
    ['morte', 'death'],
    ['morrer', 'die'],
    ['sangue', 'blood'],
    ['guerra', 'war'],
    ['inimigo', 'enemy'],
    ['abismo', 'abyss'],
    ['sombra', 'sombras', 'shadow', 'shadows'],
    ['trevas', 'escuridao', 'sombrio', 'dark', 'darkness'],
    ['luz', 'light'],
    ['noite', 'night'],
    ['dia', 'day'],
    ['dias', 'days'],
    ['lua', 'moon'],
    ['sol', 'sun'],
    ['estrela', 'star'],
    ['vento', 'wind'],
    ['gelo', 'ice'],
    ['fogo', 'chama', 'fire', 'flame'],
    ['carmesim', 'crimson'],
    ['dourado', 'ouro', 'golden', 'gold'],
    ['aco', 'steel'],
    ['dragao', 'dragoes', 'dragon', 'dragons'],
    ['fera', 'besta', 'bestas', 'beast', 'beasts'],
    ['monstro', 'monstros', 'monster', 'monsters'],
    ['fantasma', 'fantasmas', 'ghost', 'ghosts'],
    ['cao', 'cachorro', 'dog'],
    ['louco', 'louca', 'mad', 'crazy'],
    ['amaldicoado', 'amaldicoada', 'cursed'],
    ['terror', 'horror'],
    ['amor', 'love'],
    ['coracao', 'heart'],
    ['casamento', 'marriage'],
    ['contrato', 'contract', 'contratual', 'contractual'],
    ['marido', 'husband'],
    ['esposa', 'wife'],
    ['noiva', 'bride'],
    ['namorada', 'girlfriend'],
    ['namorado', 'boyfriend'],
    ['familia', 'family'],
    ['pai', 'father', 'dad'],
    ['mae', 'mother', 'mom'],
    ['filho', 'son'],
    ['filha', 'daughter'],
    ['irmao', 'brother'],
    ['irma', 'sister'],
    ['tio', 'uncle'],
    ['tia', 'aunt'],
    ['neto', 'grandson'],
    ['neta', 'granddaughter'],
    ['bebe', 'baby'],
    ['crianca', 'child', 'kid'],
    ['garota', 'menina', 'girl'],
    ['garoto', 'menino', 'boy'],
    ['homem', 'man'],
    ['mulher', 'woman'],
    ['jovem', 'young'],
    ['cacula', 'youngest'],
    ['herdeiro', 'herdeira', 'heir', 'heiress'],
    ['mordomo', 'butler'],
    ['empregada', 'maid'],
    ['servo', 'serva', 'servant'],
    ['funcionario', 'servidor', 'civil'],
    ['promotor', 'prosecutor'],
    ['advogado', 'lawyer'],
    ['medico', 'doctor'],
    ['chef', 'cozinheiro', 'cook'],
    ['arquiteto', 'architect'],
    ['barbaro', 'barbarian'],
    ['estudante', 'aluno', 'student'],
    ['professor', 'instrutor', 'teacher', 'instructor'],
    ['idol', 'idolo'],
    ['estrela', 'star'],
    ['lixo', 'trash'],
    ['comum', 'ordinary'],
    ['facil', 'easy'],
    ['obcecado', 'obcecada', 'obcecados', 'obsessed'],
    ['escondendo', 'hiding'],
    ['proteger', 'protect'],
    ['cura', 'curandeiro', 'healing', 'healer'],
    ['desejo', 'wish'],
    ['jornada', 'journey'],
    ['conto', 'tale'],
    ['historia', 'story'],
    ['cronicas', 'chronicles'],
    ['caminho', 'path', 'way'],
    ['inicio', 'comeco', 'beginning'],
    ['fim', 'final', 'end', 'ending'],
    ['primeiro', 'primeira', 'first'],
    ['segundo', 'segunda', 'second'],
    ['ultimo', 'ultima', 'last'],
    ['novo', 'nova', 'new'],
    ['velho', 'velha', 'old'],
    ['grande', 'great'],
    ['anos', 'years'],
    ['tempo', 'time'],
    ['mil', 'thousand'],
    ['dez', 'ten'],
    ['cem', 'hundred'],
    ['um', 'uma', 'one'],
    ['dois', 'duas', 'two'],
    ['tres', 'three'],
    ['casa', 'house', 'home'],
    ['olhos', 'eyes', 'eyed'],
    ['mascara', 'mask'],
    ['verdade', 'truth'],
    ['viver', 'live'],
    ['matar', 'kill'],
    ['quero', 'quer', 'want', 'wants'],
    ['tudo', 'everything'],
    ['todos', 'everyone', 'all'],
    ['sozinho', 'alone'],
    ['apenas', 'so', 'just', 'only'],
    ['novamente', 'again'],
    ['depois', 'apos', 'after'],
    ['quando', 'when'],
    ['domador', 'domando', 'domesticando', 'domesticador', 'tamer', 'taming'],
    ['leitor', 'leitora', 'reader', 'readers'],
    ['onisciente', 'omniscient'],
    ['ponto de vista', 'viewpoint', 'point of view'],
    ['maximo', 'max', 'maxed', 'maximum'],
    ['novato', 'newbie', 'rookie'],
    ['subir', 'subindo', 'up'],
    ['alma', 'almas', 'soul', 'souls'],
    ['espirito', 'espiritos', 'spirit', 'spirits'],
    ['poder', 'poderes', 'power', 'powers'],
    ['forca', 'strength'],
    ['corpo', 'body'],
    ['mente', 'mind'],
    ['sonho', 'dream'],
    ['vinganca', 'revenge', 'vengeance'],
    ['traicao', 'betrayal'],
    ['segredo', 'secreto', 'secreta', 'secret'],
    ['escondido', 'escondida', 'oculto', 'oculta', 'hidden'],
    ['amigo', 'amiga', 'friend'],
    ['casar', 'casei', 'casada', 'casado', 'married', 'marry'],
    ['livro', 'book'],
    ['romance', 'novel'],
    ['flor', 'flores', 'flower', 'flowers'],
    ['fada', 'fairy'],
    ['raposa', 'fox'],
    ['lobo', 'wolf'],
    ['tigre', 'tiger'],
    ['gato', 'cat'],
    ['cobra', 'serpente', 'snake', 'serpent'],
    ['veneno', 'venenoso', 'poison'],
    ['punho', 'fist'],
    ['lanca', 'spear'],
    ['arqueiro', 'archer'],
    ['escudo', 'shield'],
    ['tanque', 'tank'],
    ['alquimista', 'alchemist'],
    ['ferreiro', 'blacksmith'],
    ['sacerdotisa', 'priestess'],
    ['zumbi', 'zumbis', 'zombie', 'zombies'],
    ['vampiro', 'vampire'],
    ['lobisomem', 'werewolf'],
    ['elfo', 'elfa', 'elf'],
    ['rico', 'rica', 'rich'],
    ['bilionario', 'billionaire'],
    ['pobre', 'poor'],
    ['empresa', 'company'],
    ['idiota', 'fool'],
    ['perigoso', 'perigosa', 'dangerous'],
    ['detetive', 'detective'],
    ['escritor', 'escritora', 'autor', 'autora', 'writer', 'author'],
    ['agente', 'agent'],
    ['tumulo', 'tumba', 'tomb', 'grave'],
    ['cisne', 'swan'],
]

const STOPWORDS = new Set([
    'o', 'a', 'os', 'as', 'de', 'do', 'da', 'dos', 'das', 'um', 'uma', 'e', 'em', 'no', 'na',
    'nos', 'nas', 'com', 'que', 'para', 'pra', 'por', 'ao', 'aos', 'se', 'eu', 'meu', 'minha',
    'the', 'of', 'an', 'to', 'in', 'on', 'and', 'is', 'my', 'i', 'me', 'at', 'for', 'with', 'by',
    's', 't',
])

/** Nota mínima (0..~1.5) pra um título entrar no resultado. */
const MIN_SCORE = 0.55
/** Fração da nota do melhor resultado abaixo da qual o resto é descartado. */
const RELATIVE_CUTOFF = 0.6
/** Bônus por artigo/preposição da consulta que também está no título. Artigo que
 *  NÃO está no título não penaliza ("tomb of the swan" acha "Swan's Grave"). */
const STOPWORD_BONUS = 0.04
/** Fator de uma palavra achada só via sinônimo de outro idioma. */
const SYNONYM_FACTOR = 0.9

/** Minúsculas, sem acento, e só [a-z0-9] separados por um espaço. */
export function normalizeText(s: string): string {
    return s
        .normalize('NFD')
        .replace(/[̀-ͯ]/g, '')
        .toLowerCase()
        .replace(/['’`´]/g, '') // "Reader's" → "readers", "Can't" → "cant"
        .replace(/[^a-z0-9]+/g, ' ')
        .trim()
}

function tokenize(s: string): string[] {
    const n = normalizeText(s)
    return n ? n.split(' ') : []
}

// palavra → palavras equivalentes (sem ela mesma). Entradas com espaço ("grao
// duque") viram a forma grudada, que casa com o composto de duas palavras do título.
const SYNONYM_MAP: Map<string, string[]> = (() => {
    const map = new Map<string, Set<string>>()
    for (const group of SYNONYMS) {
        const words = group.map(w => w.replace(/ /g, ''))
        for (const w of words) {
            let set = map.get(w)
            if (!set) map.set(w, (set = new Set()))
            for (const o of words) if (o !== w) set.add(o)
        }
    }
    const out = new Map<string, string[]>()
    map.forEach((set, w) => out.set(w, Array.from(set)))
    return out
})()

/** Distância de edição com transposição (OSA), parando cedo acima de `max`. */
function editDistance(a: string, b: string, max: number): number {
    const la = a.length, lb = b.length
    if (Math.abs(la - lb) > max) return max + 1
    let prev2: number[] = []
    let prev: number[] = new Array(lb + 1)
    for (let j = 0; j <= lb; j++) prev[j] = j
    for (let i = 1; i <= la; i++) {
        const cur: number[] = new Array(lb + 1)
        cur[0] = i
        let rowMin = cur[0]
        for (let j = 1; j <= lb; j++) {
            const cost = a.charCodeAt(i - 1) === b.charCodeAt(j - 1) ? 0 : 1
            let v = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
                v = Math.min(v, prev2[j - 2] + 1)
            }
            cur[j] = v
            if (v < rowMin) rowMin = v
        }
        if (rowMin > max) return max + 1
        prev2 = prev
        prev = cur
    }
    return prev[lb]
}

/** Quantos erros de digitação aceitar numa palavra de `len` letras. */
function allowedTypos(len: number): number {
    if (len <= 3) return 0
    if (len <= 5) return 1
    if (len <= 8) return 2
    return 3
}

/** Semelhança 0..1 entre uma palavra da consulta (q) e uma do título (t). */
function wordSimilarity(q: string, t: string): number {
    if (q === t) return 1
    const ql = q.length, tl = t.length
    // Digitação incompleta: "lev" → "leveling".
    if (tl > ql && t.startsWith(q)) return ql >= 3 ? 0.8 + 0.2 * (ql / tl) : 0.7
    // Plural/sufixo a mais: "players" → "player", "reis" → "rei".
    if (ql > tl && tl >= 3 && ql - tl <= 2 && q.startsWith(t)) return 0.85
    const max = allowedTypos(ql)
    if (max === 0) return 0
    // Filtro barato antes da distância de edição: erro na PRIMEIRA letra só vale se
    // a segunda bate (ou as duas trocaram de lugar). Corta a maioria do vocabulário.
    if (q[0] !== t[0] && q[1] !== t[1] && !(q[0] === t[1] && q[1] === t[0])) return 0
    let best = 0
    const d = editDistance(q, t, max)
    if (d <= max) best = 0.92 - 0.12 * d
    // Erro de digitação numa palavra ainda incompleta: "omnisc" → "omniscient".
    if (tl > ql + 1) {
        let dp = Math.min(editDistance(q, t.slice(0, ql), max), editDistance(q, t.slice(0, ql + 1), max))
        // Uma letra a mais na consulta ("omnisci" → "omnisc…") só em palavra longa:
        // em curta vira falso positivo ("swan" → "wan" de "wants").
        if (ql >= 6) dp = Math.min(dp, editDistance(q, t.slice(0, ql - 1), max))
        if (dp <= max && dp > 0) best = Math.max(best, 0.78 - 0.12 * dp)
    }
    return best
}

interface IndexedEntry<T> {
    item: T
    order: number
    /** Palavras do título, compostos de duas palavras vizinhas e sinônimos. */
    words: Map<string, number> // palavra → fator (1 = do título, SYNONYM_FACTOR = sinônimo)
    norm: string
    compact: string
}

export interface SearchIndex<T> {
    entries: IndexedEntry<T>[]
    /** Todas as palavras do acervo (dedup), pra comparar a consulta uma vez só. */
    vocab: string[]
    /** Semelhanças já calculadas por palavra da consulta (vale entre teclas). */
    simCache: Map<string, Map<string, number>>
}

export function buildSearchIndex<T>(items: T[], getText: (item: T) => string): SearchIndex<T> {
    const vocab = new Set<string>()
    const entries = items.map((item, order) => {
        const text = getText(item) || ''
        const tokens = tokenize(text)
        const words = new Map<string, number>()
        const add = (w: string, f: number) => {
            if ((words.get(w) ?? 0) < f) words.set(w, f)
            vocab.add(w)
        }
        tokens.forEach((t, i) => {
            add(t, 1)
            if (i + 1 < tokens.length) add(t + tokens[i + 1], 1)
        })
        // Sinônimos das palavras e dos compostos ("grao duque" → "graoduque").
        Array.from(words.keys()).forEach(w => {
            for (const s of SYNONYM_MAP.get(w) ?? []) add(s, SYNONYM_FACTOR)
        })
        const norm = tokens.join(' ')
        return { item, order, words, norm, compact: tokens.join('') }
    })
    return { entries, vocab: Array.from(vocab), simCache: new Map() }
}

/** Itens que batem com a consulta, do mais parecido ao menos. Consulta vazia → []. */
export function searchIndex<T>(index: SearchIndex<T>, query: string): T[] {
    const qTokens = tokenize(query)
    if (qTokens.length === 0) return []
    const qNorm = qTokens.join(' ')
    const qCompact = qTokens.join('')

    // Formas a procurar: cada palavra e cada par vizinho grudado ("view point" →
    // "viewpoint"). Compara cada forma com o vocabulário inteiro UMA vez.
    const forms = new Set<string>(qTokens)
    for (let i = 0; i + 1 < qTokens.length; i++) forms.add(qTokens[i] + qTokens[i + 1])
    const simByForm = new Map<string, Map<string, number>>()
    forms.forEach(f => {
        let m = index.simCache.get(f)
        if (!m) {
            m = new Map<string, number>()
            for (const w of index.vocab) {
                const s = wordSimilarity(f, w)
                if (s > 0) m.set(w, s)
            }
            if (index.simCache.size > 200) index.simCache.clear()
            index.simCache.set(f, m)
        }
        simByForm.set(f, m)
    })

    const isStop = qTokens.map(t => STOPWORDS.has(t))
    const significant = isStop.filter(x => !x).length

    const bestIn = (form: string, words: Map<string, number>): number => {
        const sims = simByForm.get(form)
        if (!sims || sims.size === 0) return 0
        let best = 0
        words.forEach((factor, w) => {
            const s = sims.get(w)
            if (s !== undefined && s * factor > best) best = s * factor
        })
        return best
    }

    const scored: { item: T; order: number; score: number }[] = []
    for (const e of index.entries) {
        const per = qTokens.map(t => bestIn(t, e.words))
        for (let i = 0; i + 1 < qTokens.length; i++) {
            const joined = bestIn(qTokens[i] + qTokens[i + 1], e.words)
            if (joined > Math.min(per[i], per[i + 1])) {
                per[i] = Math.max(per[i], joined)
                per[i + 1] = Math.max(per[i + 1], joined)
            }
        }
        let covered = 0
        let matchedSignificant = 0
        let stopBonus = 0
        per.forEach((sim, i) => {
            if (isStop[i]) {
                if (sim === 1) stopBonus += STOPWORD_BONUS
            } else {
                covered += sim
                if (sim > 0) matchedSignificant++
            }
        })
        let score: number
        if (significant > 0) {
            if (matchedSignificant === 0) continue
            score = covered / significant + Math.min(stopBonus, 0.12)
        } else {
            // Consulta só de artigos ("a", "the"): vale a semelhança deles mesmo.
            score = per.reduce((x, y) => x + y, 0) / per.length
        }
        if (qCompact.length >= 3 && e.compact.includes(qCompact)) score += 0.3
        if (e.norm.startsWith(qNorm)) score += 0.15
        else if ((' ' + e.norm).includes(' ' + qNorm)) score += 0.08
        if (score >= MIN_SCORE) scored.push({ item: e.item, order: e.order, score })
    }
    scored.sort((a, b) => b.score - a.score || a.order - b.order)
    // Quando algo casou muito bem, corta a cauda que casou só pela metade
    // ("return sss ranker" não precisa listar todo "return").
    const cutoff = scored.length ? scored[0].score * RELATIVE_CUTOFF : 0
    return scored.filter(s => s.score >= cutoff).map(s => s.item)
}
