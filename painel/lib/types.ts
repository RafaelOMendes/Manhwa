export type Status = 'reading' | 'completed' | 'plan_to_read'

export interface Manhwa {
    id: number
    title: string
    cover_url?: string | null
    status: Status
    andamento?: string | null
    current_chapter?: number | null
    total_chapters?: number | null
    rating?: number | null
    notes?: string | null
    download: boolean
    medium_reaction?: number | null
    created_at?: string
    updated_at?: string
    last_read_at?: string | null
}

export interface TopicInfo {
    link: string
    cbz_count: number
    total_mb: number
    first_date: string | null
    last_date: string | null
    first: { name: string; size_mb: number; date: string | null }[]
    last: { name: string; size_mb: number; date: string | null }[]
}

export interface Ignorado {
    post_id: number
    motivo: string
}

export type FonteStatus = 'ok' | 'parado' | 'morto' | 'vazio' | 'sem_fonte' | 'nao_suportada' | 'pendente'

/** Saúde da fonte de um manhwa (GET /api/saude). Sem verificação ainda = só `manhwa_id`, `fonte_status: null` e `atencao`. */
export interface Saude {
    manhwa_id: number
    fonte_status: FonteStatus | null
    fonte_tipo?: string | null
    ultimo_post_at?: string | null
    total_mensagens?: number | null
    checado_at?: string | null
    erro_tipo?: string | null
    erro_msg?: string | null
    ia_situacao?: string | null
    ia_confianca?: string | null
    ia_resumo?: string | null
    ia_fontes?: string[]
    ia_checado_at?: string | null
    /** Motivo do ponto de atenção; null = tudo certo. */
    atencao: string | null
}

export interface EstadoSaude {
    rodando: boolean
    fase: string | null
    iniciado_em: string | null
    terminado_em: string | null
    checados: number
    total: number
    ia_feitos: number
    ia_total: number
    contagem: Record<string, number>
    rotulos_alterados: { id: number; title: string; de: string; para: string; por: string }[]
    erros_ia: { id: number | null; title: string | null; erro: string }[]
    mensagem: string | null
    ia_ok?: number
    ia_falhas?: number
    /** A IA ficou fora do ar na rodada inteira (deslogado, limite de uso). */
    ia_bloqueio?: string | null
    parametros?: { usar_ia: boolean; ia_max: number; so_ia?: boolean } | null
}

export const ANDAMENTO_LABEL: Record<string, string> = {
    andamento: 'Em andamento',
    hiato: 'Hiato',
    finalizado: 'Finalizado',
    cancelado: 'Cancelado',
}

export const FONTE_STATUS_LABEL: Record<string, string> = {
    ok: 'Postando',
    parado: 'Parado',
    morto: 'Tópico morto',
    vazio: 'Tópico vazio',
    sem_fonte: 'Sem fonte',
    nao_suportada: 'Fonte não suportada',
    pendente: 'Não verificado',
}

export const STATUS_LABEL: Record<Status, string> = {
    reading: 'Lendo',
    completed: 'Completo',
    plan_to_read: 'Planejo Ler',
}
