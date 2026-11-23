'use client'

import { useMemo, useState } from 'react'
import { ExternalLink, Pencil, Plus, Trash2 } from 'lucide-react'
import { api, coverSrc, isTelegramLink, postIdFromCover } from '@/lib/api'
import { Manhwa, STATUS_LABEL } from '@/lib/types'
import EditManhwaModal from './EditManhwaModal'
import DeleteModal from './DeleteModal'

type Filtro = 'todos' | 'sem_fonte' | 'download' | 'manual'

const FILTROS: { id: Filtro; label: string }[] = [
    { id: 'todos', label: 'Todos' },
    { id: 'sem_fonte', label: 'Sem fonte' },
    { id: 'download', label: 'Baixando' },
    { id: 'manual', label: 'Adicionados à mão' },
]

const PAGINA = 60

function semAcento(s: string) {
    return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
}

export default function ManhwaTable({ manhwas, loading, onChanged }: { manhwas: Manhwa[]; loading: boolean; onChanged: () => void }) {
    const [busca, setBusca] = useState('')
    const [filtro, setFiltro] = useState<Filtro>('todos')
    const [limite, setLimite] = useState(PAGINA)
    const [editando, setEditando] = useState<Manhwa | null | undefined>(undefined) // null = novo
    const [apagando, setApagando] = useState<Manhwa | null>(null)
    const [toggling, setToggling] = useState<number | null>(null)

    const contagem = useMemo(() => ({
        todos: manhwas.length,
        sem_fonte: manhwas.filter(m => !isTelegramLink(m.notes)).length,
        download: manhwas.filter(m => m.download).length,
        manual: manhwas.filter(m => postIdFromCover(m.cover_url) === null).length,
    }), [manhwas])

    const lista = useMemo(() => {
        const q = semAcento(busca.trim())
        return manhwas
            .filter(m => {
                if (filtro === 'sem_fonte' && isTelegramLink(m.notes)) return false
                if (filtro === 'download' && !m.download) return false
                if (filtro === 'manual' && postIdFromCover(m.cover_url) !== null) return false
                if (!q) return true
                return semAcento(m.title).includes(q) || String(m.id) === q || (m.notes ?? '').includes(q)
                    || String(postIdFromCover(m.cover_url) ?? '') === q
            })
            .sort((a, b) => a.title.localeCompare(b.title, 'pt-BR'))
    }, [manhwas, busca, filtro])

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
            <div className="flex flex-col sm:flex-row sm:items-start gap-2">
                <input className="input sm:max-w-sm" placeholder="Buscar por nome, id, post ou link…" value={busca}
                    onChange={e => { setBusca(e.target.value); setLimite(PAGINA) }} />
                <div className="flex flex-wrap gap-2 flex-1">
                    {FILTROS.map(f => (
                        <button key={f.id} onClick={() => { setFiltro(f.id); setLimite(PAGINA) }}
                            className={`btn ${filtro === f.id ? 'bg-primary-500 text-white' : 'bg-background-dark border border-gray-800 hover:bg-gray-800 text-gray-300'}`}>
                            {f.label} <span className="text-xs opacity-70 tabular-nums">{contagem[f.id]}</span>
                        </button>
                    ))}
                </div>
                <button className="btn-primary" onClick={() => setEditando(null)}><Plus size={16} /> Adicionar</button>
            </div>

            {loading && manhwas.length === 0 ? (
                <p className="text-gray-400 text-sm py-8 text-center">Carregando…</p>
            ) : lista.length === 0 ? (
                <p className="text-gray-400 text-sm py-8 text-center">Nenhum manhwa nesse filtro.</p>
            ) : (
                <div className="space-y-2">
                    {lista.slice(0, limite).map(m => {
                        const capa = coverSrc(m.cover_url)
                        const post = postIdFromCover(m.cover_url)
                        const temFonte = isTelegramLink(m.notes)
                        return (
                            <div key={m.id} className="card !p-3 flex flex-col sm:flex-row gap-2 sm:gap-3 sm:items-center">
                                <div className="flex gap-3 items-center min-w-0 flex-1">
                                {capa
                                    ? <img src={capa} alt="" loading="lazy" className="w-11 h-16 object-cover rounded shrink-0 bg-background-darker" />
                                    : <div className="w-11 h-16 rounded bg-background-darker shrink-0" />}
                                <div className="min-w-0 flex-1 space-y-1">
                                    <div className="flex items-baseline gap-2 flex-wrap">
                                        <span className="font-medium break-words">{m.title}</span>
                                        <span className="text-[11px] text-gray-500 font-mono">#{m.id}{post !== null ? ` · post ${post}` : ' · manual'}</span>
                                    </div>
                                    <div className="text-xs">
                                        {temFonte ? (
                                            <a href={m.notes!} target="_blank" rel="noreferrer" className="text-blue-400 hover:underline inline-flex items-center gap-1 break-all">
                                                {m.notes} <ExternalLink size={11} className="shrink-0" />
                                            </a>
                                        ) : (
                                            <span className="text-amber-400">Sem fonte do Telegram{m.notes ? ` (${m.notes})` : ''}</span>
                                        )}
                                    </div>
                                    <div className="text-[11px] text-gray-400 flex flex-wrap gap-x-3">
                                        <span>{STATUS_LABEL[m.status] ?? m.status}</span>
                                        <span>{m.andamento === 'finalizado' ? 'Finalizado' : 'Em andamento'}</span>
                                        <span>{m.total_chapters ? `${m.total_chapters} caps` : 'caps —'}</span>
                                        {m.medium_reaction ? <span>♥ {m.medium_reaction}</span> : null}
                                    </div>
                                </div>
                                </div>
                                <div className="flex items-center justify-end gap-1 shrink-0 border-t border-gray-800 pt-1 sm:border-0 sm:pt-0">
                                    {temFonte && (
                                        <button title="Baixar capítulos no sync" onClick={() => toggleDownload(m)} disabled={toggling === m.id}
                                            className="px-2 py-2 disabled:opacity-50">
                                            <div className={`relative w-9 h-5 rounded-full transition-colors ${m.download ? 'bg-blue-600' : 'bg-gray-700'}`}>
                                                <div className={`absolute top-0.5 w-4 h-4 rounded-full bg-white transition-transform ${m.download ? 'translate-x-[18px]' : 'translate-x-0.5'}`} />
                                            </div>
                                        </button>
                                    )}
                                    <button title="Editar" className="p-2 text-gray-300 hover:text-white" onClick={() => setEditando(m)}><Pencil size={16} /></button>
                                    <button title="Apagar" className="p-2 text-red-500 hover:text-red-400" onClick={() => setApagando(m)}><Trash2 size={16} /></button>
                                </div>
                            </div>
                        )
                    })}
                    {lista.length > limite && (
                        <button className="btn-ghost w-full" onClick={() => setLimite(l => l + PAGINA)}>
                            Mostrar mais ({lista.length - limite} restantes)
                        </button>
                    )}
                </div>
            )}

            {editando !== undefined && (
                <EditManhwaModal manhwa={editando} onClose={() => setEditando(undefined)} onSaved={onChanged} />
            )}
            {apagando && <DeleteModal manhwa={apagando} onClose={() => setApagando(null)} onDeleted={onChanged} />}
        </div>
    )
}
