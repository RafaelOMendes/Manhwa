'use client'

import { useEffect, useRef, useState } from 'react'
import { CheckCircle, Download, FlaskConical, Loader2, RefreshCw, Send, XCircle } from 'lucide-react'
import { api, DEFAULT_INDEX_LINK } from '@/lib/api'
import SaudeSection from './SaudeSection'
import TraducaoSection from './TraducaoSection'

type Job = 'simular' | 'importar' | 'review' | 'download'

function useTimer(running: boolean) {
    const [secs, setSecs] = useState(0)
    const start = useRef(0)
    useEffect(() => {
        if (!running) return
        start.current = Date.now()
        setSecs(0)
        const t = setInterval(() => setSecs(Math.floor((Date.now() - start.current) / 1000)), 1000)
        return () => clearInterval(t)
    }, [running])
    return secs
}

function fmt(secs: number) {
    const m = Math.floor(secs / 60)
    return m ? `${m}min ${secs % 60}s` : `${secs}s`
}

function Banner({ ok, children }: { ok: boolean; children: React.ReactNode }) {
    return (
        <div className={`flex items-start gap-2 text-sm px-3 py-2 rounded-lg border ${ok
            ? 'bg-green-900/30 text-green-300 border-green-800/50'
            : 'bg-red-900/30 text-red-300 border-red-800/50'}`}>
            {ok ? <CheckCircle size={16} className="mt-0.5 shrink-0" /> : <XCircle size={16} className="mt-0.5 shrink-0" />}
            <div className="min-w-0">{children}</div>
        </div>
    )
}

function Stat({ label, value }: { label: string; value: React.ReactNode }) {
    return (
        <div className="bg-background-darker rounded-lg px-3 py-2 border border-gray-800">
            <div className="text-[11px] uppercase tracking-wide text-gray-500">{label}</div>
            <div className="text-lg font-semibold tabular-nums">{value}</div>
        </div>
    )
}

export default function SyncPanel({ onChanged }: { onChanged: () => void }) {
    const [running, setRunning] = useState<Job | null>(null)
    const secs = useTimer(running !== null)

    const [link, setLink] = useState(DEFAULT_INDEX_LINK)
    const [fromId, setFromId] = useState('')
    const [autoStatus, setAutoStatus] = useState('plan_to_read')
    const [importRes, setImportRes] = useState<any>(null)
    const [reviewLimit, setReviewLimit] = useState('')
    const [reviewRes, setReviewRes] = useState<any>(null)
    const [downloadRes, setDownloadRes] = useState<any>(null)

    useEffect(() => {
        try {
            const salvo = localStorage.getItem('painel.indexLink')
            if (salvo) setLink(salvo)
        } catch { /* sem storage: fica o padrão */ }
    }, [])

    const run = async (job: Job, fn: () => Promise<any>, set: (v: any) => void) => {
        if (running) return
        setRunning(job)
        set(null)
        try {
            set(await fn())
        } catch (e: any) {
            set({ success: false, message: e.message })
        } finally {
            setRunning(null)
            onChanged()
        }
    }

    const importar = (dry_run: boolean) => {
        try { localStorage.setItem('painel.indexLink', link) } catch { /* ignora */ }
        const body: Record<string, unknown> = { channel_link: link.trim(), auto_status: autoStatus, dry_run }
        if (fromId.trim() !== '') body.from_message_id = Number(fromId)
        return run(dry_run ? 'simular' : 'importar',
            () => api('/api/telegram/import', { method: 'POST', body }).then(r => ({ ...r, _dry: dry_run })),
            setImportRes)
    }

    const busy = running !== null
    const spin = (job: Job, icon: React.ReactNode) => (running === job ? <Loader2 size={16} className="animate-spin" /> : icon)

    return (
        <div className="space-y-4">
            {busy && (
                <div className="text-sm text-blue-300 bg-blue-950/40 border border-blue-900/60 rounded-lg px-3 py-2 flex items-center gap-2">
                    <Loader2 size={16} className="animate-spin" />
                    Rodando há {fmt(secs)}. Pode demorar (a revisão completa leva ~1h). Fechar a aba não para o servidor.
                </div>
            )}

            {/* ---------- Importar ---------- */}
            <section className="card space-y-3">
                <div>
                    <h2 className="font-semibold text-lg">Importar novos do Telegram</h2>
                    <p className="text-xs text-gray-400">
                        <code>POST /api/telegram/import</code> — lê o tópico índice e cadastra os manhwas que ainda não estão no banco.
                        Posts apagados no painel ficam em <b>Ignorados</b> e não voltam.
                    </p>
                </div>
                <div className="grid gap-3 sm:grid-cols-[1fr_160px_160px]">
                    <label className="text-xs text-gray-400 space-y-1">
                        <span>Tópico índice</span>
                        <input className="input" value={link} onChange={e => setLink(e.target.value)} />
                    </label>
                    <label className="text-xs text-gray-400 space-y-1">
                        <span>A partir do post</span>
                        <input className="input" inputMode="numeric" placeholder="padrão (1741)" value={fromId}
                            onChange={e => setFromId(e.target.value.replace(/\D/g, ''))} />
                    </label>
                    <label className="text-xs text-gray-400 space-y-1">
                        <span>Status dos novos</span>
                        <select className="input" value={autoStatus} onChange={e => setAutoStatus(e.target.value)}>
                            <option value="plan_to_read">Planejo Ler</option>
                            <option value="reading">Lendo</option>
                            <option value="completed">Completo</option>
                        </select>
                    </label>
                </div>
                <div className="flex flex-wrap gap-2">
                    <button className="btn-ghost" disabled={busy || !link.trim()} onClick={() => importar(true)}>
                        {spin('simular', <FlaskConical size={16} />)} Simular (não grava)
                    </button>
                    <button className="btn-primary" disabled={busy || !link.trim()} onClick={() => importar(false)}>
                        {spin('importar', <Send size={16} />)} Importar
                    </button>
                </div>
                {importRes && <ImportResult r={importRes} />}
            </section>

            <SaudeSection onChanged={onChanged} />

            {/* ---------- Revisar ---------- */}
            <section className="card space-y-3">
                <div>
                    <h2 className="font-semibold text-lg">Revisar contagens</h2>
                    <p className="text-xs text-gray-400">
                        <code>POST /api/manhwas/review-all</code> — relê o tópico de cada manhwa com fonte e atualiza total de capítulos e média de reações.
                    </p>
                </div>
                <div className="flex flex-wrap items-end gap-2">
                    <label className="text-xs text-gray-400 space-y-1 w-40">
                        <span>Só os N primeiros</span>
                        <input className="input" inputMode="numeric" placeholder="todos" value={reviewLimit}
                            onChange={e => setReviewLimit(e.target.value.replace(/\D/g, ''))} />
                    </label>
                    <button className="btn-blue" disabled={busy}
                        onClick={() => run('review', () => api(`/api/manhwas/review-all${reviewLimit ? `?limit=${reviewLimit}` : ''}`, { method: 'POST' }), setReviewRes)}>
                        {spin('review', <RefreshCw size={16} />)} Revisar
                    </button>
                </div>
                {reviewRes && <ReviewResult r={reviewRes} />}
            </section>

            {/* ---------- Baixar ---------- */}
            <section className="card space-y-3">
                <div>
                    <h2 className="font-semibold text-lg">Baixar capítulos</h2>
                    <p className="text-xs text-gray-400">
                        <code>POST /api/manhwas/download-all</code> — o mesmo &quot;Sincronizar&quot; do site: baixa os .cbz novos dos manhwas com download ligado e, no fim, dispara a tradução automática da Asura.
                    </p>
                </div>
                <button className="btn-blue" disabled={busy}
                    onClick={() => run('download', () => api('/api/manhwas/download-all', { method: 'POST' }), setDownloadRes)}>
                    {spin('download', <Download size={16} />)} Baixar agora
                </button>
                {downloadRes && <DownloadResult r={downloadRes} />}
            </section>

            <TraducaoSection />
        </div>
    )
}

function ImportResult({ r }: { r: any }) {
    if (!r.success) return <Banner ok={false}>{r.message}</Banner>
    if (!r._dry) return (
        <div className="space-y-3">
            <Banner ok>{r.message}</Banner>
            {r.relinked?.length > 0 && (
                <List title="Tópico morto trocado pelo novo" items={r.relinked.map((x: any) => (
                    <span key={x.id}>#{x.id} {x.title} <span className="text-gray-500 text-xs break-all">{x.de} → {x.para}</span></span>
                ))} />
            )}
        </div>
    )
    const pulados = Object.entries(r.skipped ?? {}).filter(([, n]) => (n as number) > 0)
    return (
        <div className="space-y-3">
            <Banner ok>Simulação: {r.would_import_count} entrariam de {r.total_found} posts lidos. Nada foi gravado.</Banner>
            {pulados.length > 0 && (
                <p className="text-xs text-gray-400">Pulados: {pulados.map(([k, n]) => `${n} por ${k.replace(/_/g, ' ')}`).join(' · ')}</p>
            )}
            {r.would_import?.length > 0 && (
                <List title="Entrariam" items={r.would_import.map((n: any) => (
                    <span key={n.post_id}><span className="text-gray-500 font-mono text-xs mr-2">post {n.post_id}</span>{n.title}{n.corrected && <span className="text-amber-400 text-xs ml-2">(nome corrigido)</span>}</span>
                ))} />
            )}
            {r.possible_duplicates?.length > 0 && (
                <List title="Suspeita de repostagem (confira antes de importar)" tone="amber" items={r.possible_duplicates.map((s: any) => (
                    <span key={s.post_id}>post {s.post_id} “{s.title}” ≈ {s.banco_id ? `banco ${s.banco_id} “${s.banco_title}”` : `post ${s.outro_post_id} “${s.outro_title}”`}</span>
                ))} />
            )}
            {r.would_relink?.length > 0 && (
                <List title="Tópico morto trocado pelo novo (re-vincularia)" items={r.would_relink.map((x: any) => (
                    <span key={x.id}>#{x.id} {x.title} <span className="text-gray-500 text-xs break-all">{x.de} → {x.para}</span></span>
                ))} />
            )}
            {r.missing_from_topic?.length > 0 && (
                <List title="No banco, mas o post sumiu do índice" tone="gray" items={r.missing_from_topic.map((m: any) => (
                    <span key={m.id}>#{m.id} {m.title} <span className="text-gray-500 text-xs">(post {m.post_id})</span></span>
                ))} />
            )}
        </div>
    )
}

function ReviewResult({ r }: { r: any }) {
    const falhas = (r.results ?? []).filter((x: any) => !x.success)
    const mudaram = (r.results ?? []).filter((x: any) => x.success && x.updated)
    return (
        <div className="space-y-3">
            <Banner ok={!!r.success}>{r.message}</Banner>
            {r.total_processed !== undefined && (
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
                    <Stat label="Revisados" value={r.total_processed} />
                    <Stat label="Atualizados" value={r.total_updated} />
                    <Stat label="Erros" value={r.total_errors} />
                    <Stat label="Vazios" value={r.total_empty} />
                    <Stat label="Tempo" value={r.performance ? fmt(Math.round(r.performance.elapsed_seconds)) : '—'} />
                </div>
            )}
            {mudaram.length > 0 && (
                <List title="Atualizados" items={mudaram.map((x: any) => (
                    <span key={x.manhwa_id}>{x.manhwa_title} <span className="text-gray-500 text-xs">caps {x.old_total_chapters ?? '—'} → {x.total_chapters} · reações {x.old_medium_reaction ?? '—'} → {x.medium_reaction}</span></span>
                ))} />
            )}
            {falhas.length > 0 && (
                <List title="Falharam (corrija a fonte na aba Manhwas)" tone="red" items={falhas.map((x: any) => (
                    <span key={x.manhwa_id}>{x.manhwa_title} <span className="text-red-400/80 text-xs">{x.error_type}: {x.error_message}</span></span>
                ))} />
            )}
        </div>
    )
}

function DownloadResult({ r }: { r: any }) {
    const comNovos = (r.results ?? []).filter((x: any) => (x.downloaded ?? 0) > 0 || !x.success)
    return (
        <div className="space-y-3">
            <Banner ok={!!r.success}>{r.message}</Banner>
            {r.manhwas_processed !== undefined && (
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                    <Stat label="Manhwas" value={r.manhwas_processed} />
                    <Stat label="Baixados" value={r.total_downloaded} />
                    <Stat label="Já tinha" value={r.total_skipped} />
                    <Stat label="Erros" value={r.total_errors} />
                </div>
            )}
            {comNovos.length > 0 && (
                <List title="Detalhes" items={comNovos.map((x: any, i: number) => (
                    <span key={x.manhwa_id ?? i} className={x.success ? '' : 'text-red-300'}>
                        {x.manhwa_title} <span className="text-gray-500 text-xs">{x.success ? `+${x.downloaded}` : x.message}</span>
                    </span>
                ))} />
            )}
        </div>
    )
}

function List({ title, items, tone }: { title: string; items: React.ReactNode[]; tone?: 'amber' | 'gray' | 'red' }) {
    const color = tone === 'amber' ? 'text-amber-300' : tone === 'red' ? 'text-red-300' : tone === 'gray' ? 'text-gray-400' : 'text-gray-200'
    return (
        <details open={items.length <= 15} className="bg-background-darker border border-gray-800 rounded-lg">
            <summary className={`cursor-pointer px-3 py-2 text-sm font-medium ${color}`}>{title} ({items.length})</summary>
            <ul className="px-3 pb-2 space-y-1 text-sm max-h-80 overflow-y-auto">
                {items.map((it, i) => <li key={i} className="break-words">{it}</li>)}
            </ul>
        </details>
    )
}
