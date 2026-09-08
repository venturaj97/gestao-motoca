from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class IndicadorDiaSemanaItem(BaseModel):
    dia_semana: str
    total: Decimal
    quantidade: int


class IndicadorCalendarioItem(BaseModel):
    data: date
    total: Decimal
    quantidade: int


class IndicadorPeriodoGanhoItem(BaseModel):
    periodo: str
    total: Decimal
    quantidade: int


class IndicadorCategoriaItem(BaseModel):
    categoria_id: int
    categoria_nome: str
    total: Decimal
    quantidade: int


class IndicadorResumoResposta(BaseModel):
    tipo: str
    data_inicio: Optional[date]
    data_fim: Optional[date]
    moto_usuario_id: Optional[int]

    total_periodo: Decimal
    quantidade_lancamentos: int
    ticket_medio: Decimal
    melhor_dia_semana: Optional[IndicadorDiaSemanaItem]
    pior_dia_semana: Optional[IndicadorDiaSemanaItem]
    resumo_dia_semana: list[IndicadorDiaSemanaItem]
    calendario_periodo: list[IndicadorCalendarioItem]
    ganhos_por_periodo: list[IndicadorPeriodoGanhoItem]
    despesas_por_categoria: list[IndicadorCategoriaItem]
    ganhos_por_categoria: list[IndicadorCategoriaItem] = []
