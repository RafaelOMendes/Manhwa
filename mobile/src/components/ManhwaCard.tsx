import React, { useState, useRef, useEffect } from 'react';
import { View, Text, TouchableOpacity, Alert, Modal, ScrollView, Linking, ActivityIndicator, LayoutChangeEvent } from 'react-native';
import { Image } from 'expo-image';
import { Star, Trash2, ExternalLink, Heart, FileText, X, FolderOpen, CheckCircle2, ChevronDown, Download as DownloadIcon } from 'lucide-react-native';
import { Manhwa } from '../types/manhwa';
import { API_BASE } from '../lib/api';
import { openReader } from '../lib/reader-store';
import {
    getLocalChaptersSet,
    removeManhwaLocal,
    forgetManhwaLocal,
    getLocalCoverUri,
    saveManhwaFiles,
    loadManhwaFiles,
    getReadChaptersSet,
    reconcileReadsWithServer,
} from '../lib/cache';
import { drainQueue } from '../lib/sync-queue';

// Rótulo de andamento. `hiato`/`cancelado` vêm da verificação de fontes do painel
// (backend/saude.py); valor desconhecido cai em "Em Curso".
const ANDAMENTO_BADGE: Record<string, { texto: string; cor: string; texto_cor: string }> = {
    andamento: { texto: 'Em Curso', cor: 'bg-teal-600/80', texto_cor: 'text-white' },
    hiato: { texto: 'Hiato', cor: 'bg-amber-500/90', texto_cor: 'text-black' },
    finalizado: { texto: 'Finalizado', cor: 'bg-purple-600/80', texto_cor: 'text-white' },
    cancelado: { texto: 'Cancelado', cor: 'bg-gray-600/80', texto_cor: 'text-white' },
}

interface CbzFile {
    name: string;
    size_mb: number;
    chapter_number: number;
}

interface ManhwaCardProps {
    manhwa: Manhwa;
    onUpdate: () => void;
}

function ManhwaCard({ manhwa, onUpdate }: ManhwaCardProps) {
    const [isDeleting, setIsDeleting] = useState(false);
    const [isTogglingDownload, setIsTogglingDownload] = useState(false);
    const [showFiles, setShowFiles] = useState(false);
    const [files, setFiles] = useState<CbzFile[]>([]);
    const [isLoadingFiles, setIsLoadingFiles] = useState(false);
    const [currentChapter, setCurrentChapter] = useState(manhwa.current_chapter || 0);
    const [showStatusPicker, setShowStatusPicker] = useState(false);
    const [localFiles, setLocalFiles] = useState<Set<string>>(new Set());
    const [readChapters, setReadChapters] = useState<Set<string>>(new Set());
    const [localCoverUri, setLocalCoverUri] = useState<string | null>(null);
    // Total fresco do servidor (`GET /files`), pra o card mostrar o "/ N" na hora
    // em vez de esperar a home recarregar a lista com o valor corrigido.
    const [knownTotal, setKnownTotal] = useState<number | null>(null);
    const displayTotal = manhwa.total_chapters || knownTotal || 0;

    // Re-checa a cover local sempre que o manhwa mudar de identidade (após fetchManhwas / sync)
    useEffect(() => {
        setLocalCoverUri(getLocalCoverUri(manhwa.id));
    }, [manhwa]);

    const filesScrollRef = useRef<ScrollView>(null);
    const itemYsRef = useRef<Record<number, number>>({});
    const hasAutoScrolledRef = useRef(false);

    // Reseta o estado de autoscroll a cada abertura do menu
    useEffect(() => {
        if (showFiles) {
            itemYsRef.current = {};
            hasAutoScrolledRef.current = false;
        }
    }, [showFiles]);

    const handleItemLayout = (index: number) => (e: LayoutChangeEvent) => {
        itemYsRef.current[index] = e.nativeEvent.layout.y;
    };

    // Autoscroll para o primeiro capítulo não-lido (per-chapter, baseado em readChapters)
    useEffect(() => {
        if (!showFiles || isLoadingFiles || hasAutoScrolledRef.current || files.length === 0) return;

        const firstUnreadIdx = files.findIndex(f => !isChapterRead(f));
        // Se não tem unread ou o primeiro unread já é o topo, não precisa rolar
        if (firstUnreadIdx <= 0) return;

        let attempts = 0;
        const tryScroll = () => {
            const y = itemYsRef.current[firstUnreadIdx];
            if (y !== undefined) {
                hasAutoScrolledRef.current = true;
                filesScrollRef.current?.scrollTo({
                    y: Math.max(0, y - 60),
                    animated: true,
                });
            } else if (attempts < 8) {
                attempts++;
                setTimeout(tryScroll, 50);
            }
        };
        const initial = setTimeout(tryScroll, 320);
        return () => clearTimeout(initial);
    }, [showFiles, isLoadingFiles, files.length, readChapters, currentChapter]);

    const hasLink = manhwa.notes && manhwa.notes.startsWith('http');
    // Fonte de capítulos: tópico do Telegram ou obra só da Asura (traduzida automaticamente).
    const hasSyncSource = !!manhwa.notes && (manhwa.notes.includes('t.me') || manhwa.notes.includes('asurascans.com'));

    const handleCardClick = async () => {
        if (manhwa.download && hasSyncSource) {
            setIsLoadingFiles(true);
            setShowFiles(true);

            try {
                // Local sempre roda (independente de rede)
                const [local, readSet] = await Promise.all([
                    getLocalChaptersSet(manhwa.id),
                    getReadChaptersSet(manhwa.id),
                ]);
                setLocalFiles(local);
                setReadChapters(readSet);

                let loadedFiles: { name: string; size_mb: number; chapter_number: number }[] = [];
                let loadedCurrentChapter = 0;
                let fetchedOnline = false;
                let serverTotal: number | null = null;
                // Lista completa do servidor, com o `read` de cada arquivo, pra reconciliar.
                let serverFiles: { name: string; read?: boolean }[] = [];

                try {
                    // Drena leituras offline ANTES de buscar o current_chapter,
                    // pra que o valor do servidor já reflita o que foi lido offline.
                    await drainQueue().catch(() => {});
                    const response = await fetch(`${API_BASE}/api/manhwas/${manhwa.id}/files`);
                    if (!response.ok) throw new Error(`HTTP ${response.status}`);
                    const data = await response.json();
                    // chapter_number = POSIÇÃO na lista ordenada completa (1-based),
                    // que é o que o servidor usa como current_chapter.
                    const fullList = (data.files || []) as { name: string; size_mb: number; read?: boolean }[];
                    loadedFiles = fullList.map((f, i) => ({ name: f.name, size_mb: f.size_mb, chapter_number: i + 1 }));
                    serverFiles = fullList;
                    loadedCurrentChapter = data.current_chapter || 0;
                    // Builds antigas do backend não mandam `total_chapters` —
                    // o tamanho da lista completa é a mesma contagem.
                    serverTotal = typeof data.total_chapters === 'number' ? data.total_chapters : fullList.length;
                    fetchedOnline = true;
                    saveManhwaFiles(manhwa.id, loadedFiles).catch(() => {});
                } catch (error) {
                    console.warn('[fetch] /files falhou, usando cache offline:', error);
                    const saved = await loadManhwaFiles(manhwa.id).catch(() => null);
                    if (saved && saved.length > 0) {
                        // Posição = índice na lista COMPLETA do snapshot (não na lista
                        // filtrada). Assim "Capítulo 311" mantém o #311 offline.
                        const positionByName = new Map(saved.map((f, i) => [f.name, i + 1]));
                        loadedFiles = saved
                            .filter(f => local.has(f.name))
                            .map(f => ({ name: f.name, size_mb: f.size_mb, chapter_number: positionByName.get(f.name) ?? 0 }));
                        loadedCurrentChapter = manhwa.current_chapter || 0;
                    } else {
                        loadedFiles = [...local].sort().map((name, i) => ({
                            name,
                            size_mb: 0,
                            chapter_number: i + 1,
                        }));
                        // Sem snapshot, a numeração acima é só a ordem dos baixados e não
                        // casa com a posição que o current_chapter usa: inferir "lido"
                        // por ela marcaria capítulos errados. Fica só o set local.
                        loadedCurrentChapter = 0;
                    }
                }

                setFiles(loadedFiles);
                setCurrentChapter(loadedCurrentChapter);
                if (fetchedOnline && serverTotal !== null && serverTotal > 0) setKnownTotal(serverTotal);

                // `total_chapters` no banco pode estar `null` (manhwa criado/importado
                // sem esse campo) — é o que faz o card mostrar "Cap: 10" sem o "/ 300".
                // Aqui já sabemos a contagem real do servidor, então ressincroniza em
                // background. Só online (offline a lista é a dos baixados, menor que o
                // total) e só quando difere, pra não gerar PUT a cada abertura.
                if (fetchedOnline && serverTotal !== null && serverTotal > 0 && serverTotal !== manhwa.total_chapters) {
                    // O PUT substitui a linha inteira, então `current_chapter` vai pelo
                    // MAIOR entre o snapshot da home e o valor fresco do servidor (que já
                    // inclui o que a fila offline acabou de drenar) — sincronizar o total
                    // nunca pode regredir progresso de leitura.
                    fetch(`${API_BASE}/api/manhwas/${manhwa.id}`, {
                        method: 'PUT',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            ...manhwa,
                            current_chapter: Math.max(loadedCurrentChapter, manhwa.current_chapter || 0),
                            total_chapters: serverTotal,
                        }),
                    }).catch(() => { });
                }

                // Reconcilia o set de lidos com o servidor (`read` de cada arquivo +
                // current_chapter), mas SÓ quando temos um valor fresco (online).
                // Offline não mexe pra não regredir leituras com um valor defasado.
                if (fetchedOnline && serverFiles.length > 0) {
                    try {
                        await reconcileReadsWithServer(manhwa.id, loadedCurrentChapter, serverFiles);
                        const updated = await getReadChaptersSet(manhwa.id);
                        setReadChapters(updated);
                    } catch (e) {
                        console.warn('[cache] reconcileReadsWithServer:', e);
                    }
                }
            } finally {
                setIsLoadingFiles(false);
            }
            return;
        }

        if (hasLink) {
            Linking.openURL(manhwa.notes!);
        }
    };

    const deleteManhwa = () => {
        Alert.alert(
            "Confirmar",
            `Tem certeza que deseja excluir "${manhwa.title}"?`,
            [
                { text: "Cancelar", style: "cancel" },
                {
                    text: "Excluir",
                    style: "destructive",
                    onPress: async () => {
                        setIsDeleting(true);
                        try {
                            const res = await fetch(`${API_BASE}/api/manhwas/${manhwa.id}`, { method: 'DELETE' });
                            // Excluiu no servidor → apaga o que estava baixado dele.
                            // Antes ficava tudo no aparelho pra sempre (capítulos,
                            // capa, índice), e invisível: a tela de Downloads lista
                            // a partir do servidor, onde o manhwa não existe mais.
                            if (res.ok) {
                                await forgetManhwaLocal(manhwa.id).catch(e =>
                                    console.warn('[cache] forgetManhwaLocal:', e)
                                );
                            }
                            onUpdate();
                        } catch (error) {
                            console.error('Erro ao deletar:', error);
                            setIsDeleting(false);
                        }
                    }
                }
            ]
        );
    };

    const toggleDownload = async () => {
        if (isTogglingDownload) return;
        setIsTogglingDownload(true);
        const wasDownload = manhwa.download;
        try {
            await fetch(`${API_BASE}/api/manhwas/${manhwa.id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ ...manhwa, download: !wasDownload }),
            });
            // Desligando sync → apaga tudo localmente
            if (wasDownload) {
                await removeManhwaLocal(manhwa.id);
                setLocalFiles(new Set());
            }
            onUpdate();
        } catch (error) {
            console.error('Erro ao alterar download:', error);
        } finally {
            setIsTogglingDownload(false);
        }
    };

    const updateStatus = async (newStatus: 'reading' | 'completed' | 'plan_to_read') => {
        try {
            await fetch(`${API_BASE}/api/manhwas/${manhwa.id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ ...manhwa, status: newStatus }),
            });
            setShowStatusPicker(false);
            onUpdate();
        } catch (error) {
            console.error('Erro ao atualizar status:', error);
        }
    };

    const handleChapterRead = (chapterNum: number, filename: string) => {
        // Mantém o currentChapter cumulativo (usado no card "Cap: X/Y" e no servidor).
        // Ler o capítulo N conta 1..N-1 como lidos, igual ao backend e ao
        // markChapterReadLocal — sem esperar a próxima abertura online.
        if (chapterNum > currentChapter) setCurrentChapter(chapterNum);
        setReadChapters(prev => {
            const toAdd = [filename, ...files.filter(f => f.chapter_number > 0 && f.chapter_number < chapterNum).map(f => f.name)];
            if (toAdd.every(name => prev.has(name))) return prev;
            const next = new Set(prev);
            toAdd.forEach(name => next.add(name));
            return next;
        });
    };

    // Lido = set local (já reconciliado com o `read` do servidor quando online)
    // OU posição <= current_chapter. A segunda parte cobre o modo offline: o
    // current_chapter da home já reflete o servidor, e o set local pode não ter
    // passado por uma reconciliação ainda.
    const isChapterRead = (file: CbzFile): boolean => {
        return readChapters.has(file.name) || (file.chapter_number > 0 && file.chapter_number <= currentChapter);
    };

    const getStatusBadge = () => {
        const badges: Record<string, { text: string, bg: string }> = {
            reading: { text: 'Lendo', bg: 'bg-blue-600' },
            completed: { text: 'Completo', bg: 'bg-green-600' },
            plan_to_read: { text: 'Planejo Ler', bg: 'bg-yellow-600' },
        };
        const badge = badges[manhwa.status] || badges.plan_to_read;
        return (
            <View className={`${badge.bg} px-2 py-1 rounded-full`}>
                <Text className="text-[10px] text-white font-medium">{badge.text}</Text>
            </View>
        );
    };

    const getStatusLabel = (status: string) => {
        if (status === 'reading') return 'Lendo';
        if (status === 'completed') return 'Completo';
        return 'Planejo Ler';
    };

    const readCount = files.filter(isChapterRead).length;

    // Prefere a cover local (modo offline funciona); senão, fallback pra remota
    const imageUrl = localCoverUri
        ?? (manhwa.cover_url
            ? (manhwa.cover_url.startsWith('/') ? `${API_BASE}${manhwa.cover_url}` : manhwa.cover_url)
            : null);

    return (
        <>
            <TouchableOpacity
                activeOpacity={0.8}
                onPress={handleCardClick}
                className="bg-[#1f1c1c] rounded-lg overflow-hidden shadow-lg border border-gray-800 mb-4"
            >
                {/* Cover image. `pointerEvents="none"`: a imagem não pode ser o alvo
                    do toque — no RN 0.81 a view tocada no início de um arrasto
                    nunca é destruída, e o expo-image só solta o bitmap ao ser
                    destruído (ver `ReaderCell` no CbzReader). O toque cai no
                    TouchableOpacity do card, que não segura bitmap. */}
                <View pointerEvents="none" className="w-full bg-[#262525] items-center justify-center relative" style={{ aspectRatio: 2 / 3 }}>
                    {imageUrl ? (
                        <Image
                            source={{ uri: imageUrl }}
                            style={{ width: '100%', height: '100%' }}
                            contentFit="cover"
                        />
                    ) : (
                        <View className="w-full h-full items-center justify-center">
                            <FileText size={32} color="#4b5563" />
                        </View>
                    )}
                    {manhwa.download && hasSyncSource ? (
                        <View className="absolute top-2 right-2 bg-blue-600/80 rounded-full p-1.5">
                            <FolderOpen size={12} color="white" />
                        </View>
                    ) : hasLink ? (
                        <View className="absolute top-2 right-2 bg-black/60 rounded-full p-1.5">
                            <ExternalLink size={12} color="rgba(255,255,255,0.8)" />
                        </View>
                    ) : null}
                </View>

                <View className="p-2.5">
                    {/* Title + delete */}
                    <View className="flex-row items-start justify-between mb-1.5 gap-1">
                        <Text className="text-sm font-bold text-white flex-1" numberOfLines={2}>
                            {manhwa.title}
                        </Text>
                        <TouchableOpacity onPress={deleteManhwa} disabled={isDeleting} className="p-1 -mr-1 -mt-0.5">
                            <Trash2 size={14} color="#ef4444" />
                        </TouchableOpacity>
                    </View>

                    {/* Status badge + andamento + ratings */}
                    <View className="flex-row items-center justify-between mb-2 gap-1 flex-wrap">
                        <View className="flex-row items-center gap-1 flex-wrap flex-1">
                            {getStatusBadge()}
                            {manhwa.andamento && (
                                <View className={`px-1.5 py-0.5 rounded-full ${(ANDAMENTO_BADGE[manhwa.andamento] ?? ANDAMENTO_BADGE.andamento).cor}`}>
                                    <Text className={`text-[9px] font-medium ${(ANDAMENTO_BADGE[manhwa.andamento] ?? ANDAMENTO_BADGE.andamento).texto_cor}`}>
                                        {(ANDAMENTO_BADGE[manhwa.andamento] ?? ANDAMENTO_BADGE.andamento).texto}
                                    </Text>
                                </View>
                            )}
                        </View>
                        <View className="flex-row items-center gap-1.5">
                            {manhwa.medium_reaction !== undefined && manhwa.medium_reaction !== null && manhwa.medium_reaction > 0 ? (
                                <View className="flex-row items-center gap-0.5">
                                    <Heart size={12} color="#fb7185" fill="#fb7185" />
                                    <Text className="text-[11px] text-rose-400">{manhwa.medium_reaction}</Text>
                                </View>
                            ) : null}
                            {manhwa.rating ? (
                                <View className="flex-row items-center gap-0.5">
                                    <Star size={12} color="#eab308" fill="#eab308" />
                                    <Text className="text-[11px] text-yellow-500">{manhwa.rating}/5</Text>
                                </View>
                            ) : null}
                        </View>
                    </View>

                    {/* Chapter info */}
                    {manhwa.current_chapter !== undefined && (
                        <Text className="text-[11px] text-gray-400 mb-2">
                            Cap: {manhwa.current_chapter}{displayTotal ? ` / ${displayTotal}` : ''}
                        </Text>
                    )}

                    {/* Sync toggle */}
                    {hasSyncSource && (
                        <TouchableOpacity
                            onPress={toggleDownload}
                            className="flex-row items-center justify-between mb-2 px-2 py-1.5 rounded-md bg-[#262525] border border-gray-800"
                        >
                            <Text className="text-[11px] text-gray-400">Sincronizar</Text>
                            <View className={`w-8 h-4 rounded-full justify-center ${manhwa.download ? 'bg-blue-600' : 'bg-gray-700'}`}>
                                <View
                                    className="w-3 h-3 rounded-full bg-white shadow-sm"
                                    style={{ marginLeft: manhwa.download ? 18 : 2 }}
                                />
                            </View>
                        </TouchableOpacity>
                    )}

                    {/* Status selector */}
                    <TouchableOpacity
                        onPress={() => setShowStatusPicker(true)}
                        className="w-full flex-row items-center justify-between bg-[#262525] px-2.5 py-1.5 rounded-lg border border-gray-800"
                    >
                        <Text className="text-white text-[11px]">{getStatusLabel(manhwa.status)}</Text>
                        <ChevronDown size={12} color="#9ca3af" />
                    </TouchableOpacity>
                </View>
            </TouchableOpacity>

            {/* Status picker modal */}
            <Modal visible={showStatusPicker} transparent={true} animationType="fade" onRequestClose={() => setShowStatusPicker(false)}>
                <TouchableOpacity
                    activeOpacity={1}
                    onPress={() => setShowStatusPicker(false)}
                    className="flex-1 bg-black/60 justify-center p-6"
                >
                    <View className="bg-[#1f1c1c] rounded-xl border border-gray-800 overflow-hidden w-full" onStartShouldSetResponder={() => true}>
                        <View className="p-4 border-b border-gray-800">
                            <Text className="text-white font-bold text-lg text-center">Status</Text>
                        </View>
                        <TouchableOpacity onPress={() => updateStatus('plan_to_read')} className="p-4 border-b border-gray-800/50">
                            <Text className={`text-center ${manhwa.status === 'plan_to_read' ? 'text-yellow-500 font-bold' : 'text-gray-300'}`}>Planejo Ler</Text>
                        </TouchableOpacity>
                        <TouchableOpacity onPress={() => updateStatus('reading')} className="p-4 border-b border-gray-800/50">
                            <Text className={`text-center ${manhwa.status === 'reading' ? 'text-blue-500 font-bold' : 'text-gray-300'}`}>Lendo</Text>
                        </TouchableOpacity>
                        <TouchableOpacity onPress={() => updateStatus('completed')} className="p-4">
                            <Text className={`text-center ${manhwa.status === 'completed' ? 'text-green-500 font-bold' : 'text-gray-300'}`}>Completo</Text>
                        </TouchableOpacity>
                    </View>
                </TouchableOpacity>
            </Modal>

            {/* Files modal */}
            <Modal visible={showFiles} transparent={true} animationType="fade" onRequestClose={() => setShowFiles(false)}>
                <View className="flex-1 bg-black/70 justify-center p-4">
                    <View className="bg-[#1f1c1c] rounded-lg border border-gray-800 max-h-[80%] overflow-hidden flex-1 shadow-2xl">
                        <View className="p-4 border-b border-gray-800 flex-row items-start justify-between gap-4">
                            <View className="flex-row items-start flex-1 gap-2">
                                <FolderOpen size={18} color="#ed4545" style={{ marginTop: 2 }} />
                                <Text className="text-white font-semibold flex-1" numberOfLines={2}>{manhwa.title}</Text>
                            </View>
                            <TouchableOpacity onPress={() => setShowFiles(false)} className="p-1">
                                <X size={20} color="#9ca3af" />
                            </TouchableOpacity>
                        </View>

                        <ScrollView
                            ref={filesScrollRef}
                            className="p-4"
                            contentContainerStyle={{ paddingBottom: 24 }}
                        >
                            {isLoadingFiles ? (
                                <View className="py-8 items-center">
                                    <ActivityIndicator size="small" color="#3b82f6" style={{ marginBottom: 12 }} />
                                    <Text className="text-gray-400">Carregando arquivos...</Text>
                                </View>
                            ) : files.length === 0 ? (
                                <View className="py-8 items-center">
                                    <FileText size={32} color="#6b7280" style={{ marginBottom: 12, opacity: 0.5 }} />
                                    <Text className="text-gray-500 text-center">Nenhum arquivo baixado ainda.</Text>
                                    <Text className="text-xs text-gray-600 text-center mt-1">Clique em "Sincronizar" para baixar os capítulos.</Text>
                                </View>
                            ) : (
                                <View>
                                    <Text className="text-xs text-gray-500 mb-3">
                                        {files.length} capítulo{files.length > 1 ? 's' : ''} baixado{files.length > 1 ? 's' : ''}
                                        {readCount > 0 && (
                                            <Text className="text-green-400"> · {readCount} lido{readCount > 1 ? 's' : ''}</Text>
                                        )}
                                    </Text>
                                    {files.map((file, i) => {
                                        const read = isChapterRead(file);
                                        const chapterNumber = file.chapter_number || i + 1;
                                        return (
                                            <TouchableOpacity
                                                key={i}
                                                activeOpacity={0.75}
                                                onLayout={handleItemLayout(i)}
                                                onPress={() => {
                                                    setShowFiles(false);
                                                    openReader({
                                                        manhwaId: manhwa.id,
                                                        filename: file.name,
                                                        chapterNumber,
                                                        files,
                                                        onChapterRead: handleChapterRead,
                                                        onClose: onUpdate,
                                                    });
                                                }}
                                                style={{
                                                    marginBottom: 8,
                                                    paddingVertical: 11,
                                                    paddingHorizontal: 14,
                                                    flexDirection: 'row',
                                                    alignItems: 'center',
                                                    gap: 10,
                                                    borderRadius: 6,
                                                    borderWidth: 1,
                                                    backgroundColor: read ? '#142119' : '#262525',
                                                    borderColor: read ? '#14532d' : '#1f2937',
                                                }}
                                            >
                                                {read ? (
                                                    <CheckCircle2 size={16} color="#4ade80" />
                                                ) : (
                                                    <FileText size={16} color="#60a5fa" />
                                                )}
                                                <Text
                                                    className={`text-sm flex-1 ${read ? 'text-green-300/80' : 'text-white'}`}
                                                    numberOfLines={1}
                                                >
                                                    <Text className="text-gray-500 font-mono text-xs">#{chapterNumber} </Text>
                                                    {file.name}
                                                </Text>
                                                {read && (
                                                    <Text className="text-[10px] text-green-500 uppercase tracking-wider font-medium">Lido</Text>
                                                )}
                                                {localFiles.has(file.name) && (
                                                    <DownloadIcon size={12} color="#60a5fa" />
                                                )}
                                                <Text className="text-xs text-gray-500">{file.size_mb} MB</Text>
                                            </TouchableOpacity>
                                        );
                                    })}
                                </View>
                            )}
                        </ScrollView>
                    </View>
                </View>
            </Modal>
        </>
    );
}

export default React.memo(ManhwaCard);
