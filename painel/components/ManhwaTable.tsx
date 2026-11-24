'use client'

import { useMemo, useState } from 'react'
import { AlertTriangle, ExternalLink, Pencil, Plus, Trash2 } from 'lucide-react'
import { api, coverSrc, isTelegramLink, postIdFromCover } from '@/lib/api'
import { ANDAMENTO_LABEL, Manhwa, Saude } from '@/lib/types'
import EditManhwaModal from './EditManhwaModal'
import DeleteModal from './DeleteModal'

type Filtro = 'todos' | 'atencao' | 'sem_fonte' | 'download' | 'manual'

const FILTROS: { id: Filtro; label: string }[] = [
    { id: 'todos', label: 'Todos' },
    { id: 'atencao', label: 'Atenção' },
    { id: 'sem_fonte', label: 'Sem fonte' },
    { id: 'download', label: 'Baixando' },
    { id: 'manual', label: 'À mão' },
]

const PAGINA = 60

function semAcento(s: string) {
    return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
}

const ROTULO_COR: Record<string, string> = {
    andamento: 'bg-teal-600/90',
    hiato: 'bg-amber-500/90 text-black',
    finalizado: 'bg-purple-600/90',
    cancelado: 'bg-gray-600/90',
}

interface Props {
    manhwas: Manhwa[]
    saude: Record<number, Saude>
    loading: boolean
    onChanged: () => void
}

export default function ManhwaTable({ manhwas, saude, loading, onChanged }: Props) {
    const [busca, setBusca] = useState('')
    const [filtro, setFiltro] = useState<Filtro>('todos')
    const [limite, setLimite] = useState(PAGINA)
    const [editando, setEditando] = useState<Manhwa | null | undefined>(undefined) // null = novo
    const [apagando, setApagando] = useState<Manhwa | null>(null)
    const [toggling, setToggling] = useState<number | null>(null)

    const contagem = useMemo(() => ({
        todos: manhwas.length,
        atencao: manhwas.filter(m => saude[m.id]?.atencao).length,
        sem_fonte: manhwas.filter(m => !isTelegramLink(m.notes)).length,
        download: manhwas.filter(m => m.download).length,
        manual: manhwas.filter(m => postIdFromCover(m.cover_url) === null).length,
    }), [manhwas, saude])

    const lista = useMemo(() => {
        const q = semAcento(busca.trim())
        return manhwas
            .filter(m => {
                if (filtro === 'atencao' && !saude[m.id]?.atencao) return false
                if (filtro === 'sem_fonte' && isTelegramLink(m.notes)) return false
                if (filtro === 'download' && !m.download) return false
                if (filtro === 'manual' && postIdFromCover(m.cover_url) !== null) return false
                if (!q) return true
                return semAcento(m.title).includes(q) || String(m.id) === q || (m.notes ?? '').includes(q)
                    || String(postIdFromCover(m.cover_url) ?? '') === q
            })
            .sort((a, b) => a.title.localeCompare(b.title, 'pt-BR'))
    }, [manhwas, saude, busca, filtro])

    const toggleDownload = async (m: Manhwa) => {
        setToggling(m.id)
        try {
            const atual = await api<Manhwa>(`/api/manhwas/${m.id}`)
            await api(`/api/manhwas/${m.id}`, { method: 'PUT', body: { ...atual, download: !atual.download } })
            onChanged()
        } catch (e: any) {
            alert(e.message)
        } finally {
            setToggling(null)
        }
    }

    return (
        <div className="space-y-3">
            {/* Celular: busca + adicionar numa linha, filtros numa linha rolável embaixo. lg+: tudo numa linha só. */}
            <div className="flex flex-wrap lg:flex-nowrap items-center gap-2">
                <input className="input flex-1 min-w-0 lg:max-w-xs order-1" placeholder="Buscar nome, id, post ou link…" value={busca}
                    onChange={e => { setBusca(e.target.value); setLimite(PAGINA) }} />
                <div className="order-3 lg:order-2 w-full lg:w-auto lg:flex-1 flex gap-1 sm:gap-1.5 overflow-x-auto no-scrollbar">
                    {FILTROS.map(f => (
                        <button key={f.id} onClick={() => { setFiltro(f.id); setLimite(PAGINA) }}
                            className={`btn shrink-0 whitespace-nowrap !gap-1 !px-2 sm:!px-2.5 !py-1.5 !text-xs sm:!text-sm ${filtro === f.id ? 'bg-primary-500 text-white' : 'bg-background-dark border border-gray-800 hover:bg-gray-800 text-gray-300'}`}>
                            {f.label} <span className="text-xs opacity-70 tabular-nums">{contagem[f.id]}</span>
                        </button>
                    ))}
                </div>
                <button className="btn-primary shrink-0 order-2 lg:order-3" title="Adicionar" onClick={() => setEditando(null)}>
                    <Plus size={16} /> <span className="hidden sm:inline">Adicionar</span>
                </button>
            </div>

            {loading && manhwas.length === 0 ? (
                <p className="text-gray-400 text-sm py-8 text-center">Carregando…</p>
            ) : lista.length === 0 ? (
                <p className="text-gray-400 text-sm py-8 text-center">Nenhum manhwa nesse filtro.</p>
            ) : (
                <>
                    <p className="text-xs text-gray-500">{lista.length} manhwa{lista.length > 1 ? 's' : ''}</p>
                    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-2 sm:gap-3">
                        {lista.slice(0, limite).map(m => {
                            const capa = coverSrc(m.cover_url)
                            const post = postIdFromCover(m.cover_url)
                            const temFonte = isTelegramLink(m.notes)
                            const atencao = saude[m.id]?.atencao
                            const rotulo = m.andamento || 'andamento'
                            return (
                                <div key={m.id} className="bg-background-dark border border-gray-800 hover:border-gray-600 transition rounded-lg overflow-hidden flex flex-col">
                                    <button className="relative aspect-[3/4] bg-background-darker block" title="Editar" onClick={() => setEditando(m)}>
                                        {capa && <img src={capa} alt="" loading="lazy" className="absolute inset-0 w-full h-full object-cover" />}
                                        <span className="absolute top-1.5 left-1.5 text-[10px] bg-black/70 rounded px-1.5 py-0.5 tabular-nums">
                                            {m.total_chapters ? `${m.total_chapters} caps` : '— caps'}
                                        </span>
                                        {atencao ? (
                                            <span title={atencao} className="absolute top-1.5 right-1.5 bg-amber-500 text-black rounded-full p-1 shadow">
                                                <AlertTriangle size={12} />
                                            </span>
                                        ) : !temFonte && (
                                            <span className="absolute top-1.5 right-1.5 text-[10px] bg-amber-500/90 text-black font-medium rounded px-1.5 py-0.5">Sem fonte</span>
                                        )}
                                        <span className={`absolute bottom-1.5 left-1.5 text-[10px] rounded px-1.5 py-0.5 ${ROTULO_COR[rotulo] ?? 'bg-gray-600/90'}`}>
                                            {ANDAMENTO_LABEL[rotulo] ?? rotulo}
                                        </span>
                                        {m.medium_reaction ? (
                                            <span className="absolute bottom-1.5 right-1.5 text-[10px] bg-black/70 text-rose-300 rounded px-1.5 py-0.5">♥ {m.medium_reaction}</span>
                                        ) : null}
                                    </button>
                                    <div className="p-2 flex-1 flex flex-col gap-1 min-w-0">
                                        <p className="text-xs sm:text-sm font-medium leading-tight line-clamp-2" title={m.title}>{m.title}</p>
                                        <p className="text-[10px] text-gray-500 font-mono truncate">
                                            #{m.id} · {post !== null ? `post ${post}` : 'manual'}
                                        </p>
                                        {atencao && <p className="text-[10px] text-amber-400 leading-tight line-clamp-2" title={atencao}>{atencao}</p>}
                                        {temFonte ? (
                                            <a href={m.notes!} target="_blank" rel="noreferrer" title={m.notes!}
                                                className="text-[10px] text-blue-400 hover:underline flex items-center gap-1 min-w-0">
                                                <span className="truncate">{m.notes!.replace(/^https?:\/\/(www\.)?/, '')}</span>
                                                <ExternalLink size={10} className="shrink-0" />
                                            </a>
                                        ) : (
                                            <span className="text-[10px] text-amber-400/80 truncate" title={m.notes ?? ''}>{m.notes || 'sem link'}</span>
                                        )}
                                        <div className="mt-auto pt-1 flex items-center justify-between">
                                            {temFonte ? (
                                                <button title={m.download ? 'Baixando no sync (clique para parar)' : 'Não baixa no sync (clique para ligar)'}
                                                    onClick={() => toggleDownload(m)} disabled={toggling === m.id} className="py-1 disabled:opacity-50">
                                                    <div className={`relative w-8 h-[18px] rounded-full transition-colors ${m.download ? 'bg-blue-600' : 'bg-gray-700'}`}>
                                                        <div className={`absolute top-0.5 w-3.5 h-3.5 rounded-full bg-white transition-transform ${m.download ? 'translate-x-[16px]' : 'translate-x-0.5'}`} />
                                                    </div>
                                                </button>
                                            ) : <span />}
                                            <div className="flex items-center">
                                                <button title="Editar" className="p-1.5 text-gray-300 hover:text-white" onClick={() => setEditando(m)}><Pencil size={14} /></button>
                                                <button title="Apagar" className="p-1.5 text-red-500 hover:text-red-400" onClick={() => setApagando(m)}><Trash2 size={14} /></button>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            )
                        })}
                    </div>
                    {lista.length > limite && (
                        <button className="btn-ghost w-full" onClick={() => setLimite(l => l + PAGINA)}>
                            Mostrar mais ({lista.length - limite} restantes)
                        </button>
                    )}
                </>
            )}

            {editando !== undefined && (
                <EditManhwaModal manhwa={editando} saude={editando ? saude[editando.id] : undefined} onClose={() => setEditando(undefined)} onSaved={onChanged} />
            )}
            {apagando && <DeleteModal manhwa={apagando} onClose={() => setApagando(null)} onDeleted={onChanged} />}
        </div>
    )
}
