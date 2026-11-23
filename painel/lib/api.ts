export const API_BASE =
    process.env.NEXT_PUBLIC_API_BASE ??
    (typeof window !== 'undefined' ? `http://${window.location.hostname}:8000` : 'http://localhost:8000')

// Mesmo token do site (NEXT_PUBLIC_API_TOKEN = API_TOKEN do backend). Vazio em dev local.
export const API_TOKEN = process.env.NEXT_PUBLIC_API_TOKEN ?? ''

// Tópico índice do canal: de onde o import traz os manhwas novos.
export const DEFAULT_INDEX_LINK = 'https://t.me/c/2296450302/9'

export function authHeaders(extra?: Record<string, string>): HeadersInit {
    if (!API_TOKEN) return extra ?? {}
    return { ...(extra ?? {}), Authorization: `Bearer ${API_TOKEN}` }
}

/** fetch na API com JSON nos dois sentidos. Lança Error com a mensagem do backend
 *  (`message` dos endpoints de sync ou `detail` do FastAPI). */
export async function api<T = any>(path: string, init: { method?: string; body?: unknown } = {}): Promise<T> {
    let res: Response
    try {
        res = await fetch(`${API_BASE}${path}`, {
            method: init.method ?? 'GET',
            headers: authHeaders(init.body !== undefined ? { 'Content-Type': 'application/json' } : undefined),
            body: init.body !== undefined ? JSON.stringify(init.body) : undefined,
        })
    } catch {
        throw new Error(`Sem conexão com o backend (${API_BASE}). Ele está rodando?`)
    }
    if (res.status === 204) return undefined as T
    const text = await res.text()
    let data: any = null
    try {
        data = text ? JSON.parse(text) : null
    } catch {
        data = { message: text }
    }
    if (!res.ok) {
        const msg = data?.message ?? (typeof data?.detail === 'string' ? data.detail : JSON.stringify(data?.detail))
        throw new Error(msg || `Erro ${res.status}`)
    }
    return data as T
}

/** Capas importadas são caminhos relativos (`/covers/...`), servidos pelo backend. */
export function coverSrc(url?: string | null): string | null {
    if (!url) return null
    if (url.startsWith('/')) return `${API_BASE}${url}${API_TOKEN ? `?token=${encodeURIComponent(API_TOKEN)}` : ''}`
    return url
}

/** Id do post do índice, gravado no nome da capa (mesma regra de `post_id_from_cover` no backend). */
export function postIdFromCover(url?: string | null): number | null {
    const m = /_(\d+)\.jpg$/.exec(url ?? '')
    return m ? Number(m[1]) : null
}

export function isTelegramLink(notes?: string | null): boolean {
    return !!notes && notes.includes('t.me')
}
