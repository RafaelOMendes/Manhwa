'use client'

import { useState } from 'react'
import { Loader2, Trash2 } from 'lucide-react'
import { api, postIdFromCover } from '@/lib/api'
import { Manhwa } from '@/lib/types'

export default function DeleteModal({ manhwa, onClose, onDeleted }: { manhwa: Manhwa; onClose: () => void; onDeleted: () => void }) {
    const postId = postIdFromCover(manhwa.cover_url)
    const [ignorar, setIgnorar] = useState(true)
    const [busy, setBusy] = useState(false)
    const [error, setError] = useState<string | null>(null)

    const apagar = async () => {
        setBusy(true)
        setError(null)
        try {
            await api(`/api/manhwas/${manhwa.id}?ignorar_no_import=${ignorar}`, { method: 'DELETE' })
            onDeleted()
            onClose()
        } catch (e: any) {
            setError(e.message)
            setBusy(false)
        }
    }

    return (
        <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-3" onClick={onClose}>
            <div onClick={e => e.stopPropagation()} className="bg-background-darker border border-gray-800 rounded-xl w-full max-w-md p-4 space-y-4">
                <h2 className="font-semibold text-lg">Apagar “{manhwa.title}”?</h2>
                <p className="text-sm text-gray-400">
                    Sai do banco. Os .cbz em disco ficam onde estão.
                </p>
                {postId !== null ? (
                    <label className="flex items-start gap-2 text-sm cursor-pointer">
                        <input type="checkbox" checked={ignorar} onChange={e => setIgnorar(e.target.checked)} className="w-4 h-4 mt-0.5" />
                        <span>
                            Não importar de novo do Telegram
                            <span className="block text-xs text-gray-500">O post {postId} vai para Ignorados (dá para restaurar lá).</span>
                        </span>
                    </label>
                ) : (
                    <p className="text-xs text-gray-500">Adicionado à mão (sem post do índice): o import não traz ele de volta.</p>
                )}
                {error && <p className="text-sm text-red-400">{error}</p>}
                <div className="flex justify-end gap-2">
                    <button className="btn-ghost" onClick={onClose}>Cancelar</button>
                    <button className="btn bg-red-600 hover:bg-red-700 text-white" disabled={busy} onClick={apagar}>
                        {busy ? <Loader2 size={16} className="animate-spin" /> : <Trash2 size={16} />} Apagar
                    </button>
                </div>
            </div>
        </div>
    )
}
