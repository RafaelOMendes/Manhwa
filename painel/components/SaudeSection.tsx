'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { AlertTriangle, Bot, CheckCircle, HeartPulse, Loader2, XCircle } from 'lucide-react'
import { api } from '@/lib/api'
import { ANDAMENTO_LABEL, EstadoSaude } from '@/lib/types'

/** "Verificar fontes": dispara POST /api/saude/verificar (segundo plano) e acompanha GET /api/saude/status. */
export default function SaudeSection({ onChanged }: { onChanged: () => void }) {
    const [estado, setEstado] = useState<EstadoSaude | null>(null)
    const [usarIa, setUsarIa] = useState(true)
    const [iaMax, setIaMax] = useState('30')
    const [erro, setErro] = useState<string | null>(null)
    const estavaRodando = useRef(false)

    const atualizar = useCallback(async () => {
        try {
            const e = await api<EstadoSaude>('/api/saude/status')
            setEstado(e)
            if (estavaRodando.current && !e.rodando) onChanged()  // acabou agora: recarrega a lista
            estavaRodando.current = e.rodando
        } catch (e: any) {
            setErro(e.message)
        }
    }, [onChanged])

    useEffect(() => { atualizar() }, [atualizar])
    useEffect(() => {
        if (!estado?.rodando) return
        const t = setInterval(atualizar, 3000)
        return () => clearInterval(t)
    }, [estado?.rodando, atualizar])

    const iniciar = async (soIa = false) => {
        setErro(null)
        try {
            const r = await api<{ estado: EstadoSaude }>('/api/saude/verificar', {
                method: 'POST', body: { usar_ia: usarIa || soIa, ia_max: Number(iaMax || 0), so_ia: soIa },
            })
            estavaRodando.current = true
            setEstado(r.estado)
        } catch (e: any) {
            setErro(e.message)
        }
    }

    const rodando = !!estado?.rodando
    const pct = estado && estado.total ? Math.round((estado.checados / estado.total) * 100) : 0
    const pctIa = estado && estado.ia_total ? Math.round((estado.ia_feitos / estado.ia_total) * 100) : 0

    return (
        <section className="card space-y-3">
            <div>
                <h2 className="font-semibold text-lg flex items-center gap-2"><HeartPulse size={18} className="text-rose-400" /> Verificar fontes</h2>
                <p className="text-xs text-gray-400">
                    <code>POST /api/saude/verificar</code> — checa o tópico de cada manhwa: se ainda existe e quando saiu o último capítulo.
                    Mais de 14 dias parado vira ponto de atenção, e a IA pesquisa na internet se a obra está em hiato, acabou ou foi cancelada,
                    trocando o rótulo. Tópico morto fica em atenção até o import achar um novo. Roda em segundo plano (~30 min para todos).
                </p>
            </div>
            <div className="flex flex-wrap items-end gap-3">
                <label className="flex items-center gap-2 text-sm cursor-pointer">
                    <input type="checkbox" checked={usarIa} onChange={e => setUsarIa(e.target.checked)} className="w-4 h-4" disabled={rodando} />
                    Pesquisar com IA os parados
                </label>
                <label className="text-xs text-gray-400 space-y-1 w-36">
                    <span>Máx. pesquisas por rodada</span>
                    <input className="input" inputMode="numeric" value={iaMax} disabled={!usarIa || rodando}
                        onChange={e => setIaMax(e.target.value.replace(/\D/g, ''))} />
                </label>
                <button className="btn-primary" disabled={rodando} onClick={() => iniciar(false)}>
                    {rodando ? <Loader2 size={16} className="animate-spin" /> : <HeartPulse size={16} />}
                    {rodando ? 'Verificando…' : 'Verificar todos'}
                </button>
                <button className="btn-ghost" disabled={rodando || !Number(iaMax)} onClick={() => iniciar(true)}
                    title="Não recheca o Telegram: usa o status da última verificação e só pesquisa os parados com IA">
                    <Bot size={16} /> Só IA nos parados
                </button>
            </div>
            {erro && <p className="text-sm text-red-400">{erro}</p>}

            {estado && (rodando || estado.terminado_em) && (
                <div className="space-y-2">
                    {!estado.parametros?.so_ia && (
                        <Barra rotulo={`Fontes ${estado.checados}/${estado.total}`} pct={pct} ativa={rodando && estado.fase === 'checando fontes'} />
                    )}
                    {(estado.ia_total > 0 || estado.fase?.includes('IA')) && (
                        <Barra rotulo={`IA ${estado.ia_feitos}/${estado.ia_total}`} pct={pctIa} ativa={rodando && !!estado.fase?.includes('IA')} />
                    )}
                    {rodando && <p className="text-xs text-blue-300">{estado.fase}… pode fechar a aba, o servidor continua.</p>}
                    {!rodando && estado.mensagem && (() => {
                        const falhou = estado.mensagem.startsWith('Falhou')
                        const aviso = !falhou && (!!estado.ia_bloqueio || !!estado.ia_falhas)
                        return (
                            <div className={`flex items-start gap-2 text-sm px-3 py-2 rounded-lg border ${falhou
                                ? 'bg-red-900/30 text-red-300 border-red-800/50'
                                : aviso ? 'bg-amber-900/30 text-amber-200 border-amber-700/50'
                                    : 'bg-green-900/30 text-green-300 border-green-800/50'}`}>
                                {falhou ? <XCircle size={16} className="mt-0.5 shrink-0" />
                                    : aviso ? <AlertTriangle size={16} className="mt-0.5 shrink-0" />
                                        : <CheckCircle size={16} className="mt-0.5 shrink-0" />}
                                <span>{estado.mensagem}</span>
                            </div>
                        )
                    })()}
                    {estado.rotulos_alterados.length > 0 && (
                        <details open className="bg-background-darker border border-gray-800 rounded-lg">
                            <summary className="cursor-pointer px-3 py-2 text-sm font-medium">Rótulos trocados ({estado.rotulos_alterados.length})</summary>
                            <ul className="px-3 pb-2 space-y-1 text-sm max-h-72 overflow-y-auto">
                                {estado.rotulos_alterados.map((r, i) => (
                                    <li key={i}>{r.title} <span className="text-gray-400 text-xs">
                                        {ANDAMENTO_LABEL[r.de] ?? r.de} → <b className="text-gray-200">{ANDAMENTO_LABEL[r.para] ?? r.para}</b> · {r.por}
                                    </span></li>
                                ))}
                            </ul>
                        </details>
                    )}
                    {estado.erros_ia.length > 0 && (
                        <details className="bg-background-darker border border-gray-800 rounded-lg">
                            <summary className="cursor-pointer px-3 py-2 text-sm font-medium text-red-300">Falhas da IA ({estado.erros_ia.length})</summary>
                            <ul className="px-3 pb-2 space-y-1 text-sm max-h-60 overflow-y-auto">
                                {estado.erros_ia.map((e, i) => <li key={i}>{e.title ?? 'geral'} <span className="text-red-400/80 text-xs">{e.erro}</span></li>)}
                            </ul>
                        </details>
                    )}
                </div>
            )}
        </section>
    )
}

function Barra({ rotulo, pct, ativa }: { rotulo: string; pct: number; ativa: boolean }) {
    return (
        <div>
            <div className="flex justify-between text-xs text-gray-400 mb-1"><span>{rotulo}</span><span>{pct}%</span></div>
            <div className="h-2 rounded-full bg-background-darker border border-gray-800 overflow-hidden">
                <div className={`h-full ${ativa ? 'bg-blue-500' : 'bg-green-600'} transition-all`} style={{ width: `${pct}%` }} />
            </div>
        </div>
    )
}
