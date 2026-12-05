# -*- coding: utf-8 -*-
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.sql import func
from database import Base
from datetime import datetime


class Manhwa(Base):
    """Modelo SQLAlchemy para a tabela de manhwas"""
    
    __tablename__ = "manhwas"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(255), nullable=False, index=True)
    cover_url = Column(Text, nullable=True)
    status = Column(String(50), nullable=False, default="plan_to_read")
    andamento = Column(String(50), nullable=False, default="andamento")
    current_chapter = Column(Integer, default=0)
    total_chapters = Column(Integer, nullable=True)
    rating = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    download = Column(Boolean, nullable=False, default=False)
    medium_reaction = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<Manhwa(id={self.id}, title='{self.title}', status='{self.status}')>"
    
    def to_dict(self):
        """Converte o modelo para dicionário"""
        return {
            "id": self.id,
            "title": self.title,
            "cover_url": self.cover_url,
            "status": self.status,
            "andamento": self.andamento,
            "current_chapter": self.current_chapter,
            "total_chapters": self.total_chapters,
            "rating": self.rating,
            "notes": self.notes,
            "download": self.download,
            "medium_reaction": self.medium_reaction,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

class ManhwaSaude(Base):
    """Saúde da fonte de um manhwa (uma linha por manhwa), gravada pela
    verificação de fontes (`saude.py`, POST /api/saude/verificar).

    Tabela própria em vez de colunas novas em `manhwas`: o projeto não tem
    migrações e o `create_all` do startup cria tabela nova, mas não altera tabela
    existente."""

    __tablename__ = "manhwa_saude"

    manhwa_id = Column(Integer, primary_key=True, autoincrement=False)
    # tipo de fonte detectado em `notes` (fontes.py): "telegram", ou None
    fonte_tipo = Column(String(30), nullable=True)
    # ok | parado | morto | vazio | sem_fonte | nao_suportada | pendente
    fonte_status = Column(String(20), nullable=False, default="pendente")
    ultimo_post_at = Column(DateTime(timezone=True), nullable=True)
    total_mensagens = Column(Integer, nullable=True)
    checado_at = Column(DateTime(timezone=True), nullable=True)
    # erro da última checagem (temporário ou definitivo); None se leu certo
    erro_tipo = Column(String(30), nullable=True)
    erro_msg = Column(Text, nullable=True)
    # veredito da IA (pesquisa na web): andamento | hiato | finalizado | cancelado | desconhecido
    ia_situacao = Column(String(20), nullable=True)
    ia_confianca = Column(String(10), nullable=True)
    ia_resumo = Column(Text, nullable=True)
    ia_fontes = Column(Text, nullable=True)  # JSON: lista de URLs
    ia_checado_at = Column(DateTime(timezone=True), nullable=True)

    def to_dict(self):
        import json
        iso = lambda d: d.isoformat() if d else None
        try:
            fontes = json.loads(self.ia_fontes) if self.ia_fontes else []
        except ValueError:
            fontes = []
        return {
            "manhwa_id": self.manhwa_id,
            "fonte_tipo": self.fonte_tipo,
            "fonte_status": self.fonte_status,
            "ultimo_post_at": iso(self.ultimo_post_at),
            "total_mensagens": self.total_mensagens,
            "checado_at": iso(self.checado_at),
            "erro_tipo": self.erro_tipo,
            "erro_msg": self.erro_msg,
            "ia_situacao": self.ia_situacao,
            "ia_confianca": self.ia_confianca,
            "ia_resumo": self.ia_resumo,
            "ia_fontes": fontes,
            "ia_checado_at": iso(self.ia_checado_at),
        }


class ChapterProgress(Base):
    """Modelo SQLAlchemy para o progresso de leitura (scroll) de um capítulo"""
    
    __tablename__ = "chapter_progress"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    manhwa_id = Column(Integer, index=True, nullable=False)
    filename = Column(String(255), index=True, nullable=False)
    scroll_position = Column(Integer, default=0, nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class ManhwaTraducao(Base):
    """Tradução automática (Claude) a partir da Asura Scans em inglês.

    Tabela própria (o `create_all` do startup cria tabela nova, mas não altera
    tabela existente)."""

    __tablename__ = "manhwa_traducao"

    manhwa_id = Column(Integer, primary_key=True, autoincrement=False)
    # forçar: só a tradução da Asura (não baixa mais do Telegram)
    forcar_asura = Column(Boolean, nullable=False, default=False)
    # slug da obra na Asura ("" = procurado e não achado; None = nunca procurado)
    asura_slug = Column(String(255), nullable=True)
    slug_checado_at = Column(DateTime(timezone=True), nullable=True)
    ultimo_status = Column(String(30), nullable=True)
    ultimo_msg = Column(Text, nullable=True)
    atualizado_at = Column(DateTime(timezone=True), nullable=True)

    def to_dict(self):
        iso = lambda d: d.isoformat() if d else None
        return {
            "manhwa_id": self.manhwa_id,
            "forcar_asura": bool(self.forcar_asura),
            "asura_slug": self.asura_slug,
            "slug_checado_at": iso(self.slug_checado_at),
            "ultimo_status": self.ultimo_status,
            "ultimo_msg": self.ultimo_msg,
            "atualizado_at": iso(self.atualizado_at),
        }
