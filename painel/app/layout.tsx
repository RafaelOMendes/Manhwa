import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
    title: 'Painel · Manhwa Tracker',
    description: 'Sincronização e gestão do acervo de manhwas',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
    return (
        <html lang="pt-BR">
            <body>{children}</body>
        </html>
    )
}
