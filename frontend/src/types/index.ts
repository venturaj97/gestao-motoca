// === AUTH ===
export interface LoginEntrada {
  email: string
  senha: string
}

export interface UsuarioCriar {
  nome: string
  email: string
  senha: string
}

export interface TokenResposta {
  access_token: string
  refresh_token?: string
  token_type: string
}

export interface UsuarioLogadoResposta {
  id: number
  nome: string
  email: string
  email_confirmado: boolean
  plano: 'FREE' | 'PRO'
  plano_expira_em: string | null
}

export interface UsuarioResposta {
  id: number
  nome: string
  email: string
  email_confirmado: boolean
  plano: 'FREE' | 'PRO'
  plano_expira_em: string | null
}

// === ASSINATURA / STRIPE ===
export interface AssinaturaStatusResposta {
  plano: 'FREE' | 'PRO'
  plano_expira_em: string | null
  stripe_subscription_id: string | null
  em_trial: boolean
  dias_trial_restantes: number
  stripe_publishable_key: string
  cancel_at_period_end?: boolean
  gateway?: 'stripe' | 'infinitepay' | string | null
  recorrente?: boolean
}

export interface PrecoPlano {
  price_id: string
  valor: string
}

export interface PrecosAssinaturaResposta {
  mensal: PrecoPlano
  anual: PrecoPlano
  pix_avulso?: PrecoPlano
  stripe_publishable_key: string
  infinitepay_checkout_url?: string
  infinitepay_handle?: string
}


// === MOTO ===
export interface MotoUsuarioResposta {
  id: number
  usuario_id: number
  moto_versao_id: number | null
  marca_manual: string | null
  modelo_manual: string | null
  ano_manual: number | null
  placa: string | null
  origem_dados: string
  km_atual: number
  cor: string | null
  intervalo_troca_oleo_km?: number
  ativa: boolean
}

export interface MotoUsuarioCriar {
  moto_versao_id?: number
  marca_manual?: string
  modelo_manual?: string
  ano_manual?: number
  km_atual: number
  cor?: string
}

export interface MotoUsuarioCriarPorPlaca {
  placa: string
  km_atual: number
  cor?: string
}

export interface MotoUsuarioAtivaAlterar {
  moto_usuario_id: number
  ativa: boolean
}

export interface MotoAtualizarKmEntrada {
  km_atual: number
  trocou_oleo?: boolean
  valor_oleo?: number | string
  oficina?: string
  data_lancamento?: string
}

export interface MotoUsuarioAtualizar {
  km_atual?: number
  cor?: string
  intervalo_troca_oleo_km?: number
  ativa?: boolean
  marca_manual?: string
  modelo_manual?: string
  ano_manual?: number
}

export interface ConsultaPlacaResposta {
  placa_consultada: string
  extra_disponivel: boolean
  fipe_disponivel: boolean
  fipe_melhor_correspondencia?: Record<string, unknown>
  dados: Record<string, unknown>
}

// === CATEGORIA ===
export type TipoLancamento = 'GANHO' | 'DESPESA'
export type PeriodoLancamento = 'DIARIO' | 'SEMANAL' | 'CORRIDA'
export type PeriodoMeta = 'DIARIO' | 'SEMANAL' | 'MENSAL' | 'OBJETIVO'
export type StatusMeta = 'atingida' | 'em_andamento' | 'estourada' | 'atencao' | 'dentro_meta'
export type CategoriaCofre = 'PNEU' | 'SEGURO' | 'IPVA' | 'REVISAO' | 'RESERVA' | 'OUTROS' | null
export type GrupoDespesa = 'GERAL' | 'MANUTENCAO' | 'ABASTECIMENTO' | 'IMPOSTO'

export interface CategoriaResposta {
  id: number
  usuario_id: number | null
  nome: string
  tipo: TipoLancamento
  grupo_despesa: GrupoDespesa | null
  ativo: boolean
}

export interface CategoriaCriar {
  nome: string
  tipo: TipoLancamento
  grupo_despesa?: GrupoDespesa | null
}

export interface CategoriaAtualizar {
  nome?: string
  grupo_despesa?: GrupoDespesa | null
  ativo?: boolean
}

// === LANÇAMENTO ===
export interface LancamentoCriar {
  categoria_id: number
  tipo: TipoLancamento
  valor: number
  descricao?: string
  periodo?: PeriodoLancamento
  minutos_corrida?: number
  km_corrida?: number
  data_lancamento?: string
  moto_usuario_id?: number
}

export interface LancamentoResposta {
  id: number
  usuario_id: number
  categoria_id: number
  categoria_nome: string | null
  moto_usuario_id: number | null
  tipo: TipoLancamento
  valor: string
  descricao: string | null
  dia_semana: string | null
  periodo: PeriodoLancamento | null
  minutos_corrida: number | null
  km_corrida: string | null
  data_lancamento: string
  data_criacao: string
}

export interface LancamentoListaPaginadaResposta {
  itens: LancamentoResposta[]
  total: number
  pagina: number
  limite: number
  total_paginas: number
}

// === ABASTECIMENTO ===
export interface AbastecimentoCriar {
  categoria_id: number
  valor_total: number
  litros: number
  km_atual?: number
  data_abastecimento?: string
  descricao?: string
  posto?: string
  tipo_combustivel?: string
  moto_usuario_id?: number
}

export interface AbastecimentoResposta {
  id: number
  usuario_id: number
  moto_usuario_id: number | null
  lancamento_id: number
  litros: string
  valor_total: string
  valor_litro: string
  km_atual: number | null
  data_abastecimento: string
  data_criacao: string
  posto: string | null
  tipo_combustivel: string | null
}

// === MANUTENÇÃO ===
export interface ManutencaoCriar {
  categoria_id: number
  valor_total: number
  km_atual?: number
  data_manutencao?: string
  descricao?: string
  descricao_servico?: string
  oficina?: string
  tipo_servico?: string
  moto_usuario_id?: number
}

export interface ManutencaoResposta {
  id: number
  usuario_id: number
  moto_usuario_id: number | null
  lancamento_id: number
  valor_total: string
  km_atual: number | null
  data_manutencao: string
  data_criacao: string
  descricao_servico: string | null
  oficina: string | null
  tipo_servico: string | null
}

// === INDICADORES ===
export interface IndicadorDiaSemanaItem {
  dia_semana: string
  total: string
  quantidade: number
}

export interface IndicadorCalendarioItem {
  data: string
  total: string
  quantidade: number
}

export interface IndicadorPeriodoGanhoItem {
  periodo: string
  total: string
  quantidade: number
}

export interface IndicadorCategoriaItem {
  categoria_id: number
  categoria_nome: string
  total: string
  quantidade: number
}

export interface IndicadorResumoResposta {
  tipo: TipoLancamento
  data_inicio: string | null
  data_fim: string | null
  moto_usuario_id: number | null
  total_periodo: string
  quantidade_lancamentos: number
  ticket_medio: string
  melhor_dia_semana: IndicadorDiaSemanaItem | null
  pior_dia_semana: IndicadorDiaSemanaItem | null
  resumo_dia_semana: IndicadorDiaSemanaItem[]
  calendario_periodo: IndicadorCalendarioItem[]
  ganhos_por_periodo: IndicadorPeriodoGanhoItem[]
  despesas_por_categoria: IndicadorCategoriaItem[]
  ganhos_por_categoria?: IndicadorCategoriaItem[]
}

// === META ===
export interface MetaCriar {
  nome: string
  tipo: TipoLancamento
  periodo: PeriodoMeta
  valor_meta: number
  dias_trabalho_semana?: number
  categoria_cofre?: CategoriaCofre
  ativa: boolean
}

export interface MetaAtualizar {
  nome?: string
  tipo?: TipoLancamento
  periodo?: PeriodoMeta
  valor_meta?: number
  dias_trabalho_semana?: number
  categoria_cofre?: CategoriaCofre
  ativa?: boolean
}

export interface MetaResposta {
  id: number
  usuario_id: number
  nome: string
  tipo: TipoLancamento
  periodo: PeriodoMeta
  valor_meta: string
  dias_trabalho_semana: number | null
  categoria_cofre: CategoriaCofre
  ativa: boolean
  data_criacao: string
}

export interface MetaAlertaResposta {
  meta_id: number
  nome: string
  tipo: TipoLancamento
  periodo: PeriodoMeta
  valor_meta: string
  dias_trabalho_semana: number | null
  categoria_cofre: CategoriaCofre
  periodo_inicio: string
  periodo_fim: string
  realizado: string
  valor_restante: string
  meta_diaria_necessaria: string
  dias_trabalho_restantes: number
  progresso_periodo_percentual: string
  percentual_meta: string
  status: StatusMeta
  recomendacao: string
}

// === VISÃO DO MÊS (DASHBOARD) ===
export interface VisaoMesResposta {
  ano: number
  mes: number
  periodo_inicio: string
  periodo_fim: string
  moto_usuario_id: number | null
  ganho: IndicadorResumoResposta
  despesa: IndicadorResumoResposta
  saldo_mes: string
  resumo_executivo: string[]
  metas_ativas: MetaResposta[]
  alertas_mensais: MetaAlertaResposta[]
}

// === HISTÓRICO DE KM ===
export interface MotoHistoricoKmResposta {
  id: number
  moto_usuario_id: number
  km: number
  origem: string
  data_criacao: string
  variacao: number | null
}

export interface MotoHistoricoKmResumo {
  km_atual: number
  km_mes: number
  media_dia: number
  previsao_troca_oleo_km: number | null
  previsao_troca_oleo_dias: number | null
  registros: MotoHistoricoKmResposta[]
}

// === INTELIGÊNCIA ===
export interface ComparativoItem {
  label: string
  valor_atual: string
  valor_anterior: string
  variacao_percentual: number | null
  positivo: boolean
}

export interface ComparativoMensal {
  faturamento: ComparativoItem
  despesas: ComparativoItem
  lucro: ComparativoItem
}

export interface RankingDiaSemana {
  dia_semana: string
  total: string
  quantidade: number
  percentual: number
}

export interface DespesaCategoria {
  categoria_nome: string
  total: string
  quantidade: number
  percentual: number
}

export interface GanhoCategoria {
  categoria_nome: string
  total: string
  quantidade: number
  percentual: number
}

export interface EficienciaCombustivel {
  km_por_litro: number | null
  custo_por_km: number | null
  total_litros: number
  total_gasto_combustivel: string
  km_rodados_combustivel: number
  dados_suficientes: boolean
}

export interface InteligenciaResumo {
  ano: number
  mes: number
  comparativo: ComparativoMensal
  ranking_dias_ganho: RankingDiaSemana[]
  ranking_dias_despesa: RankingDiaSemana[]
  despesas_por_categoria: DespesaCategoria[]
  ganhos_por_categoria: GanhoCategoria[]
  maior_vilao: DespesaCategoria | null
  app_campeao: GanhoCategoria | null
  ticket_medio_despesa: string
  eficiencia_combustivel: EficienciaCombustivel
  insights: string[]
}

// === COFRE ===
export interface CofreCriar {
  nome: string
  categoria: string
  valor_meta: number
  saldo_atual?: number
  porcentagem_autoguarda?: number
  ativa?: boolean
}

export interface CofreAtualizar {
  nome?: string
  categoria?: string
  valor_meta?: number
  saldo_atual?: number
  porcentagem_autoguarda?: number
  ativa?: boolean
}

export interface CofreAporte {
  valor: number
  tipo_operacao: 'DEPOSITO' | 'SAQUE'
}

export interface CofreResposta {
  id: number
  usuario_id: number
  nome: string
  categoria: string
  valor_meta: string
  saldo_atual: string
  porcentagem_autoguarda: string
  ativa: boolean
  valor_restante: string
  percentual_meta: string
  data_criacao: string
}


