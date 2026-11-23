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

export const STATUS_LABEL: Record<Status, string> = {
    reading: 'Lendo',
    completed: 'Completo',
    plan_to_read: 'Planejo Ler',
}
