'use client'

import Link from 'next/link'
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { ArrowLeft, Check, Loader2, Play, Plus, RefreshCw, Save, Sparkles, Trash2, Upload, Wand2 } from 'lucide-react'
import { api, API_BASE } from '@/lib/api'

type Cap = { cap: number; arquivo: string; motor?: string; nota_diag?: number; nota_trad?: number; sessao: boolean; aprovado: boolean }
type Obra = { obra: string; caps: Cap[]; ficha: boolean }
type Regra = { texto: string; data: string }
type Regras = { geral: Record<string, Regra[]>; obras: Record<string, Record<string, Regra[]>>; ajustes: { geral: any; obras: Record<string, any> } }
type Fatia = { y0: number; y1: number; arquivo: string }
type Fala = { id: number; en: string; tipo?: string; duvida?: boolean; apagar?: boolean; box?: number[]; editado?: boolean }
type Sessao = {
    chave: string; obra: string; cap: number; etapa?: string; erro?: string | null; rodando?: boolean
    largura?: number; original?: Fatia[]; final?: Fatia[]; blocos?: number[][]; falas?: Fala[]
    itens?: Record<string, [string, string]>; qualidade?: any; nota_diag?: any; revisao?: any[]
    avaliados?: Record<string, { categorias: string[]; comentario: string }>
    nota_usuario?: number; comentario_usuario?: string; aprovado?: boolean; aplicado?: string
}

const ETAPAS = [
    { id: 'ocr', nome: '1. OCR (texto em inglês)' },
    { id: 'traducao', nome: '2. Tradução' },
    { id: 'verificacao', nome: '3. Verificação' },
    { id: 'regras', nome: '4. Regras do treino' },
] as const
type Aba = typeof ETAPAS[number]['id']

const TIPOS = ['balao', 'narracao', 'sistema', 'cenario', 'sfx']
const ESTILOS: Record<string, string> = { n: 'normal', g: 'grito', s: 'sussurro', x: 'não traduzir' }
const PROBLEMAS: [string, string][] = [
    ['fonte_pequena', 'Fonte pequena'], ['fonte_grande', 'Fonte grande'], ['descentralizado', 'Descentralizado'],
    ['ingles_sobrando', 'Inglês sobrando'], ['falta_traducao', 'Falta tradução'], ['nao_coube', 'Não coube / cortado'],
    ['separar', 'Deveria estar separado'], ['juntar', 'Deveria estar junto'], ['traducao_errada', 'Tradução ruim'],
    ['apagou_desenho', 'Apagou o desenho'], ['quebra_linha', 'Quebra de linha ruim'],
]
const NOME_ETAPA: Record<string, string> = { ocr: 'OCR', traducao: 'Tradução', verificacao: 'Verificação', diagramacao: 'Diagramação' }

const img = (chave: string, arq: string, v?: string) => `${API_BASE}/api/calibracao/sessao/${chave}/img/${arq}?v=${encodeURIComponent(v ?? '')}`

/** Recorte de uma área da tira (pode cruzar duas fatias). */
function Recorte({ s, fatias, box, largura, v, marca }: { s: Sessao; fatias: Fatia[]; box: number[]; largura: number; v?: string; marca?: boolean }) {
    const pad = 40
    const x0 = Math.max(0, box[0] - pad), x1 = Math.min(s.largura ?? 800, box[2] + pad)
    const y0 = Math.max(0, box[1] - pad), y1 = box[3] + pad
    const esc = largura / (x1 - x0)
    const W = (s.largura ?? 800) * esc
    return (
        <div className="relative overflow-hidden rounded bg-white" style={{ width: largura, height: (y1 - y0) * esc }}>
            {fatias.filter(f => f.y1 > y0 && f.y0 < y1).map(f => (
                // eslint-disable-next-line @next/next/no-img-element
                <img key={f.arquivo} src={img(s.chave, f.arquivo, v)} alt="" className="absolute max-w-none"
                    style={{ left: -x0 * esc, top: (f.y0 - y0) * esc, width: W }} />
            ))}
            {marca && <div className="absolute border-2 border-red-500/80" style={{
                left: (box[0] - x0) * esc, top: (box[1] - y0) * esc, width: (box[2] - box[0]) * esc, height: (box[3] - box[1]) * esc,
            }} />}
        </div>
    )
}

export default function Calibrar() {
    const [obras, setObras] = useState<Obra[]>([])
    const [regras, setRegras] = useState<Regras | null>(null)
    const [resumo, setResumo] = useState<any>(null)
    const [obra, setObra] = useState('')
    const [cap, setCap] = useState<number | null>(null)
    const [s, setS] = useState<Sessao | null>(null)
    const [aba, setAba] = useState<Aba>('ocr')
    const [erro, setErro] = useState<string | null>(null)
    const [ok, setOk] = useState<string | null>(null)
    const [ocupado, setOcupado] = useState(false)

    const carregarObras = useCallback(() => {
        api<{ obras: Obra[]; regras: Regras; resumo: any }>('/api/calibracao/obras').then(d => {
            setObras(d.obras); setRegras(d.regras); setResumo(d.resumo)
            setObra(o => o || d.obras[0]?.obra || '')
        }).catch(e => setErro(e.message))
    }, [])
    useEffect(carregarObras, [carregarObras])

    const chaveAtual = useMemo(() => {
        if (!obra || cap == null) return null
        const base = obra.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^A-Za-z0-9]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 60)
        return `${base}_${Number(cap)}`
    }, [obra, cap])

    const carregarSessao = useCallback(async () => {
        if (!chaveAtual) return
        try {
            setS(await api<Sessao>(`/api/calibracao/sessao/${chaveAtual}`))
        } catch {
            setS(null)
        }
    }, [chaveAtual])
    useEffect(() => { setS(null); carregarSessao() }, [carregarSessao])
    useEffect(() => {
        if (!s?.rodando) return
        const t = setInterval(carregarSessao, 4000)
        return () => clearInterval(t)
    }, [s?.rodando, carregarSessao])
    useEffect(() => { if (s && !s.rodando) carregarObras() }, [s?.rodando]) // eslint-disable-line react-hooks/exhaustive-deps

    const caps = obras.find(o => o.obra === obra)?.caps ?? []

    const executar = async (fn: () => Promise<any>, msg?: string) => {
        setErro(null); setOk(null); setOcupado(true)
        try {
            const r = await fn()
            if (r && r.chave) setS(r)
            if (msg) setOk(msg)
            return r
        } catch (e: any) {
            setErro(e.message)
        } finally {
            setOcupado(false)
        }
    }
    const rodar = (etapas: string[] | null, refazer = false) =>
        executar(() => api('/api/calibracao/iniciar', { method: 'POST', body: { obra, cap, etapas, refazer } }))

    const interrompida = s && !s.rodando && s.etapa
    return (
        <main className="max-w-7xl mx-auto p-4 space-y-4">
            <div className="flex items-center gap-3">
                <Link href="/" className="btn-ghost"><ArrowLeft size={16} /> Painel</Link>
                <h1 className="text-xl font-semibold">Calibrar tradução</h1>
                {resumo && <span className="text-xs text-gray-400">{resumo.total} avaliações · {resumo.aprovados} traduções aprovadas viram exemplo</span>}
            </div>
            <p className="text-sm text-gray-400">
                O ciclo: escolha um capítulo → confira cada etapa e marque o que está errado → escreva as regras (ou gere a partir das suas marcações) →
                <b> Refazer e validar</b> → confira de novo. Quando ficar bom, aprove e use <b>Retraduzir tudo</b> no painel.
            </p>

            <section className="card flex flex-wrap items-end gap-3">
                <label className="text-sm space-y-1">
                    <span className="text-gray-400">Obra</span>
                    <select className="input min-w-[260px]" value={obra} onChange={e => { setObra(e.target.value); setCap(null) }}>
                        {obras.map(o => <option key={o.obra} value={o.obra}>{o.obra}</option>)}
                    </select>
                </label>
                <label className="text-sm space-y-1">
                    <span className="text-gray-400">Capítulo</span>
                    <select className="input min-w-[200px]" value={cap ?? ''} onChange={e => setCap(e.target.value ? Number(e.target.value) : null)}>
                        <option value="">escolha</option>
                        {caps.map(c => (
                            <option key={c.cap} value={c.cap}>
                                {c.cap} {c.aprovado ? '✓ aprovado' : c.sessao ? '• em calibração' : ''}{c.nota_diag != null ? ` (diag ${c.nota_diag})` : ''}
                            </option>
                        ))}
                    </select>
                </label>
                {cap != null && !s && (
                    <button className="btn-blue" disabled={ocupado} onClick={() => rodar(null, true)}>
                        <Play size={16} /> Começar calibração (baixa, lê, traduz e monta)
                    </button>
                )}
                {s && (
                    <>
                        <button className="btn-blue" disabled={ocupado || s.rodando} onClick={() => rodar(['ocr', 'traducao', 'montar'])}
                            title="Refaz tudo desde o OCR usando as regras atuais">
                            <RefreshCw size={16} /> Refazer e validar (tudo)
                        </button>
                        <button className="btn-ghost" disabled={ocupado || s.rodando || !s.falas} onClick={() => rodar(['traducao', 'montar'])}
                            title="Mantém o OCR (com suas correções) e traduz de novo">
                            <Wand2 size={16} /> Só traduzir de novo
                        </button>
                        <button className="btn-ghost" disabled={ocupado || s.rodando || !s.itens} onClick={() => rodar(['montar'])}
                            title="Mantém a tradução (com suas correções) e só diagrama de novo">
                            <RefreshCw size={16} /> Só remontar
                        </button>
                    </>
                )}
            </section>

            {s?.rodando && <p className="text-blue-300 text-sm flex items-center gap-2"><Loader2 size={16} className="animate-spin" /> {s.etapa || 'trabalhando'}… (pode levar alguns minutos)</p>}
            {interrompida && <p className="text-amber-400 text-sm">A etapa “{s!.etapa}” foi interrompida (o backend reiniciou). Clique em refazer.</p>}
            {s?.erro && <p className="text-red-400 text-sm">Erro: {s.erro}</p>}
            {erro && <p className="text-red-400 text-sm">{erro}</p>}
            {ok && <p className="text-emerald-400 text-sm">{ok}</p>}

            <div className="flex flex-wrap gap-2">
                {ETAPAS.map(e => (
                    <button key={e.id} className={aba === e.id ? 'btn-primary' : 'btn-ghost'} onClick={() => setAba(e.id)}>{e.nome}</button>
                ))}
            </div>

            {aba === 'regras' && regras && (
                <AbaRegras obra={obra} regras={regras} onMudou={carregarObras} executar={executar} />
            )}
            {aba !== 'regras' && !s && <p className="text-gray-400 text-sm">Escolha um capítulo e comece a calibração.</p>}
            {aba === 'ocr' && s?.falas && s.original && <AbaOcr s={s} executar={executar} />}
            {aba === 'traducao' && s?.falas && <AbaTraducao s={s} executar={executar} />}
            {aba === 'verificacao' && s?.final && <AbaVerificacao s={s} executar={executar} />}
            {s && aba !== 'regras' && aba !== 'ocr' && !s.itens && !s.rodando && <p className="text-gray-400 text-sm">Ainda sem tradução: clique em “Só traduzir de novo”.</p>}
        </main>
    )
}

type Exec = (fn: () => Promise<any>, msg?: string) => Promise<any>

/* ---------------------------------------------------------------- 1. OCR */
function AbaOcr({ s, executar }: { s: Sessao; executar: Exec }) {
    const [falas, setFalas] = useState<Fala[]>([])
    const [sel, setSel] = useState<number | null>(null)
    const [novo, setNovo] = useState<number[] | null>(null) // primeiro clique do texto faltando
    const [modoNovo, setModoNovo] = useState(false)
    const [redesenhar, setRedesenhar] = useState<number | null>(null) // índice do quadro sendo redesenhado
    const arrasto = useRef<{ i: number; modo: string; x: number; y: number; b: number[] } | null>(null)
    const LARG = 520
    const esc = LARG / (s.largura ?? 800)
    useEffect(() => { setFalas((s.falas ?? []).map(f => ({ ...f }))) }, [s.falas])
    const refs = useRef<Record<number, HTMLDivElement | null>>({})

    const mudar = (i: number, campo: Partial<Fala>) => setFalas(fs => fs.map((f, k) => k === i ? { ...f, ...campo } : f))
    const marcando = modoNovo || redesenhar != null
    const lista = useRef<HTMLDivElement | null>(null)
    const mostrarNaLista = (i: number) => {  // rola só a lista (não a página)
        const el = refs.current[i], l = lista.current
        if (el && l) l.scrollTo({ top: el.offsetTop - l.clientHeight / 2 + el.clientHeight / 2, behavior: 'smooth' })
    }
    const clicar = (ev: React.MouseEvent<HTMLDivElement>, fat: Fatia) => {
        if (!marcando) return
        const r = ev.currentTarget.getBoundingClientRect()
        const x = Math.round((ev.clientX - r.left) / esc), y = Math.round((ev.clientY - r.top) / esc) + fat.y0
        if (!novo) { setNovo([x, y]); return }
        const box = [Math.min(novo[0], x), Math.min(novo[1], y), Math.max(novo[0], x), Math.max(novo[1], y)]
        if (redesenhar != null) {
            const i = redesenhar
            setFalas(fs => fs.map((f, k) => k === i ? { ...f, box, editado: f.id >= 0 } : f))
        } else {
            const en = prompt('Texto em inglês que está nessa área:') ?? ''
            setFalas(fs => [...fs, { id: -1 - fs.length, en, tipo: 'narracao', box }])
        }
        setNovo(null); setModoNovo(false); setRedesenhar(null)
    }
    const caixa = (f: Fala) => f.box ?? (f.id >= 0 ? s.blocos?.[f.id]?.slice(0, 4) : undefined)
    const caixas = falas.map((f, i) => ({ f, i, b: caixa(f) })).filter(x => x.b)

    // arrastar o quadro (mover) ou os cantos (redimensionar)
    const comecarArrasto = (ev: React.MouseEvent, i: number, modo: string) => {
        if (marcando) return
        ev.preventDefault(); ev.stopPropagation()
        setSel(i)
        arrasto.current = { i, modo, x: ev.clientX, y: ev.clientY, b: [...caixa(falas[i])!] }
    }
    useEffect(() => {
        const mover = (ev: MouseEvent) => {
            const a = arrasto.current
            if (!a) return
            const dx = Math.round((ev.clientX - a.x) / esc), dy = Math.round((ev.clientY - a.y) / esc)
            let [x0, y0, x1, y1] = a.b
            if (a.modo === 'mover') { x0 += dx; x1 += dx; y0 += dy; y1 += dy }
            if (a.modo.includes('e')) x1 += dx
            if (a.modo.includes('w')) x0 += dx
            if (a.modo.includes('s')) y1 += dy
            if (a.modo.includes('n')) y0 += dy
            const box = [Math.min(x0, x1 - 6), Math.min(y0, y1 - 6), Math.max(x1, x0 + 6), Math.max(y1, y0 + 6)]
            setFalas(fs => fs.map((f, k) => k === a.i ? { ...f, box, editado: f.id >= 0 } : f))
        }
        const soltar = () => { arrasto.current = null }
        window.addEventListener('mousemove', mover)
        window.addEventListener('mouseup', soltar)
        return () => { window.removeEventListener('mousemove', mover); window.removeEventListener('mouseup', soltar) }
    }, [esc])
    const salvar = () => executar(() => api(`/api/calibracao/sessao/${s.chave}/ocr`, { method: 'POST', body: { falas } }),
        'OCR salvo. Agora use “Só traduzir de novo”.')

    return (
        <div className="grid md:grid-cols-[auto,1fr] gap-4">
            <div className="h-[78vh] overflow-y-auto rounded border border-gray-800" style={{ width: LARG + 12 }}>
                {s.original!.map(fat => (
                    <div key={fat.arquivo} className={`relative select-none ${marcando ? 'cursor-crosshair' : ''}`} style={{ width: LARG }} onClick={ev => clicar(ev, fat)}>
                        {/* eslint-disable-next-line @next/next/no-img-element */}
                        <img src={img(s.chave, fat.arquivo, s.chave)} alt="" style={{ width: LARG }} draggable={false} />
                        {caixas.filter(({ b }) => b![3] > fat.y0 && b![1] < fat.y1).map(({ f, i, b }) => (
                            <div key={i} title={f.en}
                                onMouseDown={ev => comecarArrasto(ev, i, 'mover')}
                                onClick={ev => { if (marcando) return; ev.stopPropagation(); setSel(i); mostrarNaLista(i) }}
                                className={`absolute border-2 ${marcando ? 'pointer-events-none' : 'cursor-move'} ${f.apagar ? 'border-gray-500 border-dashed' : sel === i ? 'border-yellow-400 bg-yellow-300/10' : f.editado ? 'border-sky-400' : f.box ? 'border-emerald-400' : 'border-red-500'}`}
                                style={{ left: b![0] * esc, top: (b![1] - fat.y0) * esc, width: (b![2] - b![0]) * esc, height: (b![3] - b![1]) * esc }}>
                                <span className="absolute -top-4 left-0 text-[10px] bg-red-600 text-white px-1">{i}</span>
                                {sel === i && !marcando && (['nw', 'ne', 'sw', 'se'] as const).map(c => (
                                    <span key={c} onMouseDown={ev => comecarArrasto(ev, i, c)}
                                        className="absolute w-3 h-3 bg-yellow-400 border border-black"
                                        style={{
                                            [c.includes('n') ? 'top' : 'bottom']: -6, [c.includes('w') ? 'left' : 'right']: -6,
                                            cursor: c === 'nw' || c === 'se' ? 'nwse-resize' : 'nesw-resize',
                                        }} />
                                ))}
                            </div>
                        ))}
                        {novo && novo[1] >= fat.y0 && novo[1] < fat.y1 && (
                            <div className="absolute w-2 h-2 bg-emerald-400 rounded-full" style={{ left: novo[0] * esc - 4, top: (novo[1] - fat.y0) * esc - 4 }} />
                        )}
                    </div>
                ))}
            </div>
            <div className="space-y-2">
                <div className="flex flex-wrap gap-2 sticky top-0 bg-[#1f1c1c] py-2 z-10">
                    <button className="btn-blue" onClick={salvar}><Save size={16} /> Salvar OCR</button>
                    <button className={modoNovo ? 'btn-primary' : 'btn-ghost'} onClick={() => { setModoNovo(!modoNovo); setRedesenhar(null); setNovo(null) }}>
                        <Plus size={16} /> {modoNovo ? (novo ? 'Clique no canto oposto' : 'Clique num canto do texto') : 'Marcar texto que faltou'}
                    </button>
                    {redesenhar != null && (
                        <button className="btn-primary" onClick={() => { setRedesenhar(null); setNovo(null) }}>
                            Redesenhando #{redesenhar}: {novo ? 'clique no canto oposto' : 'clique num canto'} (cancelar)
                        </button>
                    )}
                    <span className="text-xs text-gray-400 self-center w-full">
                        {falas.length} textos · clique num quadro para selecionar, arraste para mover, puxe os cantos amarelos para redimensionar ·
                        vermelho = achado, azul = ajustado por você, verde = novo, tracejado = apagar
                    </span>
                </div>
                <div ref={lista} className="h-[70vh] overflow-y-auto space-y-2 pr-2 relative">
                    {falas.map((f, i) => (
                        <div key={i} ref={el => { refs.current[i] = el }}
                            className={`card !p-2 flex gap-2 items-start ${sel === i ? 'ring-2 ring-yellow-400' : ''} ${f.apagar ? 'opacity-50' : ''}`}
                            onClick={() => setSel(i)}>
                            <span className="text-xs text-gray-400 w-6 pt-2">{i}</span>
                            <textarea className="input !py-1 flex-1" rows={2} value={f.en} onChange={e => mudar(i, { en: e.target.value })} />
                            <select className="input !py-1 !w-28" value={f.tipo ?? 'balao'} onChange={e => mudar(i, { tipo: e.target.value })}>
                                {TIPOS.map(t => <option key={t}>{t}</option>)}
                            </select>
                            <div className="flex flex-col gap-1">
                                <button className="btn-ghost !px-2 !py-1" title={f.apagar ? 'Manter' : 'Não é texto: apagar'} onClick={() => mudar(i, { apagar: !f.apagar })}>
                                    <Trash2 size={14} />
                                </button>
                                <button className="btn-ghost !px-2 !py-1 !text-[10px]" title="Desenhar o quadro de novo (2 cliques na imagem)"
                                    onClick={ev => { ev.stopPropagation(); setSel(i); setModoNovo(false); setNovo(null); setRedesenhar(i) }}>
                                    quadro
                                </button>
                                {f.editado && (
                                    <button className="btn-ghost !px-2 !py-1 !text-[10px]" title="Voltar o quadro original"
                                        onClick={ev => { ev.stopPropagation(); mudar(i, { box: undefined, editado: false }) }}>desfaz</button>
                                )}
                            </div>
                            {f.duvida && <span className="text-[10px] text-amber-400 pt-2">posição aprox.</span>}
                        </div>
                    ))}
                </div>
            </div>
        </div>
    )
}

/* ---------------------------------------------------------------- 2. Tradução */
function AbaTraducao({ s, executar }: { s: Sessao; executar: Exec }) {
    const [itens, setItens] = useState<Record<string, [string, string]>>({})
    const [aprovadas, setAprovadas] = useState<Set<number>>(new Set())
    useEffect(() => { setItens(JSON.parse(JSON.stringify(s.itens ?? {}))); setAprovadas(new Set()) }, [s.itens])
    if (!s.itens) return null
    const alterados = Object.fromEntries(Object.entries(itens).filter(([k, v]) => {
        const o = s.itens![k]; return !o || o[0] !== v[0] || o[1] !== v[1]
    }))
    const salvar = () => executar(() => api(`/api/calibracao/sessao/${s.chave}/traducao`, {
        method: 'POST', body: { itens: alterados, aprovadas: Array.from(aprovadas) },
    }), `Salvo: ${Object.keys(alterados).length} corrigida(s), ${aprovadas.size} aprovada(s) — viram exemplo nas próximas traduções. Use “Só remontar” para ver no balão.`)
    const q = s.qualidade
    return (
        <div className="space-y-2">
            <div className="flex flex-wrap gap-2 items-center sticky top-0 bg-[#1f1c1c] py-2 z-10">
                <button className="btn-blue" onClick={salvar}><Save size={16} /> Salvar ({Object.keys(alterados).length} corrigidas, {aprovadas.size} aprovadas)</button>
                <button className="btn-ghost" onClick={() => setAprovadas(new Set((s.falas ?? []).filter(f => !(String(f.id) in alterados)).map(f => f.id)))}>
                    <Check size={16} /> Aprovar todas as que não mexi
                </button>
                {q && <span className="text-xs text-gray-400">Nota da IA revisora: {q.nota} · {q.corrigidas} correções · {q.alertas?.length ?? 0} alertas</span>}
            </div>
            <div className="grid grid-cols-[2rem,1fr,1.4fr,7rem,2.5rem] gap-2 text-xs text-gray-400 px-2">
                <span>#</span><span>Inglês</span><span>Nossa tradução</span><span>Estilo</span><span>OK</span>
            </div>
            {(s.falas ?? []).map(f => {
                const v = itens[String(f.id)] ?? ['', 'n']
                const mudou = String(f.id) in alterados
                return (
                    <div key={f.id} className={`grid grid-cols-[2rem,1fr,1.4fr,7rem,2.5rem] gap-2 items-start card !p-2 ${mudou ? 'ring-1 ring-blue-500' : aprovadas.has(f.id) ? 'ring-1 ring-emerald-500' : ''}`}>
                        <span className="text-xs text-gray-400 pt-2">{f.id}</span>
                        <div className="text-sm pt-1">
                            {f.en}
                            {f.tipo && f.tipo !== 'balao' && <span className="ml-1 text-[10px] text-purple-300">[{f.tipo}]</span>}
                        </div>
                        <textarea className="input !py-1" rows={2} value={v[0]}
                            onChange={e => setItens(it => ({ ...it, [f.id]: [e.target.value, v[1]] }))} />
                        <select className="input !py-1" value={v[1]} onChange={e => setItens(it => ({ ...it, [f.id]: [v[0], e.target.value] }))}>
                            {Object.entries(ESTILOS).map(([k, n]) => <option key={k} value={k}>{n}</option>)}
                        </select>
                        <button className={`btn-ghost !px-2 ${aprovadas.has(f.id) ? '!bg-emerald-700' : ''}`} title="Aprovar como está"
                            onClick={() => setAprovadas(a => { const n = new Set(a); n.has(f.id) ? n.delete(f.id) : n.add(f.id); return n })}>
                            <Check size={14} />
                        </button>
                    </div>
                )
            })}
        </div>
    )
}

/* ---------------------------------------------------------------- 3. Verificação */
function AbaVerificacao({ s, executar }: { s: Sessao; executar: Exec }) {
    const [marc, setMarc] = useState<Record<string, { categorias: string[]; comentario: string }>>({})
    const [nota, setNota] = useState<number>(s.nota_usuario ?? 50)
    const [coment, setComent] = useState(s.comentario_usuario ?? '')
    const [verTira, setVerTira] = useState(false)
    useEffect(() => { setMarc(JSON.parse(JSON.stringify(s.avaliados ?? {}))) }, [s.avaliados])
    const v = s.final?.[0]?.arquivo + (s.nota_diag?.nota ?? '') + (s as any).atualizado
    const toggle = (id: number, c: string) => setMarc(m => {
        const a = m[id] ?? { categorias: [], comentario: '' }
        const cats = a.categorias.includes(c) ? a.categorias.filter(x => x !== c) : [...a.categorias.filter(x => x !== 'ok'), c]
        return { ...m, [id]: { ...a, categorias: cats } }
    })
    const salvarBalao = (id: number, cats?: string[]) => {
        const a = marc[id] ?? { categorias: [], comentario: '' }
        const categorias = cats ?? (a.categorias.length ? a.categorias : ['ok'])
        setMarc(m => ({ ...m, [id]: { ...a, categorias } }))
        return executar(() => api(`/api/calibracao/sessao/${s.chave}/balao`, { method: 'POST', body: { id, categorias, comentario: a.comentario } }))
    }
    const ativos = (s.falas ?? []).filter(f => s.itens?.[String(f.id)]?.[1] !== 'x')
    return (
        <div className="space-y-3">
            <div className="card flex flex-wrap items-end gap-3 sticky top-0 z-10">
                <label className="text-sm space-y-1">
                    <span className="text-gray-400">Sua nota do capítulo: <b className="text-white">{nota}</b></span>
                    <input type="range" min={0} max={100} value={nota} onChange={e => setNota(Number(e.target.value))} className="w-48 block" />
                </label>
                <input className="input !w-80" placeholder="Comentário geral (o que mais incomodou)" value={coment} onChange={e => setComent(e.target.value)} />
                <button className="btn-ghost" onClick={() => executar(() => api(`/api/calibracao/sessao/${s.chave}/nota`, { method: 'POST', body: { nota, comentario: coment, aprovado: false } }), 'Nota salva.')}>
                    <Save size={16} /> Salvar nota
                </button>
                <button className="btn-blue" onClick={() => executar(async () => {
                    await api(`/api/calibracao/sessao/${s.chave}/nota`, { method: 'POST', body: { nota, comentario: coment, aprovado: true } })
                    return api(`/api/calibracao/sessao/${s.chave}/aplicar`, { method: 'POST' })
                }, 'Aprovado e gravado no .cbz do capítulo.')}>
                    <Upload size={16} /> Aprovar e gravar no capítulo
                </button>
                <button className="btn-ghost" onClick={() => setVerTira(!verTira)}>{verTira ? 'Ver balão por balão' : 'Ver a tira inteira'}</button>
                <span className="text-xs text-gray-400">
                    Nota automática da diagramação: {s.nota_diag?.nota ?? '—'} · {Object.keys(marc).length}/{ativos.length} balões avaliados
                    {s.aplicado && ' · gravado no capítulo'}
                </span>
            </div>
            {verTira ? (
                <div className="grid grid-cols-2 gap-2 max-w-4xl">
                    <div>{s.original!.map(f => <img key={f.arquivo} src={img(s.chave, f.arquivo, s.chave)} alt="" className="w-full" />)}</div> {/* eslint-disable-line @next/next/no-img-element */}
                    <div>{s.final!.map(f => <img key={f.arquivo} src={img(s.chave, f.arquivo, v)} alt="" className="w-full" />)}</div> {/* eslint-disable-line @next/next/no-img-element */}
                </div>
            ) : ativos.map(f => {
                const b = s.blocos?.[f.id]
                if (!b) return null
                const a = marc[f.id]
                const salvo = s.avaliados?.[String(f.id)]
                return (
                    <div key={f.id} className={`card !p-3 flex flex-wrap gap-3 ${salvo ? (salvo.categorias.includes('ok') ? 'ring-1 ring-emerald-600' : 'ring-1 ring-amber-600') : ''}`}>
                        <div className="flex gap-2">
                            <Recorte s={s} fatias={s.original!} box={b} largura={260} v={s.chave} marca />
                            <Recorte s={s} fatias={s.final!} box={b} largura={260} v={v} />
                        </div>
                        <div className="flex-1 min-w-[280px] space-y-2">
                            <p className="text-xs text-gray-400">#{f.id} {f.tipo && f.tipo !== 'balao' ? `[${f.tipo}] ` : ''}{f.en}</p>
                            <p className="text-sm font-medium">{s.itens?.[String(f.id)]?.[0]}</p>
                            <div className="flex flex-wrap gap-1">
                                <button className="btn-ghost !py-1 !px-2 !text-xs !bg-emerald-800" onClick={() => salvarBalao(f.id, ['ok'])}><Check size={12} /> Está bom</button>
                                {PROBLEMAS.map(([c, n]) => (
                                    <button key={c} onClick={() => toggle(f.id, c)}
                                        className={`btn-ghost !py-1 !px-2 !text-xs ${a?.categorias.includes(c) ? '!bg-amber-700 !border-amber-500' : ''}`}>{n}</button>
                                ))}
                            </div>
                            <div className="flex gap-2">
                                <input className="input !py-1" placeholder="Comentário (ex.: “fonte deveria ocupar o balão todo”)" value={a?.comentario ?? ''}
                                    onChange={e => setMarc(m => ({ ...m, [f.id]: { categorias: m[f.id]?.categorias ?? [], comentario: e.target.value } }))} />
                                <button className="btn-blue !py-1" onClick={() => salvarBalao(f.id)}><Save size={14} /> Salvar</button>
                            </div>
                        </div>
                    </div>
                )
            })}
        </div>
    )
}

/* ---------------------------------------------------------------- 4. Regras */
function AbaRegras({ obra, regras, onMudou, executar }: { obra: string; regras: Regras; onMudou: () => void; executar: Exec }) {
    const [texto, setTexto] = useState('')
    const [etapa, setEtapa] = useState('traducao')
    const [escopo, setEscopo] = useState<'geral' | 'obra'>('geral')
    const [sugestoes, setSugestoes] = useState<any>(null)
    const [gerando, setGerando] = useState(false)
    const aj = { ...(regras.ajustes?.geral ?? {}), ...(regras.ajustes?.obras?.[obra] ?? {}) }
    const [escala, setEscala] = useState<number>(aj.escala_fonte ?? 1)
    const [centr, setCentr] = useState<boolean>(aj.centralizar ?? true)
    useEffect(() => { setEscala(aj.escala_fonte ?? 1); setCentr(aj.centralizar ?? true) }, [obra, regras]) // eslint-disable-line react-hooks/exhaustive-deps

    const add = async (et: string, t: string, ob: string) => {
        await executar(() => api('/api/calibracao/regras', { method: 'POST', body: { etapa: et, texto: t, obra: ob } }), 'Regra adicionada: vale a partir do próximo “Refazer”.')
        onMudou()
    }
    const rem = async (et: string, i: number, ob: string) => {
        await executar(() => api('/api/calibracao/regras', { method: 'POST', body: { etapa: et, indice: i, obra: ob } }))
        onMudou()
    }
    const lista = (titulo: string, mapa: Record<string, Regra[]>, ob: string) => (
        <div className="card space-y-2">
            <h3 className="font-semibold">{titulo}</h3>
            {Object.keys(NOME_ETAPA).map(et => (mapa[et]?.length ? (
                <div key={et}>
                    <p className="text-xs text-gray-400">{NOME_ETAPA[et]}</p>
                    <ul className="space-y-1">
                        {mapa[et].map((r, i) => (
                            <li key={i} className="flex gap-2 items-start text-sm">
                                <span className="flex-1">• {r.texto}</span>
                                <button className="text-gray-500 hover:text-red-400" onClick={() => rem(et, i, ob)}><Trash2 size={14} /></button>
                            </li>
                        ))}
                    </ul>
                </div>
            ) : null))}
            {!Object.values(mapa).some(l => l?.length) && <p className="text-sm text-gray-500">Nenhuma regra ainda.</p>}
        </div>
    )
    return (
        <div className="grid md:grid-cols-2 gap-4">
            <div className="space-y-4">
                <div className="card space-y-2">
                    <h3 className="font-semibold">Mandar o que precisa mudar</h3>
                    <p className="text-xs text-gray-400">Vira instrução de prioridade máxima no prompt da etapa escolhida (OCR, tradução, revisor e verificador).</p>
                    <textarea className="input" rows={3} value={texto} onChange={e => setTexto(e.target.value)}
                        placeholder="Ex.: “Grito curto (AUGH, ACK) vira AAAH/ARGH, nunca palavra inventada” ou “Não traduza o nome das técnicas”" />
                    <div className="flex flex-wrap gap-2">
                        <select className="input !w-40" value={etapa} onChange={e => setEtapa(e.target.value)}>
                            {Object.entries(NOME_ETAPA).map(([k, n]) => <option key={k} value={k}>{n}</option>)}
                        </select>
                        <select className="input !w-48" value={escopo} onChange={e => setEscopo(e.target.value as any)}>
                            <option value="geral">Todas as obras</option>
                            <option value="obra">Só {obra.slice(0, 22)}</option>
                        </select>
                        <button className="btn-blue" disabled={!texto.trim()} onClick={async () => { await add(etapa, texto, escopo === 'obra' ? obra : ''); setTexto('') }}>
                            <Plus size={16} /> Adicionar regra
                        </button>
                    </div>
                </div>
                <div className="card space-y-2">
                    <h3 className="font-semibold">Diagramação de {obra.slice(0, 30)}</h3>
                    <label className="text-sm block">Tamanho da fonte: <b>{Math.round(escala * 100)}%</b>
                        <input type="range" min={0.7} max={1.8} step={0.05} value={escala} onChange={e => setEscala(Number(e.target.value))} className="w-full" />
                    </label>
                    <label className="text-sm flex items-center gap-2">
                        <input type="checkbox" checked={centr} onChange={e => setCentr(e.target.checked)} /> Sempre centralizar no balão
                    </label>
                    <button className="btn-ghost" onClick={async () => {
                        await executar(() => api('/api/calibracao/ajustes', { method: 'POST', body: { obra, escala_fonte: escala, centralizar: centr } }), 'Ajuste salvo: use “Só remontar” para ver.')
                        onMudou()
                    }}><Save size={16} /> Salvar ajuste</button>
                </div>
                <div className="card space-y-2">
                    <h3 className="font-semibold">Aprender com as suas marcações</h3>
                    <p className="text-xs text-gray-400">A IA lê o que você marcou e comentou e propõe regras. Você escolhe quais entram.</p>
                    <button className="btn-blue" disabled={gerando} onClick={async () => {
                        setGerando(true); setSugestoes(null)
                        try {
                            await executar(async () => {
                                let st: any = await api('/api/calibracao/sugerir', { method: 'POST', body: { obra } })
                                for (let i = 0; st.rodando && i < 150; i++) {
                                    await new Promise(r => setTimeout(r, 2000))
                                    st = await api('/api/calibracao/sugerir')
                                }
                                if (st.rodando) throw new Error('A IA está demorando demais. Tente de novo em alguns minutos.')
                                if (st.erro) throw new Error(st.erro)
                                setSugestoes(st.resultado)
                            })
                        } finally { setGerando(false) }
                    }}>
                        {gerando ? <Loader2 size={16} className="animate-spin" /> : <Sparkles size={16} />}
                        {gerando ? 'A IA está lendo suas avaliações… (até 1–2 min)' : 'Gerar regras das minhas avaliações'}
                    </button>
                    {sugestoes && (
                        <div className="space-y-1">
                            {sugestoes.ajustes?.escala_fonte && (
                                <p className="text-sm">Você marcou muito “fonte {sugestoes.ajustes.escala_fonte > escala ? 'pequena' : 'grande'}”: sugiro fonte em <b>{Math.round(sugestoes.ajustes.escala_fonte * 100)}%</b>{' '}
                                    <button className="underline text-blue-300" onClick={() => setEscala(sugestoes.ajustes.escala_fonte)}>usar</button></p>
                            )}
                            {(sugestoes.regras ?? []).map((r: any, i: number) => (
                                <div key={i} className="flex gap-2 items-start text-sm">
                                    <span className="text-xs text-purple-300 w-24 shrink-0">{NOME_ETAPA[r.etapa]}{r.obra ? ' (obra)' : ''}</span>
                                    <span className="flex-1">{r.texto}</span>
                                    <button className="btn-ghost !py-0.5 !px-2 !text-xs" onClick={async () => {
                                        await add(r.etapa, r.texto, r.obra)
                                        setSugestoes((sg: any) => ({ ...sg, regras: sg.regras.filter((_: any, k: number) => k !== i) }))
                                    }}><Plus size={12} /> Adicionar</button>
                                </div>
                            ))}
                            {!sugestoes.regras?.length && !sugestoes.ajustes?.escala_fonte && <p className="text-sm text-gray-500">Sem marcações suficientes ainda.</p>}
                        </div>
                    )}
                </div>
            </div>
            <div className="space-y-4">
                {lista('Regras para todas as obras', regras.geral, '')}
                {lista(`Regras só de ${obra.slice(0, 30)}`, regras.obras?.[obra] ?? {}, obra)}
            </div>
        </div>
    )
}
