'use client'

import { useCallback, useEffect, useState } from 'react'
import { Ban, LayoutDashboard, Library, RefreshCw } from 'lucide-react'
import { api } from '@/lib/api'
import { Manhwa } from '@/lib/types'
import SyncPanel from '@/components/SyncPanel'
import ManhwaTable from '@/components/ManhwaTable'
import IgnoredList from '@/components/IgnoredList'

type Aba = 'sync' | 'manhwas' | 'ignorados'

const ABAS: { id: Aba; label: string; icon: React.ReactNode }[] = [
    { id: 'sync', label: 'Sincronizar', icon: <RefreshCw size={16} /> },
    { id: 'manhwas', label: 'Manhwas', icon: <Library size={16} /> },
    { id: 'ignorados', label: 'Ignorados', icon: <Ban size={16} /> },
]

export default function Painel() {
    const [aba, setAba] = useState<Aba>('sync')
    const [manhwas, setManhwas] = useState<Manhwa[]>([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)
    const [refreshKey, setRefreshKey] = useState(0)

    const carregar = useCallback(async () => {
        setLoading(true)
        try {
            setManhwas(await api<Manhwa[]>('/api/manhwas'))
            setError(null)
        } catch (e: any) {
            setError(e.message)
        } finally {
            setLoading(false)
        }
        setRefreshKey(k => k + 1)
    }, [])

    useEffect(() => {
        try {
            const salva = localStorage.getItem('painel.aba') as Aba | null
            if (salva && ABAS.some(a => a.id === salva)) setAba(salva)
        } catch { /* sem storage */ }
        carregar()
    }, [carregar])

    const trocarAba = (a: Aba) => {
        setAba(a)
        try { localStorage.setItem('painel.aba', a) } catch { /* ignora */ }
    }

    return (
        <main className="min-h-screen">
            <div className="max-w-7xl mx-auto px-4 py-5 space-y-5">
                <header className="flex flex-wrap items-center justify-between gap-3">
                    <div className="flex items-center gap-2">
                        <LayoutDashboard className="text-primary-500" />
                        <h1 className="text-2xl font-bold">Painel de controle</h1>
                    </div>
                    <span className="text-xs text-gray-500">{manhwas.length} manhwas no banco</span>
                </header>

                <nav className="flex gap-1 border-b border-gray-800">
                    {ABAS.map(a => (
                        <button key={a.id} onClick={() => trocarAba(a.id)}
                            className={`flex items-center gap-2 px-3 py-2 text-sm -mb-px border-b-2 transition ${aba === a.id
                                ? 'border-primary-500 text-white'
                                : 'border-transparent text-gray-400 hover:text-gray-200'}`}>
                            {a.icon} {a.label}
                        </button>
                    ))}
                </nav>

                {error && (
                    <div className="text-sm text-red-300 bg-red-900/30 border border-red-800/50 rounded-lg px-3 py-2 flex items-center justify-between gap-2">
                        <span>{error}</span>
                        <button className="btn-ghost" onClick={carregar}>Tentar de novo</button>
                    </div>
                )}

                {/* As abas ficam montadas: trocar de aba não perde um sync em andamento nem o resultado dele. */}
                <div hidden={aba !== 'sync'}><SyncPanel onChanged={carregar} /></div>
                <div hidden={aba !== 'manhwas'}><ManhwaTable manhwas={manhwas} loading={loading} onChanged={carregar} /></div>
                <div hidden={aba !== 'ignorados'}><IgnoredList refreshKey={refreshKey} /></div>
            </div>
        </main>
    )
}
