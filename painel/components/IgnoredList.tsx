'use client'

import { useEffect, useState } from 'react'
import { Loader2, RotateCcw } from 'lucide-react'
import { api } from '@/lib/api'
import { Ignorado } from '@/lib/types'

export default function IgnoredList({ refreshKey }: { refreshKey: number }) {
    const [itens, setItens] = useState<Ignorado[] | null>(null)
    const [error, setError] = useState<string | null>(null)
    const [restaurando, setRestaurando] = useState<number | null>(null)

    const carregar = async () => {
        try {
            setItens(await api<Ignorado[]>('/api/telegram/ignorados'))
            setError(null)
        } catch (e: any) {
            setError(e.message)
        }
    }

    useEffect(() => { carregar() }, [refreshKey])

    const restaurar = async (post: number) => {
        if (!confirm(`Restaurar o post ${post}? O próximo import vai trazer ele de volta.`)) return
        setRestaurando(post)
        try {
            await api(`/api/telegram/ignorados/${post}`, { method: 'DELETE' })
            await carregar()
        } catch (e: any) {
            alert(e.message)
        } finally {
            setRestaurando(null)
        }
    }

    return (
        <div className="space-y-3">
            <p className="text-sm text-gray-400">
                Posts do tópico índice que o import pula: repostagens e manhwas apagados aqui. Fica em
                <code className="mx-1">backend/telegram_overrides.json</code>.
            </p>
            {error && <p className="text-sm text-red-400">{error}</p>}
            {itens === null ? (
                <p className="text-gray-400 text-sm">Carregando…</p>
            ) : itens.length === 0 ? (
                <p className="text-gray-400 text-sm">Nenhum post ignorado.</p>
            ) : (
                <div className="space-y-2">
                    {itens.map(i => (
                        <div key={i.post_id} className="card !p-3 flex flex-col sm:flex-row sm:items-center gap-2 sm:gap-3">
                            <div className="flex-1 min-w-0">
                                <span className="font-mono text-xs text-gray-500 block">post {i.post_id}</span>
                                <span className="text-sm break-words">{i.motivo}</span>
                            </div>
                            <button className="btn-ghost shrink-0 self-end sm:self-auto" disabled={restaurando === i.post_id} onClick={() => restaurar(i.post_id)}>
                                {restaurando === i.post_id ? <Loader2 size={16} className="animate-spin" /> : <RotateCcw size={16} />} Restaurar
                            </button>
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}
