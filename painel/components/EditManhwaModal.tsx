'use client'

import { useEffect, useState } from 'react'
import { AlertTriangle, Bot, Loader2, Search, X } from 'lucide-react'
import { api, coverSrc, isTelegramLink } from '@/lib/api'
import { ANDAMENTO_LABEL, FONTE_STATUS_LABEL, Manhwa, Saude, Status, TopicInfo } from '@/lib/types'

interface Props {
    /** null = adicionar um novo */
    manhwa: Manhwa | null
    saude?: Saude
    onClose: () => void
    onSaved: () => void
}

const VAZIO: Partial<Manhwa> = {
    title: '', cover_url: '', status: 'plan_to_read', andamento: 'andamento', notes: '', download: false,
    current_chapter: 0,
}

function data(iso: string | null) {
    return iso ? new Date(iso).toLocaleDateString('pt-BR') : '—'
}

export default function EditManhwaModal({ manhwa, saude, onClose, onSaved }: Props) {
    const [form, setForm] = useState<Partial<Manhwa>>(manhwa ?? VAZIO)
    const [saving, setSaving] = useState(false)
    const [error, setError] = useState<string | null>(null)
    const [topic, setTopic] = useState<TopicInfo | null>(null)
    const [topicErr, setTopicErr] = useState<string | null>(null)
    const [checking, setChecking] = useState(false)
    const [ia, setIa] = useState<Saude | undefined>(saude)
    const [iaRodando, setIaRodando] = useState(false)
    const [iaErro, setIaErro] = useState<string | null>(null)
    const [trad, setTrad] = useState<{ forcar_asura: boolean; asura_slug: string | null; ultimo_msg: string | null } | null>(null)
    const [forcarAsura, setForcarAsura] = useState(false)
    const [slug, setSlug] = useState('')

    useEffect(() => {
        if (!manhwa) return
        api<any[]>('/api/traducao').then(linhas => {
            const t = linhas.find(l => l.manhwa_id === manhwa.id)
            if (t) {
                setTrad(t)
                setForcarAsura(!!t.forcar_asura)
                setSlug(t.asura_slug ?? '')
            }
        }).catch(() => { /* sem a rota: segue sem a seção preenchida */ })
    }, [manhwa])

    const pesquisarIa = async () => {
        if (!manhwa) return
        setIaRodando(true)
        setIaErro(null)
        try {
            const r = await api<{ veredito: any; rotulo_novo: string | null }>(`/api/saude/${manhwa.id}/ia`, { method: 'POST' })
            setIa(atual => ({
                ...(atual ?? { manhwa_id: manhwa.id, fonte_status: null, atencao: null }),
                ia_situacao: r.veredito.situacao, ia_confianca: r.veredito.confianca, ia_resumo: r.veredito.resumo,
                ia_fontes: r.veredito.fontes, ia_checado_at: new Date().toISOString(),
            }))
            // O servidor já trocou o rótulo: o formulário acompanha, senão o Salvar desfaria.
            if (r.rotulo_novo) setForm(f => ({ ...f, andamento: r.rotulo_novo }))
            onSaved()
        } catch (e: any) {
            setIaErro(e.message)
        } finally {
            setIaRodando(false)
        }
    }

    const set = <K extends keyof Manhwa>(k: K, v: Manhwa[K]) => setForm(f => ({ ...f, [k]: v }))
    const fonteMudou = (manhwa?.notes ?? '') !== (form.notes ?? '')

    const verificar = async () => {
        setChecking(true)
        setTopic(null)
        setTopicErr(null)
        try {
            setTopic(await api<TopicInfo>(`/api/telegram/topic-info?link=${encodeURIComponent((form.notes ?? '').trim())}&sample=3`))
        } catch (e: any) {
            setTopicErr(e.message)
        } finally {
            setChecking(false)
        }
    }

    const salvar = async (e: React.FormEvent) => {
        e.preventDefault()
        setSaving(true)
        setError(null)
        try {
            const editado = {
                title: (form.title ?? '').trim(),
                cover_url: form.cover_url || null,
                status: form.status,
                andamento: form.andamento,
                notes: (form.notes ?? '').trim() || null,
                download: !!form.download,
            }
            if (manhwa) {
                // O PUT substitui a linha inteira: parte do estado FRESCO do servidor
                // (o capítulo atual pode ter andado no app desde que a lista carregou)
                // e troca só o que se edita aqui.
                const atual = await api<Manhwa>(`/api/manhwas/${manhwa.id}`)
                await api(`/api/manhwas/${manhwa.id}`, { method: 'PUT', body: { ...atual, ...editado } })
                const slugMudou = slug.trim() !== (trad?.asura_slug ?? '')
                if (forcarAsura !== !!trad?.forcar_asura || slugMudou) {
                    await api(`/api/traducao/${manhwa.id}`, {
                        method: 'PUT',
                        body: { forcar_asura: forcarAsura, ...(slugMudou ? { asura_slug: slug.trim() } : {}) },
                    })
                }
            } else {
                await api('/api/manhwas', { method: 'POST', body: { ...editado, current_chapter: 0 } })
            }
            onSaved()
            onClose()
        } catch (e: any) {
            setError(e.message)
            setSaving(false)
        }
    }

    const capa = coverSrc(form.cover_url)

    return (
        <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-3" onClick={onClose}>
            <form onSubmit={salvar} onClick={e => e.stopPropagation()}
                className="bg-background-darker border border-gray-800 rounded-xl w-full max-w-2xl max-h-[92vh] overflow-y-auto">
                <div className="sticky top-0 bg-background-darker border-b border-gray-800 px-4 py-3 flex items-center justify-between">
                    <h2 className="font-semibold text-lg">{manhwa ? `Editar #${manhwa.id}` : 'Adicionar manhwa'}</h2>
                    <button type="button" onClick={onClose} className="text-gray-400 hover:text-white"><X size={20} /></button>
                </div>

                <div className="p-4 space-y-4">
                    <div className="flex gap-4">
                        {capa && <img src={capa} alt="" className="w-20 h-28 object-cover rounded-md border border-gray-800 shrink-0" />}
                        <label className="flex-1 text-xs text-gray-400 space-y-1">
                            <span>Nome</span>
                            <input className="input" required value={form.title ?? ''} onChange={e => set('title', e.target.value)} />
                            {manhwa && form.title !== manhwa.title && (
                                <span className="block text-amber-400/90">A pasta dos .cbz é renomeada junto.</span>
                            )}
                        </label>
                    </div>

                    <div className="space-y-1">
                        <span className="text-xs text-gray-400">Fonte (tópico de capítulos no Telegram)</span>
                        <div className="flex gap-2">
                            <input className="input" placeholder="https://t.me/c/…/…" value={form.notes ?? ''}
                                onChange={e => { set('notes', e.target.value); setTopic(null); setTopicErr(null) }} />
                            <button type="button" className="btn-ghost shrink-0" disabled={checking || !isTelegramLink(form.notes)} onClick={verificar}>
                                {checking ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />} Verificar
                            </button>
                        </div>
                        {fonteMudou && !topic && !topicErr && isTelegramLink(form.notes) && (
                            <p className="text-xs text-amber-400/90">Fonte nova: clique em Verificar para conferir o tópico antes de salvar.</p>
                        )}
                        {topicErr && <p className="text-xs text-red-400">{topicErr}</p>}
                        {topic && (
                            <div className="text-xs bg-background-dark border border-gray-800 rounded-lg p-3 space-y-1">
                                <p className={topic.cbz_count ? 'text-green-300' : 'text-amber-300'}>
                                    {topic.cbz_count} .cbz · {topic.total_mb} MB · de {data(topic.first_date)} até {data(topic.last_date)}
                                    {manhwa?.total_chapters ? <span className="text-gray-400"> (banco: {manhwa.total_chapters})</span> : null}
                                </p>
                                {[...topic.first, ...topic.last].map((a, i) => (
                                    <p key={i} className="text-gray-400 truncate">{a.name} <span className="text-gray-600">{a.size_mb} MB · {data(a.date)}</span></p>
                                ))}
                            </div>
                        )}
                    </div>

                    {manhwa && (
                        <div className="text-xs bg-background-dark border border-gray-800 rounded-lg p-3 space-y-2">
                            <div className="flex flex-wrap items-center justify-between gap-2">
                                <span className="font-medium text-gray-200">Saúde da fonte</span>
                                <button type="button" className="btn-ghost !py-1" disabled={iaRodando} onClick={pesquisarIa}>
                                    {iaRodando ? <Loader2 size={14} className="animate-spin" /> : <Bot size={14} />}
                                    {iaRodando ? 'Pesquisando (~1 min)…' : 'Pesquisar com IA agora'}
                                </button>
                            </div>
                            {ia?.atencao && (
                                <p className="text-amber-400 flex items-start gap-1.5"><AlertTriangle size={13} className="mt-0.5 shrink-0" />{ia.atencao}</p>
                            )}
                            {ia?.fonte_status ? (
                                <p className="text-gray-400">
                                    {ia.fonte_tipo === 'telegram' ? 'Telegram' : ia.fonte_tipo ?? 'Tipo de fonte não suportado ainda'}
                                    {' · '}{FONTE_STATUS_LABEL[ia.fonte_status] ?? ia.fonte_status}
                                    {ia.ultimo_post_at && <> · último capítulo em {data(ia.ultimo_post_at)}</>}
                                    {ia.checado_at && <> · checado em {data(ia.checado_at)}</>}
                                    {ia.erro_msg && <span className="block text-gray-500">{ia.erro_msg}</span>}
                                </p>
                            ) : (
                                <p className="text-gray-500">Ainda não verificado — use &quot;Verificar fontes&quot; na aba Sincronizar.</p>
                            )}
                            {ia?.ia_situacao && (
                                <div className="text-gray-300 space-y-1">
                                    <p>
                                        IA: <b>{ANDAMENTO_LABEL[ia.ia_situacao] ?? 'Não soube dizer'}</b>
                                        <span className="text-gray-500"> · confiança {ia.ia_confianca}{ia.ia_checado_at && ` · ${data(ia.ia_checado_at)}`}</span>
                                    </p>
                                    {ia.ia_resumo && <p className="text-gray-400">{ia.ia_resumo}</p>}
                                    {!!ia.ia_fontes?.length && (
                                        <p className="flex flex-wrap gap-x-2">
                                            {ia.ia_fontes.map(u => (
                                                <a key={u} href={u} target="_blank" rel="noreferrer" className="text-blue-400 hover:underline truncate max-w-[16rem]">
                                                    {u.replace(/^https?:\/\/(www\.)?/, '')}
                                                </a>
                                            ))}
                                        </p>
                                    )}
                                </div>
                            )}
                            {iaErro && <p className="text-red-400">{iaErro}</p>}
                        </div>
                    )}

                    {manhwa && (
                        <div className="text-xs bg-background-dark border border-gray-800 rounded-lg p-3 space-y-2">
                            <span className="font-medium text-gray-200">Tradução automática (Asura → PT-BR, com o Claude)</span>
                            <p className="text-gray-500">
                                Roda depois do Sincronizar quando o Telegram fica mais de 30 dias sem capítulo novo. Se o Telegram
                                postar o mesmo capítulo depois, o dele substitui o traduzido.
                            </p>
                            <label className="flex items-center gap-2 text-gray-300">
                                <input type="checkbox" className="w-4 h-4" checked={forcarAsura} onChange={e => setForcarAsura(e.target.checked)} />
                                <span>Forçar: fonte só a tradução da Asura (não baixa mais do Telegram)</span>
                            </label>
                            <label className="block text-gray-400 space-y-1">
                                <span>Obra na Asura (slug ou link; vazio = procura sozinho)</span>
                                <input className="input" placeholder="https://asurascans.com/comics/…" value={slug} onChange={e => setSlug(e.target.value)} />
                            </label>
                            {trad?.ultimo_msg && <p className="text-gray-400">Última rodada: {trad.ultimo_msg}</p>}
                        </div>
                    )}

                    <label className="block text-xs text-gray-400 space-y-1">
                        <span>URL da capa</span>
                        <input className="input" value={form.cover_url ?? ''} onChange={e => set('cover_url', e.target.value)} />
                    </label>

                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                        <label className="text-xs text-gray-400 space-y-1">
                            <span>Andamento</span>
                            <select className="input" value={form.andamento ?? 'andamento'} onChange={e => set('andamento', e.target.value)}>
                                <option value="andamento">Em andamento</option>
                                <option value="hiato">Hiato</option>
                                <option value="finalizado">Finalizado</option>
                                <option value="cancelado">Cancelado</option>
                            </select>
                        </label>
                        <label className="text-xs text-gray-400 space-y-1">
                            <span>Status de leitura</span>
                            <select className="input" value={form.status} onChange={e => set('status', e.target.value as Status)}>
                                <option value="plan_to_read">Planejo Ler</option>
                                <option value="reading">Lendo</option>
                                <option value="completed">Completo</option>
                            </select>
                        </label>
                        <label className="text-xs text-gray-400 flex items-center gap-2 sm:pt-5">
                            <input type="checkbox" checked={!!form.download} onChange={e => set('download', e.target.checked)} className="w-4 h-4" />
                            <span>Baixar capítulos (sync)</span>
                        </label>
                    </div>

                    {error && <p className="text-sm text-red-400">{error}</p>}
                </div>

                <div className="sticky bottom-0 bg-background-darker border-t border-gray-800 px-4 py-3 flex justify-end gap-2">
                    <button type="button" className="btn-ghost" onClick={onClose}>Cancelar</button>
                    <button type="submit" className="btn-primary" disabled={saving}>
                        {saving && <Loader2 size={16} className="animate-spin" />} Salvar
                    </button>
                </div>
            </form>
        </div>
    )
}
