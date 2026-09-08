<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { listarLancamentos, excluirLancamentosLote } from '@/api/lancamentos'
import { obterHistoricoKm, excluirHistoricoKm, registrarHistoricoKm } from '@/api/motos'
import { obterInteligenciaResumo } from '@/api/inteligencia'
import { useMotoStore } from '@/stores/moto'
import { useAuthStore } from '@/stores/auth'
import OverlayAssinaturaPro from '@/components/OverlayAssinaturaPro.vue'
import type {
  LancamentoResposta, TipoLancamento,
  MotoHistoricoKmResumo,
  InteligenciaResumo,
} from '@/types'
import AppDateInput from '@/components/AppDateInput.vue'
import EditarLancamentoModal from '@/components/EditarLancamentoModal.vue'
import AppLayout from '@/components/AppLayout.vue'
import { exportarExtratoPdf } from '@/utils/extrato_pdf'
import { exportarExtratoCsv } from '@/utils/extrato_csv'

const router   = useRouter()
const motoStore = useMotoStore()
const authStore = useAuthStore()

// ── 2 Abas Táticas: Transações vs Relatórios ─────────────────────
type AbaId = 'transacoes' | 'relatorios'
const abaAtiva = ref<AbaId>('transacoes')
const abas: { id: AbaId; label: string; icon: string }[] = [
  { id: 'transacoes', label: 'TRANSAÇÕES', icon: 'receipt_long' },
  { id: 'relatorios', label: 'RELATÓRIOS', icon: 'insights' },
]

// ── Estado Transações ───────────────────────────────────────────
const lancamentos  = ref<LancamentoResposta[]>([])
const carregando   = ref(false)
const erro         = ref('')
const filtroTipo   = ref<TipoLancamento | 'TODOS'>('TODOS')
const dataInicio   = ref('')
const dataFim      = ref('')
const paginaAtual  = ref(1)
const totalRegistros = ref(0)
const totalPaginas = ref(1)
const mostrarFiltros = ref(false)
const filtroCategoriaNome = ref('')
const filtroBusca = ref('')
const filtroValorMin = ref('')
const filtroValorMax = ref('')
type ModoPeriodo = 'HOJE' | 'SEMANA' | 'MES' | 'PERSONALIZADO'
const modoPeriodo = ref<ModoPeriodo>('HOJE')

// ── Estado Seleção & Edição ─────────────────────────────────────
const modoSelecao = ref(false)
const idsSelecionados = ref<number[]>([])
const executandoExclusaoLote = ref(false)

const modalEdicaoVisivel = ref(false)
const lancamentoParaEditar = ref<LancamentoResposta | null>(null)

// ── Estado Relatórios (KM + Inteligência) ───────────────────────
const historicoKm = ref<MotoHistoricoKmResumo | null>(null)
const inteligencia = ref<InteligenciaResumo | null>(null)
const carregandoRelatorios = ref(false)

type SubAbaRelatorio = 'visao_geral' | 'ganhos_apps' | 'despesas' | 'moto_km'
const subAbaRelatorio = ref<SubAbaRelatorio>('visao_geral')
const subAbasRelatorio = [
  { id: 'visao_geral', label: 'Geral', icon: 'dashboard' },
  { id: 'ganhos_apps', label: 'Ganhos', icon: 'payments' },
  { id: 'despesas', label: 'Despesas', icon: 'trending_down' },
  { id: 'moto_km', label: 'Moto & KM', icon: 'two_wheeler' },
] as const

const hojeRelatorio = new Date()
const anoRelatorio = ref(hojeRelatorio.getFullYear())
const mesRelatorio = ref(hojeRelatorio.getMonth() + 1)

const nomesMesesFull = [
  'Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
  'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'
]

function extrairAnoMesDaDataInicio(): { ano: number; mes: number } {
  if (dataInicio.value && dataInicio.value.includes('-')) {
    const [y, m] = dataInicio.value.split('-').map(Number)
    if (y && m >= 1 && m <= 12) {
      return { ano: y, mes: m }
    }
  }
  const now = new Date()
  return { ano: now.getFullYear(), mes: now.getMonth() + 1 }
}

function sincronizarAnoMesRelatorio() {
  const { ano, mes } = extrairAnoMesDaDataInicio()
  anoRelatorio.value = ano
  mesRelatorio.value = mes
}

function mesAnteriorRelatorio() {
  if (mesRelatorio.value === 1) {
    mesRelatorio.value = 12
    anoRelatorio.value--
  } else {
    mesRelatorio.value--
  }
  carregarRelatorios()
}

function proximoMesRelatorio() {
  if (mesRelatorio.value === 12) {
    mesRelatorio.value = 1
    anoRelatorio.value++
  } else {
    mesRelatorio.value++
  }
  carregarRelatorios()
}

type AbaGrafico = 'nenhum' | 'rodagem' | 'comparativo' | 'extrato'
const abaGraficoAtiva = ref<AbaGrafico>('rodagem')
const paginaKmAtual = ref(1)
const ITENS_POR_PAGINA_KM = 5

function selecionarAbaGrafico(aba: AbaGrafico) {
  abaGraficoAtiva.value = aba
}

// ── Computed ────────────────────────────────────────────────────
const percentualLucroRetido = computed(() => {
  if (!inteligencia.value) return 0
  const fat = parseFloat(inteligencia.value.comparativo.faturamento.valor_atual)
  const luc = parseFloat(inteligencia.value.comparativo.lucro.valor_atual)
  if (!fat || fat <= 0) return 0
  return Math.max(0, Math.min(100, Math.round((luc / fat) * 100)))
})

const percentualDespesasRetidas = computed(() => {
  if (!inteligencia.value) return 0
  const fat = parseFloat(inteligencia.value.comparativo.faturamento.valor_atual)
  const desp = parseFloat(inteligencia.value.comparativo.despesas.valor_atual)
  if (!fat || fat <= 0) return 0
  return Math.max(0, Math.min(100, Math.round((desp / fat) * 100)))
})

const totalPaginasKm = computed(() => {
  if (!historicoKm.value || !historicoKm.value.registros.length) return 1
  return Math.ceil(historicoKm.value.registros.length / ITENS_POR_PAGINA_KM)
})

const registrosKmPaginados = computed(() => {
  if (!historicoKm.value) return []
  const inicio = (paginaKmAtual.value - 1) * ITENS_POR_PAGINA_KM
  return historicoKm.value.registros.slice(inicio, inicio + ITENS_POR_PAGINA_KM)
})

const diasSemanaOrdem = ['SEGUNDA', 'TERCA', 'QUARTA', 'QUINTA', 'SEXTA', 'SABADO', 'DOMINGO']

const comparativoGanhosDespesasDias = computed(() => {
  if (!inteligencia.value) return []
  const mapaGanhos = new Map(inteligencia.value.ranking_dias_ganho.map(g => [g.dia_semana, parseFloat(g.total)]))
  const mapaDespesas = new Map(inteligencia.value.ranking_dias_despesa.map(d => [d.dia_semana, parseFloat(d.total)]))

  return diasSemanaOrdem.map(ds => {
    const ganho = mapaGanhos.get(ds) || 0
    const despesa = mapaDespesas.get(ds) || 0
    return {
      dia_semana: ds,
      label: formatarDiaSemana(ds),
      ganho,
      despesa,
      lucro: ganho - despesa
    }
  })
})

const maxValorComparativo = computed(() => {
  if (!comparativoGanhosDespesasDias.value.length) return 1
  const maxG = Math.max(...comparativoGanhosDespesasDias.value.map(d => d.ganho))
  const maxD = Math.max(...comparativoGanhosDespesasDias.value.map(d => d.despesa))
  return Math.max(maxG, maxD, 1)
})

// ── Gráfico de Pizza SVG de Despesas ──────────────────────────────
const despesasParaPizza = computed(() => {
  if (!inteligencia.value || !inteligencia.value.despesas_por_categoria.length) return []
  const cores = ['#ef4444', '#f97316', '#eab308', '#8b5cf6', '#ec4899', '#06b6d4', '#10b981']
  const C = 157.08 // 2 * Math.PI * 25 (raio = 25)
  let acumulado = 0

  return inteligencia.value.despesas_por_categoria.map((cat, idx) => {
    const pct = cat.percentual
    const dashLen = (pct / 100) * C
    const dashArray = `${dashLen} ${C - dashLen}`
    const dashOffset = -acumulado
    acumulado += dashLen

    return {
      ...cat,
      valor: parseFloat(cat.total),
      cor: cores[idx % cores.length],
      dashArray,
      dashOffset
    }
  })
})

// ── Gráfico de Pizza SVG de Ganhos por Aplicativo ────────────────
function obterCorApp(nome: string, idx: number): string {
  const n = (nome || '').toLowerCase().trim()
  if (n.includes('ifood')) return '#ea1d2c'
  if (n.includes('99')) return '#f59e0b'
  if (n.includes('uber')) return '#10b981'
  if (n.includes('rappi')) return '#ff5436'
  if (n.includes('zé') || n.includes('ze')) return '#eab308'
  if (n.includes('particular')) return '#8b5cf6'
  if (n.includes('passageiro')) return '#06b6d4'
  const fallback = ['#10b981', '#06b6d4', '#8b5cf6', '#f59e0b', '#ec4899', '#3b82f6', '#14b8a6', '#f97316']
  return fallback[idx % fallback.length]
}

const ganhosParaPizza = computed(() => {
  if (!inteligencia.value || !inteligencia.value.ganhos_por_categoria?.length) return []
  const C = 157.08 // 2 * Math.PI * 25 (raio = 25)
  let acumulado = 0

  return inteligencia.value.ganhos_por_categoria.map((cat, idx) => {
    const pct = cat.percentual
    const dashLen = (pct / 100) * C
    const dashArray = `${dashLen} ${C - dashLen}`
    const dashOffset = -acumulado
    acumulado += dashLen

    return {
      ...cat,
      valor: parseFloat(cat.total),
      cor: obterCorApp(cat.categoria_nome, idx),
      dashArray,
      dashOffset
    }
  })
})

const lancamentosFiltrados = computed(() => lancamentos.value)

const tipoFiltroApi = computed(() =>
  filtroTipo.value === 'TODOS' ? undefined : filtroTipo.value
)


const faixaPeriodo = computed(() => {
  if (!dataInicio.value || !dataFim.value) return ''
  const inicio = formatarIsoParaBr(dataInicio.value)
  const fim = formatarIsoParaBr(dataFim.value)
  return inicio === fim ? inicio : `${inicio} até ${fim}`
})

const filtrosAtivos = computed(() => {
  const chips: Array<{ chave: 'categoria' | 'busca' | 'min' | 'max'; texto: string }> = []
  if (filtroCategoriaNome.value.trim()) {
    chips.push({ chave: 'categoria', texto: `Categoria: ${filtroCategoriaNome.value.trim()}` })
  }
  if (filtroBusca.value.trim()) {
    chips.push({ chave: 'busca', texto: `Busca: "${filtroBusca.value.trim()}"` })
  }
  if (filtroValorMin.value.trim()) {
    chips.push({ chave: 'min', texto: `Min: R$ ${filtroValorMin.value.trim()}` })
  }
  if (filtroValorMax.value.trim()) {
    chips.push({ chave: 'max', texto: `Max: R$ ${filtroValorMax.value.trim()}` })
  }
  return chips
})

const motoAtiva = computed(() => motoStore.motoAtiva)

const registrosParaGrafico = computed(() => {
  if (!historicoKm.value || !historicoKm.value.registros.length) return []
  const ordenados = historicoKm.value.registros.slice().reverse()
  if (ordenados.length <= 15) return ordenados

  const passo = (ordenados.length - 1) / 14
  const pontos = []
  for (let i = 0; i < 15; i++) {
    const idx = Math.round(i * passo)
    if (ordenados[idx]) pontos.push(ordenados[idx])
  }
  return pontos
})

const pontosGraficoKm = computed(() => {
  const arr = registrosParaGrafico.value
  if (arr.length < 2) return { polygon: '', polyline: '', circles: [] }
  const kms = arr.map(a => a.km)
  const minKm = Math.min(...kms)
  const maxKm = Math.max(...kms)
  const range = maxKm - minKm || 1
  const len = Math.max(arr.length - 1, 1)

  const pts = arr.map((r, idx) => {
    const x = 35 + (idx / len) * 270
    const y = 100 - ((r.km - minKm) / range) * 80
    return {
      id: r.id,
      x,
      y,
      km: r.km,
      data_formatada: formatarDataCriacao(r.data_criacao),
      variacao: r.variacao,
    }
  })

  const polyline = pts.map(p => `${p.x},${p.y}`).join(' ')
  const polygon = `35,100 ${polyline} 305,100`

  return { polygon, polyline, circles: pts }
})

function paraNumeroFiltro(valor: string): number | undefined {
  const txt = valor.trim()
  if (!txt) return undefined
  const n = Number(txt.replace(',', '.'))
  if (Number.isNaN(n) || n < 0) return undefined
  return n
}

// ── Carregar Transações ─────────────────────────────────────────
async function carregarTransacoes(pagina = paginaAtual.value) {
  carregando.value = true
  erro.value = ''
  try {
    const resposta = await listarLancamentos({
      tipo: tipoFiltroApi.value,
      data_inicio: dataInicio.value || undefined,
      data_fim: dataFim.value || undefined,
      categoria_nome: filtroCategoriaNome.value.trim() || undefined,
      busca: filtroBusca.value.trim() || undefined,
      valor_min: paraNumeroFiltro(filtroValorMin.value),
      valor_max: paraNumeroFiltro(filtroValorMax.value),
      pagina,
      limite: 10,
    })
    lancamentos.value = resposta.itens
    totalRegistros.value = resposta.total
    paginaAtual.value = resposta.pagina
    totalPaginas.value = resposta.total_paginas
  } catch {
    erro.value = 'Erro ao carregar histórico.'
  } finally {
    carregando.value = false
  }
}

// ── Carregar Relatórios ─────────────────────────────────────────
async function carregarRelatorios() {
  carregandoRelatorios.value = true
  try {
    const promessas: [Promise<InteligenciaResumo>, Promise<MotoHistoricoKmResumo | null>] = [
      obterInteligenciaResumo(anoRelatorio.value, mesRelatorio.value),
      motoAtiva.value ? obterHistoricoKm(motoAtiva.value.id, anoRelatorio.value, mesRelatorio.value) : Promise.resolve(null),
    ]
    const [intelRes, kmRes] = await Promise.all(promessas)
    inteligencia.value = intelRes
    historicoKm.value = kmRes
  } catch {
    /* falha silenciosa se houver erro ao carregar relatórios */
  } finally {
    carregandoRelatorios.value = false
  }
}

async function removerRegistroKm(id: number) {
  try {
    await excluirHistoricoKm(id)
    await carregarRelatorios()
  } catch { /* silencioso */ }
}

const modalNovoKmVisivel = ref(false)
const novoKmValor = ref<number | ''>('')
const salvandoNovoKm = ref(false)
const erroNovoKm = ref('')

async function salvarNovoKmRegistro() {
  if (!novoKmValor.value || Number(novoKmValor.value) <= 0 || !motoAtiva.value) return
  salvandoNovoKm.value = true
  erroNovoKm.value = ''
  try {
    await registrarHistoricoKm(motoAtiva.value.id, Number(novoKmValor.value))
    novoKmValor.value = ''
    modalNovoKmVisivel.value = false
    await carregarRelatorios()
  } catch {
    erroNovoKm.value = 'Erro ao registrar leitura de KM.'
  } finally {
    salvandoNovoKm.value = false
  }
}

// ── Watch da Aba ────────────────────────────────────────────────
watch(abaAtiva, (novaAba) => {
  if (novaAba === 'relatorios') {
    sincronizarAnoMesRelatorio()
    carregarRelatorios()
  }
})

// ── Formatações ─────────────────────────────────────────────────
function formatarReais(valor: string | number): string {
  const n = typeof valor === 'string' ? parseFloat(valor) : valor
  if (isNaN(n)) return 'R$ 0,00'
  return n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
}

function formatarData(iso: string): string {
  return new Date(iso + 'T12:00:00').toLocaleDateString('pt-BR', {
    day: '2-digit', month: 'short'
  }).toUpperCase()
}

function formatarDataIso(data: Date): string {
  const ano = data.getFullYear()
  const mes = String(data.getMonth() + 1).padStart(2, '0')
  const dia = String(data.getDate()).padStart(2, '0')
  return `${ano}-${mes}-${dia}`
}

function formatarIsoParaBr(iso: string): string {
  const [ano, mes, dia] = iso.split('-')
  if (!ano || !mes || !dia) return iso
  return `${dia}/${mes}/${ano}`
}

function formatarDataCriacao(iso: string): string {
  try {
    const d = new Date(iso)
    return d.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' })
  } catch { return iso }
}

function obterInicioSemanaAtual(): Date {
  const hoje = new Date()
  const inicio = new Date(hoje)
  const diaSemana = inicio.getDay()
  const deslocamento = diaSemana === 0 ? 6 : diaSemana - 1
  inicio.setDate(inicio.getDate() - deslocamento)
  return inicio
}

function obterFimSemanaAtual(): Date {
  const inicio = obterInicioSemanaAtual()
  const fim = new Date(inicio)
  fim.setDate(inicio.getDate() + 6)
  return fim
}

function obterInicioMesAtual(): Date {
  const hoje = new Date()
  return new Date(hoje.getFullYear(), hoje.getMonth(), 1)
}

function obterFimMesAtual(): Date {
  const hoje = new Date()
  return new Date(hoje.getFullYear(), hoje.getMonth() + 1, 0)
}

function aplicarPeriodoRapido(modo: Exclude<ModoPeriodo, 'PERSONALIZADO'>): void {
  modoPeriodo.value = modo
  const hoje = new Date()
  if (modo === 'HOJE') {
    const isoHoje = formatarDataIso(hoje)
    dataInicio.value = isoHoje
    dataFim.value = isoHoje
    carregarTransacoes(1)
    return
  }
  if (modo === 'SEMANA') {
    dataInicio.value = formatarDataIso(obterInicioSemanaAtual())
    const fimSemana = obterFimSemanaAtual()
    dataFim.value = formatarDataIso(fimSemana > hoje ? hoje : fimSemana)
    carregarTransacoes(1)
    return
  }
  dataInicio.value = formatarDataIso(obterInicioMesAtual())
  const fimMes = obterFimMesAtual()
  dataFim.value = formatarDataIso(fimMes > hoje ? hoje : fimMes)
  carregarTransacoes(1)
}

function aplicarPeriodoPersonalizado(): void {
  if (!dataInicio.value || !dataFim.value) {
    erro.value = 'Selecione data de início e fim.'
    return
  }
  if (dataInicio.value > dataFim.value) {
    erro.value = 'Data inicial não pode ser maior que a data final.'
    return
  }
  modoPeriodo.value = 'PERSONALIZADO'
  carregarTransacoes(1)
}

function mudarTipoFiltro(tipo: TipoLancamento | 'TODOS') {
  filtroTipo.value = tipo
  carregarTransacoes(1)
}

function aplicarFiltrosAvancados() {
  const min = paraNumeroFiltro(filtroValorMin.value)
  const max = paraNumeroFiltro(filtroValorMax.value)
  if (min !== undefined && max !== undefined && min > max) {
    erro.value = 'Valor mínimo não pode ser maior que o valor máximo.'
    return
  }
  carregarTransacoes(1)
}

function limparFiltrosAvancados() {
  filtroCategoriaNome.value = ''
  filtroBusca.value = ''
  filtroValorMin.value = ''
  filtroValorMax.value = ''
  carregarTransacoes(1)
}

function removerFiltro(chave: 'categoria' | 'busca' | 'min' | 'max') {
  if (chave === 'categoria') filtroCategoriaNome.value = ''
  if (chave === 'busca') filtroBusca.value = ''
  if (chave === 'min') filtroValorMin.value = ''
  if (chave === 'max') filtroValorMax.value = ''
  carregarTransacoes(1)
}

// ── Ações de Seleção e Edição ────────────────────────────────────
function abrirEdicao(lanc: LancamentoResposta) {
  lancamentoParaEditar.value = lanc
  modalEdicaoVisivel.value = true
}

function clicarNaLinha(lanc: LancamentoResposta) {
  if (modoSelecao.value) {
    toggleItemSelecao(lanc.id)
  } else {
    abrirEdicao(lanc)
  }
}

function toggleModoSelecao() {
  modoSelecao.value = !modoSelecao.value
  idsSelecionados.value = []
}

function cancelarSelecao() {
  modoSelecao.value = false
  idsSelecionados.value = []
}

function toggleItemSelecao(id: number) {
  const idx = idsSelecionados.value.indexOf(id)
  if (idx > -1) {
    idsSelecionados.value.splice(idx, 1)
  } else {
    idsSelecionados.value.push(id)
  }
}

function ehSelecionado(id: number): boolean {
  return idsSelecionados.value.includes(id)
}

async function executarExclusaoLote() {
  if (!idsSelecionados.value.length) return
  const qtd = idsSelecionados.value.length
  if (!confirm(`Tem certeza que deseja excluir ${qtd} lançamento(s)?`)) return

  executandoExclusaoLote.value = true
  try {
    await excluirLancamentosLote(idsSelecionados.value)
    await motoStore.carregarMotos()
    idsSelecionados.value = []
    modoSelecao.value = false
    await carregarTransacoes()
  } catch {
    erro.value = 'Erro ao excluir lançamentos.'
  } finally {
    executandoExclusaoLote.value = false
  }
}

function paginaAnterior() {
  if (paginaAtual.value <= 1) return
  carregarTransacoes(paginaAtual.value - 1)
}

function proximaPagina() {
  if (paginaAtual.value >= totalPaginas.value) return
  carregarTransacoes(paginaAtual.value + 1)
}

function formatarDiaSemana(ds: string | null): string {
  if (!ds) return ''
  const map: Record<string, string> = {
    'SEGUNDA': 'SEG', 'TERCA': 'TER', 'QUARTA': 'QUA',
    'QUINTA': 'QUI', 'SEXTA': 'SEX', 'SABADO': 'SAB', 'DOMINGO': 'DOM'
  }
  return map[ds] ?? ds.slice(0, 3)
}

function diaSemanaCompleto(ds: string): string {
  const map: Record<string, string> = {
    'SEGUNDA': 'Segunda', 'TERCA': 'Terça', 'QUARTA': 'Quarta',
    'QUINTA': 'Quinta', 'SEXTA': 'Sexta', 'SABADO': 'Sábado', 'DOMINGO': 'Domingo'
  }
  return map[ds] ?? ds
}

function origemLabel(origem: string): string {
  const map: Record<string, string> = {
    'ATUALIZACAO_RAPIDA': 'Atualização',
    'ABASTECIMENTO': 'Abastecimento',
    'MANUTENCAO': 'Manutenção',
    'CADASTRO': 'Cadastro',
    'MANUAL': 'Manual',
  }
  return map[origem] ?? origem
}

// ── Helpers visuais dos gráficos ────────────────────────────────
function maxBarWidth(items: { total: string }[]): number {
  if (!items.length) return 1
  return Math.max(...items.map(i => parseFloat(i.total)), 1)
}

function barPercent(valor: string, max: number): number {
  const n = parseFloat(valor)
  if (!max || isNaN(n)) return 0
  return Math.min((n / max) * 100, 100)
}

// Helper de cor para o Lucro Real (se for negativo, forçar VERMELHO)
function ehNegativo(valorStr: string): boolean {
  return parseFloat(valorStr) < 0
}

// ── Exportação em PDF & CSV ──────────────────────────────────────
const exportando = ref(false)
const modalProExportacao = ref(false)

async function obterTodosLancamentosPeriodo(): Promise<LancamentoResposta[]> {
  if (totalRegistros.value <= lancamentos.value.length) {
    return lancamentos.value
  }
  try {
    const res = await listarLancamentos({
      tipo: filtroTipo.value === 'TODOS' ? undefined : filtroTipo.value,
      data_inicio: dataInicio.value || undefined,
      data_fim: dataFim.value || undefined,
      categoria_nome: filtroCategoriaNome.value || undefined,
      busca: filtroBusca.value || undefined,
      limite: 2000,
    })
    return res.itens
  } catch {
    return lancamentos.value
  }
}

async function handleExportarPdf() {
  if (!authStore.ehPro) {
    modalProExportacao.value = true
    return
  }
  exportando.value = true
  try {
    const todos = await obterTodosLancamentosPeriodo()
    const motoDesc = motoStore.motoAtiva
      ? [motoStore.motoAtiva.marca_manual, motoStore.motoAtiva.modelo_manual, motoStore.motoAtiva.placa ? `(${motoStore.motoAtiva.placa})` : '']
          .filter(Boolean)
          .join(' ')
      : 'Geral'

    await exportarExtratoPdf({
      lancamentos: todos,
      nomeUsuario: authStore.usuario?.nome || '',
      motoDescricao: motoDesc,
      periodoTexto: faixaPeriodo.value || 'Período Completo',
    })
  } finally {
    exportando.value = false
  }
}

async function handleExportarCsv() {
  if (!authStore.ehPro) {
    modalProExportacao.value = true
    return
  }
  exportando.value = true
  try {
    const todos = await obterTodosLancamentosPeriodo()
    const motoDesc = motoStore.motoAtiva
      ? [motoStore.motoAtiva.marca_manual, motoStore.motoAtiva.modelo_manual, motoStore.motoAtiva.placa ? `(${motoStore.motoAtiva.placa})` : '']
          .filter(Boolean)
          .join(' ')
      : 'Geral'

    exportarExtratoCsv({
      lancamentos: todos,
      nomeUsuario: authStore.usuario?.nome || '',
      motoDescricao: motoDesc,
      periodoTexto: faixaPeriodo.value || 'Período Completo',
    })
  } finally {
    exportando.value = false
  }
}

onMounted(async () => {
  localStorage.setItem('gm_extrato_consultado', 'true')
  if (!motoStore.carregado) await motoStore.carregarMotos()
  aplicarPeriodoRapido('HOJE')
})
</script>

<template>
  <AppLayout>
  <div class="historico-page">
    <main class="px-5 py-5 lg:px-8 lg:py-6 space-y-5 max-w-4xl mx-auto pb-28 lg:pb-8">

      <!-- Título -->
      <div>
        <p class="font-label text-[9px] font-bold tracking-[0.25em] text-on-surface-variant uppercase mb-1">CENTRAL DE DADOS</p>
        <h2 class="font-headline font-extrabold text-4xl tracking-tighter uppercase leading-none">HISTÓRICO</h2>
      </div>

      <!-- 2 ABAS TÁTICAS -->
      <div class="grid grid-cols-2 gap-1 bg-surface-container p-1">
        <button v-for="aba in abas" :key="aba.id"
          class="flex items-center justify-center gap-1.5 py-3 font-label text-[10px] font-bold tracking-widest uppercase transition-all duration-150 cursor-pointer"
          :class="abaAtiva === aba.id
            ? 'bg-primary-container text-on-primary-fixed shadow-sm'
            : 'text-on-surface-variant hover:bg-surface-container-high'"
          @click="abaAtiva = aba.id">
          <span class="material-symbols-outlined text-base">{{ aba.icon }}</span>
          {{ aba.label }}
        </button>
      </div>

      <!-- ═══════════════════════════════════════════════════════════════ -->
      <!-- ABA 1: TRANSAÇÕES (EXTRATO SIMPLES)                           -->
      <!-- ═══════════════════════════════════════════════════════════════ -->
      <template v-if="abaAtiva === 'transacoes'">

        <p v-if="faixaPeriodo" class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">
          {{ faixaPeriodo }}
        </p>


        <!-- Filtro de período -->
        <div class="space-y-3 bg-surface-container p-3">
          <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">
            PERÍODO DO HISTÓRICO
          </p>
          <div class="grid grid-cols-3 gap-2">
            <button
              class="py-2.5 font-label text-[10px] tracking-widest uppercase border transition-all duration-150 cursor-pointer"
              :class="modoPeriodo === 'HOJE'
                ? 'bg-slate-200 text-slate-900 dark:bg-slate-100 dark:text-slate-900 border-slate-300 shadow-sm font-black'
                : 'bg-white dark:bg-surface-container-high text-on-surface-variant border-outline-variant hover:bg-surface-variant dark:hover:bg-surface-bright shadow-2xs font-bold'"
              @click="aplicarPeriodoRapido('HOJE')"
            >
              HOJE
            </button>
            <button
              class="py-2.5 font-label text-[10px] tracking-widest uppercase border transition-all duration-150 cursor-pointer"
              :class="modoPeriodo === 'SEMANA'
                ? 'bg-slate-200 text-slate-900 dark:bg-slate-100 dark:text-slate-900 border-slate-300 shadow-sm font-black'
                : 'bg-white dark:bg-surface-container-high text-on-surface-variant border-outline-variant hover:bg-surface-variant dark:hover:bg-surface-bright shadow-2xs font-bold'"
              @click="aplicarPeriodoRapido('SEMANA')"
            >
              SEMANA
            </button>
            <button
              class="py-2.5 font-label text-[10px] tracking-widest uppercase border transition-all duration-150 cursor-pointer"
              :class="modoPeriodo === 'MES'
                ? 'bg-slate-200 text-slate-900 dark:bg-slate-100 dark:text-slate-900 border-slate-300 shadow-sm font-black'
                : 'bg-white dark:bg-surface-container-high text-on-surface-variant border-outline-variant hover:bg-surface-variant dark:hover:bg-surface-bright shadow-2xs font-bold'"
              @click="aplicarPeriodoRapido('MES')"
            >
              MÊS
            </button>
          </div>
          <div class="grid grid-cols-2 gap-2">
            <AppDateInput v-model="dataInicio" tone="system" :disable-future="true" :max="dataFim || undefined" />
            <AppDateInput v-model="dataFim" tone="system" :disable-future="true" :min="dataInicio || undefined" />
          </div>
          <button
            class="w-full py-2.5 bg-white dark:bg-surface-container-high border border-outline dark:border-outline-variant text-on-surface font-label text-[10px] font-bold tracking-widest uppercase hover:bg-surface-variant dark:hover:bg-surface-bright transition-all shadow-sm active:scale-[0.98] flex items-center justify-center gap-1.5"
            @click="aplicarPeriodoPersonalizado"
          >
            <span class="material-symbols-outlined text-sm">check_circle</span>
            APLICAR PERÍODO
          </button>

          <div class="flex justify-end">
            <button
              class="h-8 px-2.5 flex items-center gap-1.5 bg-surface-container border border-outline-variant text-on-surface-variant hover:bg-surface-container-high transition-colors"
              @click="mostrarFiltros = !mostrarFiltros"
            >
              <span class="material-symbols-outlined text-sm">tune</span>
              <span class="font-label text-[9px] font-bold tracking-widest uppercase">Filtros</span>
              <span
                v-if="filtrosAtivos.length"
                class="w-1.5 h-1.5 rounded-full bg-primary-container"
              />
              <span class="material-symbols-outlined text-sm">
                {{ mostrarFiltros ? 'expand_less' : 'expand_more' }}
              </span>
            </button>
          </div>
        </div>

        <!-- Filtro de tipo -->
        <div class="grid grid-cols-3 gap-2">
          <button v-for="t in ['TODOS', 'GANHO', 'DESPESA']" :key="t"
            class="h-9 font-label text-[10px] font-bold tracking-wider uppercase transition-all border-b-2"
            :class="filtroTipo === t
              ? t === 'GANHO'
                ? 'bg-primary-container text-on-primary-fixed border-primary-container'
                : t === 'DESPESA'
                  ? 'bg-secondary text-on-secondary border-secondary'
                  : 'bg-surface-container-high text-on-surface border-outline'
              : 'bg-surface-container text-on-surface-variant border-transparent hover:border-outline'"
            @click="mudarTipoFiltro(t as TipoLancamento | 'TODOS')">
            {{ t === 'TODOS' ? 'TODOS' : t === 'GANHO' ? 'GANHOS' : 'DESPESAS' }}
          </button>
        </div>

        <!-- Filtros avançados -->
        <div
          v-if="mostrarFiltros"
          class="space-y-2 bg-surface-container p-3 border border-outline-variant"
        >
          <input
            v-model="filtroBusca"
            type="text"
            placeholder="Buscar por descrição (ex: pneu, lâmpada)"
            class="tactical-input py-2.5 px-2 text-sm"
          />
          <input
            v-model="filtroCategoriaNome"
            type="text"
            placeholder="Categoria (ex: combustível)"
            class="tactical-input py-2.5 px-2 text-sm"
          />
          <div class="grid grid-cols-2 gap-2">
            <input
              v-model="filtroValorMin"
              type="text"
              inputmode="decimal"
              placeholder="Valor mínimo"
              class="tactical-input py-2.5 px-2 text-sm"
            />
            <input
              v-model="filtroValorMax"
              type="text"
              inputmode="decimal"
              placeholder="Valor máximo"
              class="tactical-input py-2.5 px-2 text-sm"
            />
          </div>
          <div class="grid grid-cols-2 gap-2">
            <button
              class="h-10 font-label text-[9px] font-bold tracking-widest uppercase border border-outline-variant bg-surface-container text-on-surface hover:bg-surface-bright transition-colors"
              @click="limparFiltrosAvancados"
            >
              LIMPAR
            </button>
            <button
              class="h-10 font-label text-[9px] font-bold tracking-widest uppercase border border-primary-container bg-primary-container text-on-primary-fixed hover:brightness-110 transition-all"
              @click="aplicarFiltrosAvancados"
            >
              APLICAR
            </button>
          </div>
        </div>

        <div v-if="filtrosAtivos.length" class="flex flex-wrap gap-2">
          <button
            v-for="chip in filtrosAtivos"
            :key="chip.chave"
            class="h-7 px-2 flex items-center gap-1 bg-surface-container border border-outline-variant text-on-surface-variant font-label text-[9px] uppercase tracking-wider"
            @click="removerFiltro(chip.chave)"
          >
            <span>{{ chip.texto }}</span>
            <span class="material-symbols-outlined text-xs">close</span>
          </button>
        </div>

        <!-- Erro -->
        <div v-if="erro"
          class="flex items-center gap-2 bg-error-container text-on-error-container text-xs font-label px-4 py-3">
          <span class="material-symbols-outlined text-sm">warning</span>{{ erro }}
        </div>

        <!-- Skeleton -->
        <template v-if="carregando && !lancamentos.length">
          <div class="space-y-2 animate-pulse">
            <div v-for="i in 5" :key="i" class="h-16 bg-surface-container-low" />
          </div>
        </template>

        <!-- Lista vazia -->
        <div v-else-if="!lancamentos.length && !carregando"
          class="flex flex-col items-center justify-center py-16 gap-3 text-on-surface-variant">
          <span class="material-symbols-outlined text-4xl opacity-30">receipt_long</span>
          <p class="font-label text-xs tracking-widest uppercase">Nenhum lançamento encontrado</p>
          <button class="btn-primary h-11 text-xs mt-2 w-auto px-6"
            @click="router.push({ name: 'lancar' })">
            <span class="material-symbols-outlined text-sm">add</span>
            LANÇAR AGORA
          </button>
        </div>

        <!-- Cabeçalho da Lista & Ações de Exportação -->
        <div class="flex flex-wrap items-center justify-between gap-2 py-1">
          <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">
            {{ totalRegistros }} REGISTRO{{ totalRegistros !== 1 ? 'S' : '' }}
          </p>

          <div class="flex items-center gap-1.5">
            <!-- Botão Exportar CSV/Excel -->
            <button
              type="button"
              :disabled="exportando || (authStore.ehPro && !lancamentos.length)"
              class="h-7 px-2 flex items-center gap-1 font-label text-[9px] font-bold tracking-widest uppercase border border-outline-variant bg-surface-container text-on-surface-variant hover:text-on-surface hover:bg-surface-container-high transition-all disabled:opacity-40 cursor-pointer"
              title="Exportar para Excel / CSV"
              @click="handleExportarCsv"
            >
              <span class="material-symbols-outlined text-xs text-emerald-500">table_chart</span>
              <span class="hidden sm:inline">EXCEL</span>
              <span class="sm:hidden">CSV</span>
              <span v-if="!authStore.ehPro" class="text-[8px] bg-amber-400/20 text-amber-300 px-1 rounded font-black">PRO</span>
            </button>

            <!-- Botão Exportar PDF -->
            <button
              type="button"
              :disabled="exportando || (authStore.ehPro && !lancamentos.length)"
              class="h-7 px-2 flex items-center gap-1 font-label text-[9px] font-bold tracking-widest uppercase border border-emerald-500/40 bg-emerald-500/10 text-emerald-400 hover:bg-emerald-500/20 transition-all disabled:opacity-40 cursor-pointer"
              title="Gerar Relatório em PDF com Logo"
              @click="handleExportarPdf"
            >
              <span class="material-symbols-outlined text-xs">picture_as_pdf</span>
              <span>PDF</span>
              <span v-if="!authStore.ehPro" class="text-[8px] bg-amber-400/20 text-amber-300 px-1 rounded font-black">PRO</span>
            </button>

            <button
              v-if="lancamentosFiltrados.length > 1 || modoSelecao"
              class="h-7 px-2 flex items-center gap-1 font-label text-[9px] font-bold tracking-widest uppercase border transition-colors"
              :class="modoSelecao
                ? 'bg-red-600 text-white border-red-600'
                : 'bg-surface-container border-outline-variant text-on-surface-variant hover:bg-surface-bright'"
              @click="toggleModoSelecao"
            >
              <span class="material-symbols-outlined text-xs">{{ modoSelecao ? 'close' : 'delete_sweep' }}</span>
              {{ modoSelecao ? 'CANCELAR' : 'APAGAR' }}
            </button>
          </div>
        </div>

        <!-- Barra Flutuante de Ações Dinâmica (quando modoSelecao ativo) -->
        <div
          v-if="modoSelecao"
          class="bg-surface-container-high p-3 border border-outline-variant flex justify-between items-center gap-2 animate-in fade-in duration-150"
        >
          <div class="flex items-center gap-2">
            <button
              class="font-label text-[9px] font-bold tracking-widest uppercase text-on-surface-variant hover:text-on-surface"
              @click="cancelarSelecao"
            >
              CANCELAR
            </button>
          </div>

          <div class="flex items-center gap-2">
            <!-- Botão Excluir em Lote -->
            <button
              class="h-8 px-3 bg-red-600 text-white font-label text-[9px] font-extrabold tracking-widest uppercase flex items-center gap-1 disabled:opacity-40 hover:bg-red-500 transition-all"
              :disabled="!idsSelecionados.length || executandoExclusaoLote"
              @click="executarExclusaoLote"
            >
              <span class="material-symbols-outlined text-xs">delete</span>
              EXCLUIR SELECIONADOS ({{ idsSelecionados.length }})
            </button>
          </div>
        </div>

        <!-- Lista de lançamentos -->
        <ul v-if="lancamentosFiltrados.length" class="space-y-1">
          <li v-for="l in lancamentosFiltrados" :key="l.id"
            class="scannable-row flex items-center justify-between py-3 px-1 cursor-pointer transition-colors hover:bg-surface-container-high/50"
            :class="{ 'bg-surface-container-highest/60 border-l-2 border-outline-variant': modoSelecao && ehSelecionado(l.id) }"
            @click="clicarNaLinha(l)">
            <div class="flex items-center gap-3">

              <!-- Checkbox de seleção (EXIBIDO APENAS NO MODO SELEÇÃO) -->
              <div v-if="modoSelecao" class="flex items-center justify-center pr-1" @click.stop="toggleItemSelecao(l.id)">
                <input
                  type="checkbox"
                  :checked="ehSelecionado(l.id)"
                  class="w-4 h-4 accent-slate-400 dark:accent-slate-200 cursor-pointer"
                />
              </div>

              <!-- Ícone indicador -->
              <div class="w-8 h-8 flex items-center justify-center flex-shrink-0"
                :class="l.tipo === 'GANHO' ? 'bg-primary-container/10' : 'bg-secondary/10'">
                <span class="material-symbols-outlined text-base"
                  :class="l.tipo === 'GANHO' ? 'text-primary-container' : 'text-secondary'">
                  {{ l.tipo === 'GANHO' ? 'arrow_upward' : 'arrow_downward' }}
                </span>
              </div>
              <div>
                <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">
                  {{ formatarData(l.data_lancamento) }}
                  <span v-if="l.dia_semana" class="opacity-60">· {{ formatarDiaSemana(l.dia_semana) }}</span>
                  <span v-if="l.periodo" class="opacity-60">· {{ l.periodo }}</span>
                </p>
                <p v-if="l.categoria_nome" class="font-label text-[9px] text-on-surface-variant uppercase opacity-80">
                  {{ l.categoria_nome }}
                </p>
                <p v-if="l.descricao" class="font-label text-[10px] text-on-surface">
                  {{ l.descricao }}
                </p>
                <p v-if="l.km_corrida" class="font-label text-[9px] text-on-surface-variant">
                  {{ parseFloat(l.km_corrida).toFixed(1) }} km
                  <span v-if="l.minutos_corrida">· {{ l.minutos_corrida }}min</span>
                </p>
              </div>
            </div>

            <div class="flex items-center gap-2">
              <p class="font-headline font-bold text-sm"
                :class="l.tipo === 'GANHO' ? 'text-primary-container' : 'text-secondary'">
                {{ l.tipo === 'GANHO' ? '+' : '-' }}{{ formatarReais(l.valor) }}
              </p>
              <span v-if="!modoSelecao" class="material-symbols-outlined text-xs text-on-surface-variant opacity-40">chevron_right</span>
            </div>
          </li>
        </ul>

        <!-- Contagem -->
        <p v-if="lancamentosFiltrados.length > 0"
          class="text-center font-label text-[9px] text-on-surface-variant uppercase tracking-widest py-2">
          {{ totalRegistros }} registro{{ totalRegistros > 1 ? 's' : '' }}
        </p>

        <div
          v-if="totalPaginas > 1"
          class="flex items-center justify-center gap-3"
        >
          <button
            class="w-10 h-9 flex items-center justify-center border border-outline-variant bg-surface-container-high text-on-surface disabled:opacity-40"
            :disabled="paginaAtual <= 1 || carregando"
            @click="paginaAnterior"
          >
            <span class="material-symbols-outlined text-base">chevron_left</span>
          </button>
          <p class="text-center font-label text-[9px] text-on-surface-variant uppercase tracking-widest">
            PÁG {{ paginaAtual }} / {{ totalPaginas }}
          </p>
          <button
            class="w-10 h-9 flex items-center justify-center border border-outline-variant bg-surface-container-high text-on-surface disabled:opacity-40"
            :disabled="paginaAtual >= totalPaginas || carregando"
            @click="proximaPagina"
          >
            <span class="material-symbols-outlined text-base">chevron_right</span>
          </button>
        </div>
      </template>

      <!-- ═══════════════════════════════════════════════════════════════ -->
      <!-- ABA 2: RELATÓRIOS (KM + INTELIGÊNCIA PREMIUM CONSOLIDADO)    -->
      <!-- ═══════════════════════════════════════════════════════════════ -->
      <template v-else-if="abaAtiva === 'relatorios'">

        <!-- Paywall para não-PRO -->
        <div v-if="!authStore.ehPro" class="py-4">
          <OverlayAssinaturaPro
            titulo="Relatórios Inteligentes Exclusivos PRO"
            descricao="Veja o faturamento vs mês anterior, rendimento médio por KM rodado, análise de custos e comparativos em tempo real."
          />
        </div>

        <!-- Skeleton -->
        <div v-else-if="carregandoRelatorios" class="space-y-3 animate-pulse">
          <div class="h-24 bg-surface-container-low" />
          <div class="h-36 bg-surface-container-low" />
          <div class="h-32 bg-surface-container-low" />
        </div>

        <template v-else>

          <!-- Controle de Mês / Ano dos Relatórios -->
          <div class="flex items-center justify-between bg-surface-container p-2.5 rounded-xl border border-outline-variant/30 shadow-xs mb-3">
            <button
              class="p-1.5 rounded-lg hover:bg-surface-container-high text-on-surface transition-colors cursor-pointer flex items-center justify-center"
              title="Mês Anterior"
              :disabled="carregandoRelatorios"
              @click="mesAnteriorRelatorio"
            >
              <span class="material-symbols-outlined text-xl">chevron_left</span>
            </button>

            <div class="text-center font-headline font-extrabold text-xs text-on-surface flex items-center gap-2 uppercase tracking-wider">
              <span class="material-symbols-outlined text-base text-primary-container">calendar_month</span>
              <span>{{ nomesMesesFull[mesRelatorio - 1] }}</span>
              <span class="text-primary-container font-mono text-sm">'{{ String(anoRelatorio).slice(2) }}</span>
            </div>

            <button
              class="p-1.5 rounded-lg hover:bg-surface-container-high text-on-surface transition-colors cursor-pointer flex items-center justify-center"
              title="Próximo Mês"
              :disabled="carregandoRelatorios"
              @click="proximoMesRelatorio"
            >
              <span class="material-symbols-outlined text-xl">chevron_right</span>
            </button>
          </div>

          <!-- 4 SUB-ABAS TÁTICAS DE RELATÓRIO -->
          <div class="grid grid-cols-4 gap-1 bg-surface-container p-1 rounded-xl border border-outline-variant/30 shadow-2xs mb-4">
            <button
              v-for="sub in subAbasRelatorio"
              :key="sub.id"
              type="button"
              class="flex flex-col sm:flex-row items-center justify-center gap-1 py-2 px-1 rounded-lg font-label text-[9px] sm:text-[10px] font-bold tracking-wider uppercase transition-all duration-150 cursor-pointer"
              :class="subAbaRelatorio === sub.id
                ? 'bg-primary-container text-on-primary-fixed shadow-xs font-black'
                : 'text-on-surface-variant hover:bg-surface-container-high'"
              @click="subAbaRelatorio = sub.id"
            >
              <span class="material-symbols-outlined text-base sm:text-sm">{{ sub.icon }}</span>
              <span class="truncate">{{ sub.label }}</span>
            </button>
          </div>

          <!-- ═══════════════════════════════════════════════════════════════ -->
          <!-- SUB-ABA 1: GERAL (DRE, LUCRO REAL E RESUMO DA IA)            -->
          <!-- ═══════════════════════════════════════════════════════════════ -->
          <div v-if="subAbaRelatorio === 'visao_geral' && inteligencia" class="space-y-4 animate-in fade-in duration-150">
            <!-- 1. COMPARATIVO VS MÊS ANTERIOR (VERDE & ROSA FINANCEIRO) -->
            <div class="space-y-2">
              <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">
                📊 RESUMO FINANCEIRO E SALDO DO MÊS
              </p>
              <div class="grid grid-cols-3 gap-2">

                <!-- CARD FATURAMENTO (VERDE) -->
                <div class="bg-surface-container p-3 border-l-2 border-primary-container rounded-r-lg">
                  <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase mb-1">
                    FATURAMENTO
                  </p>
                  <p class="font-headline font-bold text-sm text-primary-container">
                    {{ formatarReais(inteligencia.comparativo.faturamento.valor_atual) }}
                  </p>
                  <div v-if="inteligencia.comparativo.faturamento.variacao_percentual !== null" class="flex items-center gap-0.5 mt-1">
                    <span class="material-symbols-outlined text-xs text-primary-container">
                      {{ inteligencia.comparativo.faturamento.variacao_percentual >= 0 ? 'trending_up' : 'trending_down' }}
                    </span>
                    <span class="font-label text-[9px] font-bold text-primary-container">
                      {{ inteligencia.comparativo.faturamento.variacao_percentual > 0 ? '+' : '' }}{{ inteligencia.comparativo.faturamento.variacao_percentual }}%
                    </span>
                  </div>
                  <p v-else class="font-label text-[8px] text-on-surface-variant mt-1 opacity-60">sem dados</p>
                </div>

                <!-- CARD DESPESAS (ROSA/VERMELHO) -->
                <div class="bg-surface-container p-3 border-l-2 border-secondary rounded-r-lg">
                  <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase mb-1">
                    DESPESAS
                  </p>
                  <p class="font-headline font-bold text-sm text-secondary">
                    {{ formatarReais(inteligencia.comparativo.despesas.valor_atual) }}
                  </p>
                  <div v-if="inteligencia.comparativo.despesas.variacao_percentual !== null" class="flex items-center gap-0.5 mt-1">
                    <span class="material-symbols-outlined text-xs text-secondary">
                      {{ inteligencia.comparativo.despesas.variacao_percentual <= 0 ? 'trending_down' : 'trending_up' }}
                    </span>
                    <span class="font-label text-[9px] font-bold text-secondary">
                      {{ inteligencia.comparativo.despesas.variacao_percentual > 0 ? '+' : '' }}{{ inteligencia.comparativo.despesas.variacao_percentual }}%
                    </span>
                  </div>
                  <p v-else class="font-label text-[8px] text-on-surface-variant mt-1 opacity-60">sem dados</p>
                </div>

                <!-- CARD LUCRO REAL (VERDE SE >= 0, ROSA SE < 0) -->
                <div class="bg-surface-container p-3 border-l-2 rounded-r-lg"
                  :class="ehNegativo(inteligencia.comparativo.lucro.valor_atual) ? 'border-secondary' : 'border-primary-container'">
                  <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase mb-1">
                    LUCRO REAL
                  </p>
                  <p class="font-headline font-bold text-sm"
                    :class="ehNegativo(inteligencia.comparativo.lucro.valor_atual) ? 'text-secondary font-black' : 'text-primary-container'">
                    {{ formatarReais(inteligencia.comparativo.lucro.valor_atual) }}
                  </p>
                  <div v-if="inteligencia.comparativo.lucro.variacao_percentual !== null" class="flex items-center gap-0.5 mt-1">
                    <span class="material-symbols-outlined text-xs"
                      :class="ehNegativo(inteligencia.comparativo.lucro.valor_atual) ? 'text-secondary' : 'text-primary-container'">
                      {{ inteligencia.comparativo.lucro.variacao_percentual >= 0 ? 'trending_up' : 'trending_down' }}
                    </span>
                    <span class="font-label text-[9px] font-bold"
                      :class="ehNegativo(inteligencia.comparativo.lucro.valor_atual) ? 'text-secondary' : 'text-primary-container'">
                      {{ inteligencia.comparativo.lucro.variacao_percentual > 0 ? '+' : '' }}{{ inteligencia.comparativo.lucro.variacao_percentual }}%
                    </span>
                  </div>
                  <p v-else class="font-label text-[8px] text-on-surface-variant mt-1 opacity-60">sem dados</p>
                </div>

              </div>

              <!-- BARRA DE FLUXO DE CAIXA / RETENÇÃO DE LUCRO -->
              <div class="bg-surface-container p-3 space-y-1.5 border border-outline-variant/40 rounded-xl">
                <div class="flex justify-between items-center font-label text-[9px] font-bold uppercase">
                  <span class="text-primary-container">Lucro Retido: {{ percentualLucroRetido }}%</span>
                  <span class="text-secondary">Despesas: {{ percentualDespesasRetidas }}%</span>
                </div>
                <div class="h-2.5 bg-surface-container-high relative overflow-hidden flex rounded-full">
                  <div class="h-full bg-primary-container transition-all duration-500" :style="{ width: percentualLucroRetido + '%' }" />
                  <div class="h-full bg-secondary transition-all duration-500" :style="{ width: percentualDespesasRetidas + '%' }" />
                </div>
              </div>
            </div>

            <!-- GRÁFICO COMPARATIVO: GANHOS X GASTOS POR DIA DA SEMANA -->
            <div class="bg-surface-container p-3.5 rounded-xl border border-primary-container/30 space-y-3">
              <div class="flex items-center justify-between">
                <p class="font-label text-[9px] font-bold tracking-widest text-primary-container uppercase">
                  📊 COMPARATIVO DIÁRIO: GANHOS (VERDE) X GASTOS (ROSA)
                </p>
                <div class="flex gap-2 font-label text-[8px] font-bold uppercase">
                  <span class="text-primary-container">🟢 Ganhos</span>
                  <span class="text-secondary">🔴 Gastos</span>
                </div>
              </div>

              <div class="space-y-3">
                <div v-for="d in comparativoGanhosDespesasDias" :key="d.dia_semana" class="space-y-1">
                  <div class="flex justify-between font-label text-[9px] font-bold uppercase">
                    <span class="text-on-surface">{{ d.label }}</span>
                    <span :class="d.lucro >= 0 ? 'text-primary-container' : 'text-secondary'">
                      Lucro: {{ formatarReais(d.lucro) }}
                    </span>
                  </div>

                  <!-- Barras Duplas Esmeralda x Rosa -->
                  <div class="grid grid-cols-2 gap-1.5">
                    <!-- Barra de Ganho -->
                    <div class="h-4 bg-surface-container-high rounded-sm relative overflow-hidden flex items-center justify-end pr-1">
                      <div class="h-full bg-primary-container rounded-sm absolute left-0 top-0 transition-all duration-500"
                        :style="{ width: barPercent(d.ganho.toString(), maxValorComparativo) + '%' }" />
                      <span class="relative z-10 font-headline font-bold text-[8px] text-on-primary-container">
                        {{ d.ganho > 0 ? formatarReais(d.ganho) : '' }}
                      </span>
                    </div>
                    <!-- Barra de Gastos -->
                    <div class="h-4 bg-surface-container-high rounded-sm relative overflow-hidden flex items-center justify-start pl-1">
                      <div class="h-full bg-secondary/80 rounded-sm absolute left-0 top-0 transition-all duration-500"
                        :style="{ width: barPercent(d.despesa.toString(), maxValorComparativo) + '%' }" />
                      <span class="relative z-10 font-headline font-bold text-[8px] text-white">
                        {{ d.despesa > 0 ? formatarReais(d.despesa) : '' }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- RESUMO EXECUTIVO (INSIGHTS DA IA MOTOBOM) -->
            <div v-if="inteligencia.insights.length" class="space-y-2 pt-1">
              <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">
                💡 RESUMO EXECUTIVO DO MOTOBOM
              </p>
              <div class="bg-surface-container p-3.5 rounded-xl space-y-2 border border-purple-500/30">
                <div v-for="(insight, idx) in inteligencia.insights" :key="idx"
                  class="flex items-start gap-2 py-1">
                  <span class="material-symbols-outlined text-purple-400 text-sm mt-0.5">lightbulb</span>
                  <p class="font-label text-xs text-on-surface leading-snug">{{ insight }}</p>
                </div>
              </div>
            </div>
          </div>

          <!-- ═══════════════════════════════════════════════════════════════ -->
          <!-- SUB-ABA 2: GANHOS & APPS (FATURAMENTO POR APLICATIVO)         -->
          <!-- ═══════════════════════════════════════════════════════════════ -->
          <div v-else-if="subAbaRelatorio === 'ganhos_apps' && inteligencia" class="space-y-4 animate-in fade-in duration-150">
            <!-- Se não há ganhos -->
            <div v-if="!ganhosParaPizza.length" class="bg-surface-container p-6 rounded-xl text-center space-y-3 border border-outline-variant/30">
              <span class="material-symbols-outlined text-4xl text-primary-container opacity-60">payments</span>
              <p class="font-headline font-bold text-sm text-on-surface uppercase">Nenhum ganho registrado neste mês</p>
              <p class="font-label text-xs text-on-surface-variant max-w-sm mx-auto">
                Registre suas corridas informando o app correspondente (iFood, Uber Moto, 99Moto, Particular...) para acompanhar a análise de faturamento por aplicativo.
              </p>
              <button
                type="button"
                class="btn-primary h-10 text-xs px-5 mx-auto flex items-center gap-1.5 cursor-pointer"
                @click="router.push({ name: 'lancar' })"
              >
                <span class="material-symbols-outlined text-sm">add</span>
                LANÇAR CORRIDA
              </button>
            </div>

            <template v-else>
              <!-- 🏆 APP CAMPEÃO DO MÊS -->
              <div v-if="inteligencia.app_campeao" class="bg-gradient-to-r from-emerald-500/15 via-teal-500/10 to-emerald-600/5 border border-emerald-500/40 p-3.5 rounded-xl flex items-center justify-between">
                <div class="flex items-center gap-3">
                  <div class="w-10 h-10 rounded-xl bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-xl shadow-xs">
                    🏆
                  </div>
                  <div>
                    <p class="font-label text-[9px] font-bold tracking-widest text-emerald-600 dark:text-emerald-400 uppercase">
                      APP CAMPEÃO DO MÊS
                    </p>
                    <p class="font-headline font-extrabold text-base text-on-surface uppercase">
                      {{ inteligencia.app_campeao.categoria_nome }}
                    </p>
                  </div>
                </div>
                <div class="text-right">
                  <p class="font-headline font-extrabold text-base text-primary-container">
                    {{ formatarReais(inteligencia.app_campeao.total) }}
                  </p>
                  <p class="font-label text-[9px] font-bold text-on-surface-variant opacity-80">
                    {{ inteligencia.app_campeao.percentual.toFixed(0) }}% do faturamento
                    <span v-if="inteligencia.app_campeao.quantidade">· {{ inteligencia.app_campeao.quantidade }} corridas</span>
                  </p>
                </div>
              </div>

              <!-- 🍕 PIZZA DE FATURAMENTO POR APLICATIVO / CANAL -->
              <div class="bg-surface-container p-3.5 rounded-xl border border-outline-variant/30 space-y-3">
                <p class="font-label text-[9px] font-bold tracking-widest text-primary-container uppercase">
                  🍕 PROPORÇÃO DE FATURAMENTO POR APLICATIVO
                </p>

                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 items-center">
                  <!-- Donut SVG -->
                  <div class="flex justify-center items-center py-2">
                    <div class="relative w-36 h-36 flex items-center justify-center">
                      <svg viewBox="0 0 100 100" class="w-full h-full -rotate-90">
                        <circle
                          v-for="c in ganhosParaPizza"
                          :key="c.categoria_nome"
                          cx="50"
                          cy="50"
                          r="25"
                          fill="transparent"
                          :stroke="c.cor"
                          stroke-width="50"
                          :stroke-dasharray="c.dashArray"
                          :stroke-dashoffset="c.dashOffset"
                          class="transition-all duration-500 hover:opacity-90 cursor-pointer"
                        />
                      </svg>
                    </div>
                  </div>

                  <!-- Legenda de Apps -->
                  <div class="space-y-1.5">
                    <div
                      v-for="c in ganhosParaPizza"
                      :key="c.categoria_nome"
                      class="bg-surface-container-high/60 p-2 rounded-lg border border-outline-variant/30 flex items-center justify-between"
                    >
                      <div class="flex items-center gap-2 overflow-hidden">
                        <span class="w-2.5 h-2.5 rounded-full flex-shrink-0" :style="{ backgroundColor: c.cor }" />
                        <span class="font-label text-[9px] font-bold text-on-surface uppercase truncate">{{ c.categoria_nome }}</span>
                      </div>
                      <div class="text-right flex-shrink-0">
                        <p class="font-headline font-bold text-[10px]" :style="{ color: c.cor }">{{ formatarReais(c.total) }}</p>
                        <p class="font-label text-[8px] text-on-surface-variant font-bold">{{ c.percentual.toFixed(0) }}% do total</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- 📊 RANKING DE FATURAMENTO POR APLICATIVO -->
              <div class="bg-surface-container p-3.5 rounded-xl border border-outline-variant/30 space-y-2.5">
                <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">
                  📊 RANKING DETALHADO DE APPS
                </p>

                <div class="space-y-2">
                  <div
                    v-for="(cat, idx) in inteligencia.ganhos_por_categoria"
                    :key="cat.categoria_nome"
                    class="flex items-center gap-2"
                  >
                    <span class="w-5 text-center font-label text-[9px] font-bold text-on-surface-variant">
                      {{ idx === 0 ? '🥇' : idx === 1 ? '🥈' : idx === 2 ? '🥉' : `${idx + 1}°` }}
                    </span>
                    <span class="w-24 font-label text-[9px] font-bold tracking-wider text-on-surface uppercase truncate">
                      {{ cat.categoria_nome }}
                    </span>
                    <div class="flex-1 h-4 bg-surface-container-high rounded-sm relative overflow-hidden">
                      <div
                        class="h-full rounded-sm transition-all duration-500"
                        :style="{
                          width: barPercent(cat.total, maxBarWidth(inteligencia.ganhos_por_categoria)) + '%',
                          backgroundColor: obterCorApp(cat.categoria_nome, idx)
                        }"
                      />
                    </div>
                    <span class="font-headline font-bold text-[10px] text-primary-container w-20 text-right">
                      {{ formatarReais(cat.total) }}
                    </span>
                  </div>
                </div>
              </div>

              <!-- 📅 MELHORES DIAS DE FATURAMENTO -->
              <div v-if="inteligencia.ranking_dias_ganho.length" class="bg-surface-container p-3.5 rounded-xl border border-outline-variant/30 space-y-2.5">
                <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">
                  📅 FATURAMENTO POR DIA DA SEMANA
                </p>

                <!-- Destaque para o #1 dia de ganho -->
                <div class="flex items-center justify-between bg-primary-container/10 p-2.5 rounded-lg border border-primary-container/20 mb-2">
                  <div class="flex items-center gap-2">
                    <span class="text-lg">🥇</span>
                    <div>
                      <p class="font-label text-[8px] font-bold tracking-widest text-primary-container uppercase">MELHOR DIA DE TRABALHO</p>
                      <p class="font-headline font-bold text-sm text-on-surface uppercase">
                        {{ diaSemanaCompleto(inteligencia.ranking_dias_ganho[0].dia_semana) }}
                      </p>
                    </div>
                  </div>
                  <p class="font-headline font-bold text-base text-primary-container">
                    {{ formatarReais(inteligencia.ranking_dias_ganho[0].total) }}
                  </p>
                </div>

                <!-- Ranking dos dias -->
                <div v-for="(dia, idx) in inteligencia.ranking_dias_ganho" :key="dia.dia_semana" class="flex items-center gap-2">
                  <span class="w-5 text-center font-label text-[9px] font-bold text-on-surface-variant">
                    {{ idx === 0 ? '🥇' : idx === inteligencia.ranking_dias_ganho.length - 1 ? '💸' : `${idx + 1}°` }}
                  </span>
                  <span class="w-16 font-label text-[9px] font-bold tracking-wider text-on-surface uppercase">
                    {{ diaSemanaCompleto(dia.dia_semana) }}
                  </span>
                  <div class="flex-1 h-4 bg-surface-container-high rounded-sm relative overflow-hidden">
                    <div class="h-full rounded-sm transition-all duration-500 bg-primary-container"
                      :style="{ width: barPercent(dia.total, maxBarWidth(inteligencia!.ranking_dias_ganho)) + '%' }" />
                  </div>
                  <span class="font-headline font-bold text-[10px] text-primary-container w-20 text-right">
                    {{ formatarReais(dia.total) }}
                  </span>
                </div>
              </div>
            </template>
          </div>

          <!-- ═══════════════════════════════════════════════════════════════ -->
          <!-- SUB-ABA 3: DESPESAS (RAIO-X DE CUSTOS & VILÃO)                -->
          <!-- ═══════════════════════════════════════════════════════════════ -->
          <div v-else-if="subAbaRelatorio === 'despesas' && inteligencia" class="space-y-4 animate-in fade-in duration-150">
            <!-- Se não há despesas -->
            <div v-if="!despesasParaPizza.length" class="bg-surface-container p-6 rounded-xl text-center space-y-3 border border-outline-variant/30">
              <span class="material-symbols-outlined text-4xl text-secondary opacity-60">trending_down</span>
              <p class="font-headline font-bold text-sm text-on-surface uppercase">Nenhuma despesa registrada neste mês</p>
              <p class="font-label text-xs text-on-surface-variant max-w-sm mx-auto">
                Lance abastecimentos e manutenções para acompanhar os custos operacionais da sua moto.
              </p>
            </div>

            <template v-else>
              <!-- 💸 MAIOR VILÃO DO MÊS -->
              <div v-if="inteligencia.maior_vilao" class="bg-secondary/10 border border-secondary/30 p-3.5 rounded-xl flex items-center justify-between">
                <div class="flex items-center gap-3">
                  <div class="w-10 h-10 rounded-xl bg-secondary/20 border border-secondary/40 flex items-center justify-center text-secondary">
                    <span class="material-symbols-outlined text-xl">warning</span>
                  </div>
                  <div>
                    <p class="font-label text-[9px] font-bold tracking-widest text-secondary uppercase">MAIOR VILÃO DO MÊS</p>
                    <p class="font-headline font-extrabold text-base text-on-surface">
                      {{ inteligencia.maior_vilao.categoria_nome }}
                    </p>
                  </div>
                </div>
                <div class="text-right">
                  <p class="font-headline font-extrabold text-base text-secondary">{{ formatarReais(inteligencia.maior_vilao.total) }}</p>
                  <p class="font-label text-[8px] text-on-surface-variant opacity-80">{{ inteligencia.maior_vilao.percentual.toFixed(0) }}% das despesas</p>
                </div>
              </div>

              <!-- 🍕 PIZZA DE DESPESAS POR CATEGORIA -->
              <div class="bg-surface-container p-3.5 rounded-xl border border-secondary/30 space-y-3">
                <p class="font-label text-[9px] font-bold tracking-widest text-secondary uppercase">
                  🍕 PROPORÇÃO E FATIA DOS GASTOS POR CATEGORIA
                </p>

                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 items-center">
                  <!-- Donut SVG -->
                  <div class="flex justify-center items-center py-2">
                    <div class="relative w-36 h-36 flex items-center justify-center">
                      <svg viewBox="0 0 100 100" class="w-full h-full -rotate-90">
                        <circle
                          v-for="c in despesasParaPizza"
                          :key="c.categoria_nome"
                          cx="50"
                          cy="50"
                          r="25"
                          fill="transparent"
                          :stroke="c.cor"
                          stroke-width="50"
                          :stroke-dasharray="c.dashArray"
                          :stroke-dashoffset="c.dashOffset"
                          class="transition-all duration-500 hover:opacity-90 cursor-pointer"
                        />
                      </svg>
                    </div>
                  </div>

                  <!-- Legenda de Categorias -->
                  <div class="space-y-1.5">
                    <div v-for="c in despesasParaPizza" :key="c.categoria_nome"
                      class="bg-surface-container-high/60 p-2 rounded-lg border border-outline-variant/30 flex items-center justify-between">
                      <div class="flex items-center gap-2 overflow-hidden">
                        <span class="w-2.5 h-2.5 rounded-full flex-shrink-0" :style="{ backgroundColor: c.cor }" />
                        <span class="font-label text-[9px] font-bold text-on-surface uppercase truncate">{{ c.categoria_nome }}</span>
                      </div>
                      <div class="text-right flex-shrink-0">
                        <p class="font-headline font-bold text-[10px]" :style="{ color: c.cor }">{{ formatarReais(c.total) }}</p>
                        <p class="font-label text-[8px] text-on-surface-variant font-bold">{{ c.percentual.toFixed(0) }}% do total</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- TICKET MÉDIO DE DESPESA -->
              <div class="bg-surface-container p-3 rounded-xl flex items-center justify-between border border-outline-variant/30">
                <div class="flex items-center gap-2">
                  <span class="material-symbols-outlined text-on-surface-variant text-base">confirmation_number</span>
                  <span class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">TICKET MÉDIO DE DESPESA</span>
                </div>
                <span class="font-headline font-bold text-xs text-secondary">{{ formatarReais(inteligencia.ticket_medio_despesa) }}</span>
              </div>
            </template>
          </div>

          <!-- ═══════════════════════════════════════════════════════════════ -->
          <!-- SUB-ABA 4: MOTO & KM (TELEMETRIA E ODÔMETRO)                  -->
          <!-- ═══════════════════════════════════════════════════════════════ -->
          <div v-else-if="subAbaRelatorio === 'moto_km' && (inteligencia || historicoKm)" class="space-y-4 animate-in fade-in duration-150">
            <!-- CABEÇALHO DO RELATÓRIO DE KM -->
            <div class="bg-gradient-to-r from-cyan-950/40 via-surface-container to-surface-container p-3.5 rounded-xl border border-cyan-500/30 flex items-center justify-between">
              <div class="flex items-center gap-2.5">
                <div class="w-9 h-9 rounded-xl bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-cyan-500 dark:text-cyan-400">
                  <span class="material-symbols-outlined text-lg">two_wheeler</span>
                </div>
                <div>
                  <h3 class="font-headline font-bold text-xs text-on-surface uppercase tracking-wider">Telemetria da Moto</h3>
                  <p class="font-label text-[9px] text-on-surface-variant">
                    Período: <span class="font-bold text-cyan-500 dark:text-cyan-400">{{ nomesMesesFull[mesRelatorio - 1] }} {{ anoRelatorio }}</span>
                  </p>
                </div>
              </div>

              <button
                type="button"
                @click="modalNovoKmVisivel = true"
                class="py-1.5 px-3 bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-600 dark:text-cyan-300 border border-cyan-500/40 rounded-lg font-label text-[9px] font-bold tracking-wider uppercase transition-all flex items-center gap-1 cursor-pointer"
              >
                <span class="material-symbols-outlined text-xs">add</span>
                <span>+ Leitura KM</span>
              </button>
            </div>

            <!-- CARDS UNIFICADOS DE TELEMETRIA -->
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
              <div v-if="historicoKm" class="bg-surface-container p-3.5 rounded-xl border border-cyan-500/30 shadow-2xs space-y-1 relative overflow-hidden">
                <div class="flex items-center justify-between">
                  <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">KM NO MÊS</p>
                  <span class="material-symbols-outlined text-base text-cyan-500 dark:text-cyan-400">speed</span>
                </div>
                <p class="font-headline font-extrabold text-lg text-cyan-600 dark:text-cyan-400">
                  {{ historicoKm.km_mes.toLocaleString('pt-BR') }}
                  <span class="text-xs font-normal text-on-surface-variant">km</span>
                </p>
                <p class="font-label text-[8px] text-on-surface-variant">rodados em {{ nomesMesesFull[mesRelatorio - 1] }}</p>
              </div>

              <div v-if="historicoKm" class="bg-surface-container p-3.5 rounded-xl border border-sky-500/30 shadow-2xs space-y-1 relative overflow-hidden">
                <div class="flex items-center justify-between">
                  <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">MÉDIA / DIA</p>
                  <span class="material-symbols-outlined text-base text-sky-500 dark:text-sky-400">timeline</span>
                </div>
                <p class="font-headline font-extrabold text-lg text-sky-600 dark:text-sky-400">
                  {{ historicoKm.media_dia }}
                  <span class="text-xs font-normal text-on-surface-variant">km/dia</span>
                </p>
                <p class="font-label text-[8px] text-on-surface-variant">ritmo de rodagem</p>
              </div>

              <div v-if="inteligencia" class="bg-surface-container p-3.5 rounded-xl border border-teal-500/30 shadow-2xs space-y-1 relative overflow-hidden">
                <div class="flex items-center justify-between">
                  <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">KM / LITRO</p>
                  <span class="material-symbols-outlined text-base text-teal-500 dark:text-teal-400">local_gas_station</span>
                </div>
                <p class="font-headline font-extrabold text-lg text-teal-600 dark:text-teal-400">
                  {{ inteligencia.eficiencia_combustivel.dados_suficientes && inteligencia.eficiencia_combustivel.km_por_litro
                    ? inteligencia.eficiencia_combustivel.km_por_litro
                    : '—' }}
                  <span v-if="inteligencia.eficiencia_combustivel.km_por_litro" class="text-xs font-normal text-on-surface-variant">km/L</span>
                </p>
                <p class="font-label text-[8px] text-on-surface-variant">autonomia média</p>
              </div>

              <div v-if="historicoKm" class="bg-surface-container p-3.5 rounded-xl border border-amber-500/30 shadow-2xs space-y-1 relative overflow-hidden">
                <div class="flex items-center justify-between">
                  <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">TROCA ÓLEO</p>
                  <span class="material-symbols-outlined text-base text-amber-500 dark:text-amber-400">oil_barrel</span>
                </div>
                <p class="font-headline font-extrabold text-lg text-amber-600 dark:text-amber-400">
                  {{ historicoKm.previsao_troca_oleo_km !== null ? historicoKm.previsao_troca_oleo_km.toLocaleString('pt-BR') : '—' }}
                  <span v-if="historicoKm.previsao_troca_oleo_km !== null" class="text-xs font-normal text-on-surface-variant">km</span>
                </p>
                <p class="font-label text-[8px] text-on-surface-variant">km restantes</p>
              </div>
            </div>

            <!-- SELETOR DE VISUALIZAÇÃO DE KM (SEGMENT TABS) -->
            <div class="space-y-3 pt-1">
              <div class="grid grid-cols-2 gap-1.5 bg-surface-container p-1 rounded-xl border border-outline-variant/30">
                <button
                  type="button"
                  class="py-2 px-3 flex items-center justify-center gap-1.5 font-label text-[9px] font-bold tracking-wider uppercase rounded-lg transition-all cursor-pointer"
                  :class="abaGraficoAtiva === 'rodagem'
                    ? 'bg-cyan-500/20 text-cyan-600 dark:text-cyan-300 border border-cyan-500/40 shadow-xs font-black'
                    : 'text-on-surface-variant hover:bg-surface-container-high'"
                  @click="selecionarAbaGrafico('rodagem')"
                >
                  <span class="material-symbols-outlined text-sm">show_chart</span>
                  <span>EVOLUÇÃO DO KM</span>
                </button>

                <button
                  type="button"
                  class="py-2 px-3 flex items-center justify-center gap-1.5 font-label text-[9px] font-bold tracking-wider uppercase rounded-lg transition-all cursor-pointer"
                  :class="abaGraficoAtiva === 'extrato'
                    ? 'bg-cyan-500/20 text-cyan-600 dark:text-cyan-300 border border-cyan-500/40 shadow-xs font-black'
                    : 'text-on-surface-variant hover:bg-surface-container-high'"
                  @click="selecionarAbaGrafico('extrato')"
                >
                  <span class="material-symbols-outlined text-sm">list_alt</span>
                  <span>EXTRATO DE KM</span>
                </button>
              </div>

              <!-- GRÁFICO 1: RODAGEM DIÁRIA (CIANO) -->
              <div v-if="abaGraficoAtiva === 'rodagem' && historicoKm" class="bg-surface-container p-4 rounded-xl border border-cyan-500/30 space-y-3 animate-in fade-in duration-150 shadow-2xs">
                <div class="flex items-center justify-between border-b border-outline-variant/20 pb-2.5">
                  <div class="flex items-center gap-2">
                    <span class="material-symbols-outlined text-base text-cyan-500 dark:text-cyan-400">stacked_line_chart</span>
                    <p class="font-label text-[9px] font-bold tracking-widest text-cyan-600 dark:text-cyan-400 uppercase">
                      EVOLUÇÃO E PONTOS DE RODAGEM DO ODÔMETRO
                    </p>
                  </div>
                  <span class="font-label text-[8px] font-bold text-on-surface-variant bg-surface-container-high px-2 py-0.5 rounded-full border border-outline-variant/30">
                    {{ registrosParaGrafico.length }} medições
                  </span>
                </div>

                <div v-if="historicoKm.registros.length >= 2" class="space-y-3">
                  <div class="relative pt-2">
                    <svg viewBox="0 0 320 130" class="w-full h-auto">
                      <defs>
                        <linearGradient id="cyanGradient" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="0%" stop-color="#06b6d4" stop-opacity="0.35" />
                          <stop offset="100%" stop-color="#06b6d4" stop-opacity="0.0" />
                        </linearGradient>
                      </defs>

                      <line v-for="i in 4" :key="'g'+i" :x1="30" :y1="10 + (i-1)*30" :x2="310" :y2="10 + (i-1)*30"
                        stroke="currentColor" class="text-outline-variant" stroke-width="0.5" opacity="0.3" />

                      <!-- Área sombreada sob a linha -->
                      <polygon
                        :points="pontosGraficoKm.polygon"
                        fill="url(#cyanGradient)"
                      />

                      <!-- Linha principal Ciano -->
                      <polyline
                        :points="pontosGraficoKm.polyline"
                        fill="none"
                        stroke="#22d3ee"
                        stroke-width="2.5"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                      />

                      <!-- Pontos com tooltip/rótulos -->
                      <g v-for="pt in pontosGraficoKm.circles" :key="'pt'+pt.id">
                        <circle
                          :cx="pt.x"
                          :cy="pt.y"
                          r="4.5"
                          fill="#0891b2"
                          stroke="#ffffff"
                          stroke-width="1.5"
                        />
                        <text
                          :x="pt.x"
                          :y="pt.y - 8"
                          text-anchor="middle"
                          fill="currentColor"
                          class="font-headline text-[7px] font-bold fill-on-surface"
                        >
                          {{ pt.km.toLocaleString('pt-BR') }}
                        </text>
                      </g>
                    </svg>
                  </div>
                </div>

                <div v-else class="text-center py-6 space-y-2 text-on-surface-variant bg-surface-container-high/30 rounded-xl border border-dashed border-outline-variant/40 p-4">
                  <span class="material-symbols-outlined text-3xl text-cyan-500/60">speed</span>
                  <p class="font-headline font-bold text-xs text-on-surface uppercase">Medições insuficientes para o gráfico</p>
                  <p class="font-label text-[9px] text-on-surface-variant max-w-xs mx-auto">
                    São necessárias pelo menos 2 leituras de KM cadastradas para gerar a curva de evolução da rodagem.
                  </p>
                  <button
                    type="button"
                    @click="modalNovoKmVisivel = true"
                    class="mt-2 py-1.5 px-3 bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-600 dark:text-cyan-300 border border-cyan-500/40 rounded-lg font-label text-[9px] font-bold tracking-wider uppercase transition-all inline-flex items-center gap-1 cursor-pointer"
                  >
                    <span class="material-symbols-outlined text-xs">add</span>
                    <span>Registrar Leitura de KM</span>
                  </button>
                </div>
              </div>

              <!-- GRÁFICO 2: EXTRATO COMPACTO DO ODÔMETRO -->
              <div v-if="abaGraficoAtiva === 'extrato' && historicoKm" class="bg-surface-container p-4 rounded-xl border border-cyan-500/30 space-y-3 animate-in fade-in duration-150 shadow-2xs">
                <div class="flex items-center justify-between border-b border-outline-variant/20 pb-2.5">
                  <div class="flex items-center gap-2">
                    <span class="material-symbols-outlined text-base text-cyan-500 dark:text-cyan-400">format_list_bulleted</span>
                    <p class="font-label text-[9px] font-bold tracking-widest text-cyan-600 dark:text-cyan-400 uppercase">
                      HISTÓRICO COMPACTO DE REGISTROS DE KM
                    </p>
                  </div>
                  <span class="font-label text-[8px] text-on-surface-variant uppercase font-bold bg-surface-container-high px-2 py-0.5 rounded-full border border-outline-variant/30">
                    Pág {{ paginaKmAtual }} / {{ totalPaginasKm }}
                  </span>
                </div>

                <div v-if="!historicoKm.registros.length" class="text-center py-6 space-y-2 text-on-surface-variant bg-surface-container-high/30 rounded-xl border border-dashed border-outline-variant/40 p-4">
                  <span class="material-symbols-outlined text-3xl text-cyan-500/60">speed</span>
                  <p class="font-headline font-bold text-xs text-on-surface uppercase">Nenhum registro de KM encontrado</p>
                  <button
                    type="button"
                    @click="modalNovoKmVisivel = true"
                    class="mt-1 py-1.5 px-3 bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-600 dark:text-cyan-300 border border-cyan-500/40 rounded-lg font-label text-[9px] font-bold tracking-wider uppercase transition-all inline-flex items-center gap-1 cursor-pointer"
                  >
                    <span class="material-symbols-outlined text-xs">add</span>
                    <span>Registrar Leitura de KM</span>
                  </button>
                </div>

                <div v-else class="space-y-2">
                  <ul class="space-y-1.5">
                    <li v-for="r in registrosKmPaginados" :key="r.id"
                      class="flex items-center justify-between py-2 px-3 bg-surface-container-high/40 hover:bg-surface-container-high rounded-xl border border-outline-variant/20 transition-colors">
                      <div class="flex items-center gap-3">
                        <div class="w-7 h-7 flex items-center justify-center flex-shrink-0 bg-cyan-500/10 border border-cyan-500/20 rounded-lg text-cyan-500 dark:text-cyan-400">
                          <span class="material-symbols-outlined text-sm">speed</span>
                        </div>
                        <div>
                          <p class="font-label text-[8px] font-bold tracking-widest text-on-surface-variant uppercase">
                            {{ formatarDataCriacao(r.data_criacao) }}
                            <span class="opacity-60">· {{ origemLabel(r.origem) }}</span>
                          </p>
                          <p class="font-headline font-bold text-xs text-on-surface">
                            {{ r.km.toLocaleString('pt-BR') }} km
                          </p>
                        </div>
                      </div>
                      <div class="flex items-center gap-2.5">
                        <span v-if="r.variacao !== null"
                          class="font-label text-[9px] font-extrabold px-2 py-0.5 rounded-md border"
                          :class="r.variacao >= 0 ? 'bg-cyan-500/10 text-cyan-600 dark:text-cyan-400 border-cyan-500/20' : 'bg-rose-500/10 text-rose-500 border-rose-500/20'">
                          {{ r.variacao >= 0 ? '+' : '' }}{{ r.variacao.toLocaleString('pt-BR') }} km
                        </span>
                        <button @click="removerRegistroKm(r.id)"
                          title="Excluir medição"
                          class="w-7 h-7 flex items-center justify-center text-on-surface-variant hover:text-rose-500 hover:bg-rose-500/10 rounded-lg transition-colors cursor-pointer">
                          <span class="material-symbols-outlined text-sm">delete</span>
                        </button>
                      </div>
                    </li>
                  </ul>

                  <!-- Controles de Paginação -->
                  <div v-if="totalPaginasKm > 1" class="flex items-center justify-between pt-2.5 border-t border-outline-variant/20">
                    <button
                      class="h-7 px-3 flex items-center gap-1 font-label text-[8px] font-bold tracking-widest uppercase border border-outline-variant/40 bg-surface-container-high rounded-lg text-on-surface disabled:opacity-40 cursor-pointer hover:bg-surface-bright transition-colors"
                      :disabled="paginaKmAtual <= 1"
                      @click="paginaKmAtual--"
                    >
                      <span class="material-symbols-outlined text-xs">chevron_left</span>
                      ANTERIOR
                    </button>
                    <span class="font-label text-[8px] font-bold text-on-surface-variant uppercase">
                      {{ paginaKmAtual }} / {{ totalPaginasKm }}
                    </span>
                    <button
                      class="h-7 px-3 flex items-center gap-1 font-label text-[8px] font-bold tracking-widest uppercase border border-outline-variant/40 bg-surface-container-high rounded-lg text-on-surface disabled:opacity-40 cursor-pointer hover:bg-surface-bright transition-colors"
                      :disabled="paginaKmAtual >= totalPaginasKm"
                      @click="paginaKmAtual++"
                    >
                      PRÓXIMO
                      <span class="material-symbols-outlined text-xs">chevron_right</span>
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <!-- MODAL QUICK ADD REGISTRO KM -->
            <div
              v-if="modalNovoKmVisivel"
              class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-xs animate-in fade-in duration-150"
              @click.self="modalNovoKmVisivel = false"
            >
              <div class="relative w-full max-w-sm bg-surface-container p-5 rounded-2xl border border-cyan-500/40 shadow-2xl space-y-4">
                <div class="flex items-center justify-between border-b border-outline-variant/20 pb-3">
                  <div class="flex items-center gap-2">
                    <div class="w-8 h-8 rounded-lg bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-cyan-500 dark:text-cyan-400">
                      <span class="material-symbols-outlined text-base">speed</span>
                    </div>
                    <h3 class="font-headline font-bold text-sm text-on-surface uppercase tracking-wider">Nova Leitura de KM</h3>
                  </div>
                  <button
                    type="button"
                    @click="modalNovoKmVisivel = false"
                    class="w-7 h-7 rounded-full bg-surface-container-high hover:bg-surface-container-highest text-on-surface-variant flex items-center justify-center transition-colors cursor-pointer"
                  >
                    <span class="material-symbols-outlined text-sm">close</span>
                  </button>
                </div>

                <div class="space-y-3">
                  <p class="font-label text-xs text-on-surface-variant">
                    Informe o valor atual exibido no odômetro da sua moto para registrar no histórico:
                  </p>

                  <div class="space-y-1">
                    <label class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">KM ATUAL DO ODÔMETRO</label>
                    <input
                      v-model.number="novoKmValor"
                      type="number"
                      placeholder="Ex: 14500"
                      min="1"
                      class="w-full h-11 px-3 bg-surface-container-high border border-outline-variant rounded-xl font-mono text-base font-bold text-on-surface focus:border-cyan-500 focus:outline-hidden"
                      @keyup.enter="salvarNovoKmRegistro"
                    />
                  </div>

                  <p v-if="erroNovoKm" class="font-label text-xs text-rose-500 font-bold">
                    {{ erroNovoKm }}
                  </p>
                </div>

                <div class="flex items-center justify-end gap-2 pt-2 border-t border-outline-variant/20">
                  <button
                    type="button"
                    @click="modalNovoKmVisivel = false"
                    class="h-9 px-4 rounded-xl font-label text-xs font-bold text-on-surface-variant hover:bg-surface-container-high transition-colors cursor-pointer"
                  >
                    CANCELAR
                  </button>
                  <button
                    type="button"
                    :disabled="salvandoNovoKm || !novoKmValor || Number(novoKmValor) <= 0"
                    @click="salvarNovoKmRegistro"
                    class="h-9 px-4 rounded-xl font-label text-xs font-bold bg-cyan-500 hover:bg-cyan-400 text-slate-950 disabled:opacity-40 transition-all cursor-pointer shadow-xs flex items-center gap-1.5"
                  >
                    <span v-if="salvandoNovoKm" class="material-symbols-outlined text-xs animate-spin">sync</span>
                    <span>REGISTRAR</span>
                  </button>
                </div>
              </div>
            </div>
          </div>

        </template>

      </template>

    </main>

    <!-- Modal de Edição de Lançamento -->
    <EditarLancamentoModal
      :visivel="modalEdicaoVisivel"
      :lancamento="lancamentoParaEditar"
      @fechar="modalEdicaoVisivel = false"
      @salvo="carregarTransacoes"
    />

    <!-- Modal Paywall PRO para Exportação de Relatórios -->
    <div
      v-if="modalProExportacao"
      class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-xs animate-in fade-in duration-200"
      @click.self="modalProExportacao = false"
    >
      <div class="relative w-full max-w-md bg-surface-container p-5 rounded-2xl border border-amber-500/40 shadow-2xl max-h-[90vh] overflow-y-auto space-y-4">
        <button
          type="button"
          class="btn-fechar-export-pro absolute right-3 top-3 w-8 h-8 rounded-full bg-surface-container-high hover:bg-surface-container-highest text-on-surface-variant flex items-center justify-center transition-colors cursor-pointer z-20"
          title="Fechar"
          @click="modalProExportacao = false"
        >
          <span class="material-symbols-outlined text-lg">close</span>
        </button>

        <OverlayAssinaturaPro
          titulo="Comprovante de Renda & Extrato PRO"
          descricao="Exporte relatórios em PDF com logo oficial e planilhas em Excel/CSV para comprovação de renda em financiamentos, aluguel, bancos e declaração MEI."
        />
      </div>
    </div>
  </div>
  </AppLayout>
</template>
