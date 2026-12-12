'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { Languages, Loader2, Zap, Leaf, SlidersHorizontal, RotateCcw, Square } from 'lucide-react'
import { api } from '@/lib/api'

/** Tradução automática Asura → PT-BR (roda no fim do Sincronizar). */
export default function TraducaoSection() {
    const [estado, setEstado] = useState<any>(null)
    const [erro, setErro] = useState<string | null>(null)

    const [motor, setMotor] = useState<{ motor: string; usando: string } | null>(null)
    const [trocando, setTrocando] = useState(false)

    const [retrad, setRetrad] = useState<any>(null)

    const carregar = () => {
        api('/api/traducao/status').then(setEstado).catch(e => setErro(e.message))
        api('/api/traducao/retraduzir').then(setRetrad).catch(() => {})
        api<{ motor: string; usando: string }>('/api/traducao/motor').then(setMotor).catch(() => {})
    }

    const trocarMotor = async (m: 'claude' | 'auto') => {
        setErro(null)
        setTrocando(true)
        try {
            await api('/api/traducao/motor', { method: 'POST', body: { motor: m } })
            carregar()
        } catch (e: any) {
            setErro(e.message)
        } finally {
            setTrocando(false)
        }
    }

    useEffect(() => {
        carregar()
        const t = setInterval(carregar, 5000)
        return () => clearInterval(t)
    }, [])

    const iniciar = async () => {
        setErro(null)
        try {
            await api('/api/traducao/iniciar', { method: 'POST', body: {} })
            carregar()
        } catch (e: any) {
            setErro(e.message)
        }
    }

    const retraduzirTudo = async () => {
        if (!confirm('Retraduzir TODOS os capítulos que vieram da Asura com o sistema atual (suas regras e aprovações da calibração)? Os arquivos atuais serão substituídos. Capítulos que você aprovou na calibração ficam de fora. Leva horas.')) return
        setErro(null)
        try {
            setRetrad(await api('/api/traducao/retraduzir', { method: 'POST', body: {} }))
        } catch (e: any) {
            setErro(e.message)
        }
    }

    const pararRetrad = async () => {
        try {
            setRetrad(await api('/api/traducao/retraduzir/parar', { method: 'POST', body: {} }))
        } catch (e: any) {
            setErro(e.message)
        }
    }

    const rodando = !!estado?.rodando
    return (
        <section className="card space-y-3">
            <div>
                <h2 className="font-semibold text-lg">Tradução automática (Asura)</h2>
                <p className="text-xs text-gray-400">
                    Manhwas com download ligado e sem capítulo novo no Telegram há mais de 30 dias (ou com &quot;forçar Asura&quot;
                    na edição): baixa o capítulo em inglês da Asura, traduz com IA (Gemini grátis por padrão) e diagrama no padrão da Verdinha.
                    O Telegram tem preferência e substitui quando postar.
                </p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
                <button className="btn-blue" disabled={rodando} onClick={iniciar}>
                    {rodando ? <Loader2 size={16} className="animate-spin" /> : <Languages size={16} />} Traduzir agora
                </button>
                {motor?.motor === 'claude' ? (
                    <button className="btn-blue" disabled={trocando} onClick={() => trocarMotor('auto')}
                        title="Volta pro Gemini grátis (cerca de 20 capítulos por dia)">
                        {trocando ? <Loader2 size={16} className="animate-spin" /> : <Leaf size={16} />} Voltar pro Gemini (grátis)
                    </button>
                ) : (
                    <button className="btn-blue" disabled={trocando} onClick={() => trocarMotor('claude')}
                        title="Traduz com o Claude da sua assinatura: termina mais rápido, mas gasta o limite do Claude">
                        {trocando ? <Loader2 size={16} className="animate-spin" /> : <Zap size={16} />} Mandar pro Claude (mais rápido)
                    </button>
                )}
                <Link href="/calibrar" className="btn-ghost" title="Treinar a tradução capítulo por capítulo: OCR, tradução e verificação">
                    <SlidersHorizontal size={16} /> Calibrar tradução
                </Link>
                {retrad?.rodando ? (
                    <button className="btn-ghost" onClick={pararRetrad}><Square size={16} /> Parar retradução</button>
                ) : (
                    <button className="btn-ghost" disabled={rodando} onClick={retraduzirTudo}
                        title="Refaz todos os capítulos traduzidos da Asura com o sistema atual">
                        <RotateCcw size={16} /> Retraduzir tudo
                    </button>
                )}
            </div>
            {retrad && (retrad.rodando || retrad.mensagem) && (
                <p className="text-sm text-blue-300">
                    {retrad.rodando
                        ? <>Retraduzindo <b>{retrad.atual ?? '...'}</b> — {retrad.passo ?? 'começando'} ({retrad.feitos} prontos, faltam {retrad.faltam})</>
                        : retrad.mensagem}
                    {retrad.erros?.length > 0 && <span className="text-red-300"> · {retrad.erros.length} erro(s)</span>}
                </p>
            )}
            {motor && (
                <p className="text-xs text-gray-400">
                    Motor: <b className="text-gray-200">{motor.motor === 'claude' ? 'Claude (gasta o limite da assinatura)' : 'Gemini grátis'}</b>
                    {motor.motor === 'claude' && ' — vale pra fila inteira até você voltar pro Gemini.'}
                </p>
            )}
            {erro && <p className="text-sm text-red-400">{erro}</p>}
            {estado && (estado.rodando || estado.mensagem) && (
                <div className="text-sm space-y-2">
                    {rodando ? (
                        <p className="text-blue-300">
                            {estado.manhwa_atual ? <>Traduzindo <b>{estado.manhwa_atual}</b>{estado.capitulo_atual ? ` cap. ${estado.capitulo_atual}` : ''} — {estado.passo}</> : estado.fase}
                            {' '}({estado.traduzidos.length} prontos de {estado.manhwas} manhwas na fila)
                        </p>
                    ) : (
                        <p className="text-gray-300">{estado.mensagem}</p>
                    )}
                    {estado.bloqueio && <p className="text-amber-400">{estado.bloqueio}</p>}
                    {estado.traduzidos.length > 0 && (
                        <ul className="text-xs text-gray-400 max-h-60 overflow-y-auto space-y-0.5">
                            {estado.traduzidos.map((t: any, i: number) => (
                                <li key={i}>
                                    ✓ {t.title} — {t.arquivo} ({t.falas} falas)
                                    {t.nota_diagramacao != null && (
                                        <span className={t.graves > 0 ? 'text-amber-400' : 'text-emerald-400'}
                                            title="Nota de diagramação: inglês sobrando, fala que não coube, texto fora do balão, centro e tamanho da letra">
                                            {' '}· diagramação {t.nota_diagramacao}{t.graves > 0 ? ` (${t.graves} grave${t.graves > 1 ? 's' : ''})` : ''}
                                        </span>
                                    )}
                                </li>
                            ))}
                        </ul>
                    )}
                    {estado.erros.length > 0 && (
                        <ul className="text-xs text-red-300 space-y-0.5">
                            {estado.erros.map((e: any, i: number) => <li key={i}>{e.title}{e.cap ? ` cap. ${e.cap}` : ''}: {e.erro}</li>)}
                        </ul>
                    )}
                    {estado.pulados.length > 0 && (
                        <p className="text-xs text-gray-500">Sem a obra na Asura: {estado.pulados.map((p: any) => p.title).join(', ')}</p>
                    )}
                </div>
            )}
        </section>
    )
}
