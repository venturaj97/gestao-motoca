<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useMotoStore } from '@/stores/moto'
import { obterVisaoMes } from '@/api/visaoMes'
import { obterHistoricoKm } from '@/api/motos'
import { listarLancamentos } from '@/api/lancamentos'
import type { VisaoMesResposta, MotoHistoricoKmResumo } from '@/types'
import AppDateInput from '@/components/AppDateInput.vue'
import ConfirmarEmailBanner from '@/components/ConfirmarEmailBanner.vue'
import NotificacaoUsuarioFreeBanner from '@/components/NotificacaoUsuarioFreeBanner.vue'
import AtualizarKmModal from '@/components/AtualizarKmModal.vue'
import GuiaPrimeiroAcesso from '@/components/GuiaPrimeiroAcesso.vue'
import AppLayout from '@/components/AppLayout.vue'

const router    = useRouter()
const auth      = useAuthStore()
const motoStore = useMotoStore()

// ── Estado ───────────────────────────────────────────────────
const visao          = ref<VisaoMesResposta | null>(null)
const carregando     = ref(true)
const erroCarregar   = ref('')
const modalKmVisivel = ref(false)
const modalKmIniciarComOleo = ref(false)

const telemetriaMoto = ref<MotoHistoricoKmResumo | null>(null)
const carregandoTelemetria = ref(false)

type ModoPeriodo = 'HOJE' | 'SEMANA' | 'MES' | 'PERSONALIZADO'

const modoPeriodo = ref<ModoPeriodo>('HOJE')
const dataInicio  = ref('')
const dataFim     = ref('')

const kmRestantesOleo = computed(() => telemetriaMoto.value?.previsao_troca_oleo_km ?? null)
const diasRestantesOleo = computed(() => telemetriaMoto.value?.previsao_troca_oleo_dias ?? null)
const intervaloOleoConfigurado = computed(() => motoStore.motoAtiva?.intervalo_troca_oleo_km || 1500)
const alertaOleoUrgente = computed(() => kmRestantesOleo.value !== null && kmRestantesOleo.value <= 300)
const alertaOleoVencido = computed(() => kmRestantesOleo.value !== null && kmRestantesOleo.value <= 0)

// ── Dados derivados ───────────────────────────────────────────
const primeiroNome = computed(() => {
  const nome = auth.usuario?.nome ?? ''
  return nome.split(' ')[0].toUpperCase()
})

const motoAtiva = computed(() => motoStore.motoAtiva)

const nomeMoto = computed(() => {
  const m = motoAtiva.value
  if (!m) return '—'
  const marca  = m.marca_manual  ?? ''
  const modelo = m.modelo_manual ?? ''
  return [marca, modelo].filter(Boolean).join(' ') || '—'
})

// ── Dados financeiros ────────────────────────────────────────
const ganho   = computed(() => visao.value?.ganho?.total_periodo   ?? '0.00')
const despesa = computed(() => visao.value?.despesa?.total_periodo ?? '0.00')
const saldo   = computed(() => visao.value?.saldo_mes              ?? '0.00')

// ── Formatações ───────────────────────────────────────────────
function formatarReais(valor: string | number): string {
  const n = typeof valor === 'string' ? parseFloat(valor) : valor
  if (isNaN(n)) return 'R$ 0,00'
  return n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
}

const hojeFormatado = computed(() =>
  new Date().toLocaleDateString('pt-BR', {
    weekday: 'long', day: '2-digit', month: 'long',
  }).toUpperCase()
)

const saldoPositivo = computed(() => {
  const n = parseFloat(saldo.value)
  return isNaN(n) || n >= 0
})

const alertas = computed(() => visao.value?.resumo_executivo ?? [])

function alertaIcone(alerta: string): { icone: string; cor: string } {
  const txt = alerta.toLowerCase()
  if (
    txt.includes('critico') ||
    txt.includes('crítico') ||
    txt.includes('atenção') ||
    txt.includes('atencao') ||
    txt.includes('negativo') ||
    txt.includes('estourad') ||
    txt.includes('exige')
  ) {
    return { icone: 'warning', cor: 'text-amber-500' }
  }
  if (txt.includes('positivo') || txt.includes('melhor') || txt.includes('excelente')) {
    return { icone: 'trending_up', cor: 'text-emerald-500' }
  }
  return { icone: 'info', cor: 'text-primary-container' }
}

const totalLancamentosAprox = computed(() => {
  const g = parseFloat(visao.value?.ganho?.total_periodo ?? '0')
  const d = parseFloat(visao.value?.despesa?.total_periodo ?? '0')
  return (g > 0 || d > 0) ? 1 : 0
})

const tituloSaldo = computed(() => {
  if (modoPeriodo.value === 'HOJE') return 'SALDO DE HOJE'
  if (modoPeriodo.value === 'SEMANA') return 'SALDO DA SEMANA'
  if (modoPeriodo.value === 'PERSONALIZADO') return 'SALDO DO PERÍODO'
  return 'SALDO DO MÊS'
})

const faixaPeriodo = computed(() => {
  if (!dataInicio.value || !dataFim.value) return ''
  const inicio = formatarIsoParaBr(dataInicio.value)
  const fim    = formatarIsoParaBr(dataFim.value)
  return inicio === fim ? inicio : `${inicio} até ${fim}`
})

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

function obterInicioSemanaAtual(): Date {
  const hoje    = new Date()
  const inicio  = new Date(hoje)
  const diaSemana   = inicio.getDay()
  const deslocamento = diaSemana === 0 ? 6 : diaSemana - 1
  inicio.setDate(inicio.getDate() - deslocamento)
  return inicio
}

function obterFimSemanaAtual(): Date {
  const inicio = obterInicioSemanaAtual()
  const fim    = new Date(inicio)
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
    dataFim.value    = isoHoje
    carregar()
    return
  }

  if (modo === 'SEMANA') {
    dataInicio.value = formatarDataIso(obterInicioSemanaAtual())
    const fimSemana = obterFimSemanaAtual()
    dataFim.value    = formatarDataIso(fimSemana > hoje ? hoje : fimSemana)
    carregar()
    return
  }

  dataInicio.value = formatarDataIso(obterInicioMesAtual())
  const fimMes = obterFimMesAtual()
  dataFim.value    = formatarDataIso(fimMes > hoje ? hoje : fimMes)
  carregar()
}

function aplicarPeriodoPersonalizado(): void {
  if (!dataInicio.value || !dataFim.value) {
    erroCarregar.value = 'Selecione data de início e fim.'
    return
  }
  if (dataInicio.value > dataFim.value) {
    erroCarregar.value = 'Data inicial não pode ser maior que a data final.'
    return
  }
  modoPeriodo.value = 'PERSONALIZADO'
  carregar()
}

// ── Carregar dados ────────────────────────────────────────────
async function carregar() {
  carregando.value   = true
  erroCarregar.value = ''
  try {
    const motoId = motoAtiva.value?.id
    if (modoPeriodo.value === 'MES') {
      const inicioMes = obterInicioMesAtual()
      visao.value = await obterVisaoMes({
        ano: inicioMes.getFullYear(),
        mes: inicioMes.getMonth() + 1,
        motoUsuarioId: motoId,
      })
    } else {
      visao.value = await obterVisaoMes({
        dataInicio: dataInicio.value,
        dataFim:    dataFim.value,
        motoUsuarioId: motoId,
      })
    }
  } catch {
    erroCarregar.value = 'Não foi possível carregar os dados do período.'
  } finally {
    carregando.value = false
  }
}

async function carregarTelemetriaMoto() {
  if (!motoStore.motoAtiva?.id) {
    telemetriaMoto.value = null
    return
  }
  try {
    carregandoTelemetria.value = true
    telemetriaMoto.value = await obterHistoricoKm(motoStore.motoAtiva.id)
  } catch {
    telemetriaMoto.value = null
  } finally {
    carregandoTelemetria.value = false
  }
}

function abrirModalTrocaOleo() {
  modalKmIniciarComOleo.value = true
  modalKmVisivel.value = true
}

function abrirModalKmNormal() {
  modalKmIniciarComOleo.value = false
  modalKmVisivel.value = true
}

async function onKmSalvo() {
  await carregar()
  await carregarTelemetriaMoto()
}

const totalLancamentosConta = ref<number | null>(null)

async function verificarLancamentosConta() {
  try {
    const res = await listarLancamentos({ limite: 1 })
    totalLancamentosConta.value = res.total
    if (res.total > 0) {
      localStorage.setItem('gm_onboarding_dispensado', 'true')
    }
  } catch {
    // Falha de rede silenciosa
  }
}

onMounted(async () => {
  if (!motoStore.carregado) {
    await motoStore.carregarMotos()
  }
  carregarTelemetriaMoto()
  aplicarPeriodoRapido('HOJE')
  verificarLancamentosConta()
})
</script>

<template>
  <AppLayout>
    <div class="dashboard-page">

      <!-- Banners de Notificação no topo da Página Inicial -->
      <ConfirmarEmailBanner />
      <NotificacaoUsuarioFreeBanner />
      <GuiaPrimeiroAcesso
        v-if="totalLancamentosConta === null || totalLancamentosConta === 0"
        :total-lancamentos="totalLancamentosConta ?? totalLancamentosAprox"
      />

      <!-- ══ Cabeçalho da página ═════════════════════════════ -->
      <section class="page-header">
        <div>
          <p class="label-overline">{{ hojeFormatado }}</p>
          <h2 class="page-title">OLÁ, {{ primeiroNome }}</h2>
          <p v-if="nomeMoto !== '—'" class="moto-label">
            <span class="material-symbols-outlined text-xs align-middle">two_wheeler</span>
            {{ nomeMoto }}
          </p>
        </div>

        <!-- Card Odômetro (apenas se tiver moto) -->
        <div v-if="motoAtiva" class="odometer-card">
          <div class="flex items-center gap-2.5">
            <div class="w-9 h-9 bg-primary-container/10 flex items-center justify-center text-primary-container">
              <span class="material-symbols-outlined text-lg">speed</span>
            </div>
            <div>
              <p class="label-overline">ODÔMETRO ATUAL</p>
              <p class="font-headline font-black text-sm text-on-surface tracking-wide">
                {{ motoAtiva.km_atual.toLocaleString('pt-BR') }} KM
              </p>
            </div>
          </div>
          <button class="btn-km" @click="abrirModalKmNormal">
            <span class="material-symbols-outlined text-xs">edit</span>
            ATUALIZAR KM
          </button>
        </div>
      </section>

      <!-- ══ Notificação / Alerta de Troca de Óleo ═══════════ -->
      <section v-if="motoAtiva" class="mb-4">
        <!-- CASO 1: Usuário PRO (Alertas Inteligentes Ativos) -->
        <div
          v-if="auth.ehPro"
          class="rounded-xl border p-3.5 sm:p-4 shadow-sm transition-all"
          :class="alertaOleoVencido
            ? 'bg-red-500/15 border-red-500/40 text-red-100'
            : alertaOleoUrgente
              ? 'bg-amber-500/15 border-amber-500/40 text-amber-100'
              : 'bg-surface-container border-outline-variant/30 text-on-surface'"
        >
          <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
            <div class="flex items-start sm:items-center gap-3">
              <div
                class="w-9 h-9 rounded-lg flex items-center justify-center shrink-0 border"
                :class="alertaOleoVencido
                  ? 'bg-red-500/20 border-red-500/40 text-red-400'
                  : alertaOleoUrgente
                    ? 'bg-amber-500/20 border-amber-500/40 text-amber-400'
                    : 'bg-emerald-500/20 border-emerald-500/40 text-emerald-400'"
              >
                <span class="material-symbols-outlined text-lg">oil_barrel</span>
              </div>
              <div>
                <div class="flex items-center gap-2 mb-0.5">
                  <span
                    class="px-2 py-0.5 text-[9px] font-black uppercase rounded-full border"
                    :class="alertaOleoVencido
                      ? 'bg-red-500/30 text-red-200 border-red-500/50'
                      : alertaOleoUrgente
                        ? 'bg-amber-500/30 text-amber-200 border-amber-500/50'
                        : 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'"
                  >
                    PRO ⭐ {{ alertaOleoVencido ? 'CRÍTICO' : alertaOleoUrgente ? 'ALERTA DE MANUTENÇÃO' : 'MOTOR PROTEGIDO' }}
                  </span>
                  <span class="font-label text-[10px] uppercase tracking-wider opacity-70">
                    A cada {{ intervaloOleoConfigurado.toLocaleString('pt-BR') }} KM
                  </span>
                </div>

                <p v-if="kmRestantesOleo !== null && kmRestantesOleo <= 0" class="text-xs sm:text-sm font-headline font-bold text-red-300">
                  🚨 Troca de óleo VENCIDA há {{ Math.abs(kmRestantesOleo).toLocaleString('pt-BR') }} KM! Troque o óleo imediatamente para proteger o motor.
                </p>
                <p v-else-if="kmRestantesOleo !== null && alertaOleoUrgente" class="text-xs sm:text-sm font-headline font-bold text-amber-200">
                  ⚠️ Faltam apenas {{ kmRestantesOleo.toLocaleString('pt-BR') }} KM para a troca de óleo
                  <span v-if="diasRestantesOleo !== null" class="font-normal opacity-80">(~{{ diasRestantesOleo }} dias no seu ritmo)</span>.
                </p>
                <p v-else-if="kmRestantesOleo !== null" class="text-xs text-on-surface-variant">
                  Óleo em dia: restam <strong class="text-emerald-400">{{ kmRestantesOleo.toLocaleString('pt-BR') }} KM</strong> para a próxima revisão preventiva.
                </p>
                <p v-else class="text-xs text-on-surface-variant">
                  Registre a 1ª troca de óleo da moto para ativar as previsões automáticas de quilometragem.
                </p>
              </div>
            </div>

            <button
              v-if="kmRestantesOleo === null || alertaOleoUrgente"
              type="button"
              class="h-8 px-3 rounded-lg text-[10px] font-headline font-black uppercase tracking-wider flex items-center justify-center gap-1 shrink-0 w-full sm:w-auto cursor-pointer transition-all shadow-xs"
              :class="alertaOleoVencido
                ? 'bg-red-600 hover:bg-red-500 text-white'
                : 'bg-amber-500 hover:bg-amber-400 text-slate-950'"
              @click="abrirModalTrocaOleo"
            >
              <span class="material-symbols-outlined text-sm">oil_barrel</span>
              <span>Registrar Troca</span>
            </button>
          </div>
        </div>

        <!-- CASO 2: Usuário FREE (Incentivo PRO) -->
        <div
          v-else
          class="relative overflow-hidden rounded-xl border border-amber-500/30 bg-gradient-to-r from-amber-500/10 via-slate-900/90 to-slate-950 p-3.5 sm:p-4 shadow-sm"
        >
          <div class="relative z-10 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
            <div class="flex items-start sm:items-center gap-3">
              <div class="h-9 w-9 rounded-lg bg-amber-500/20 text-amber-300 border border-amber-500/30 flex items-center justify-center shrink-0">
                <span class="material-symbols-outlined text-lg">oil_barrel</span>
              </div>
              <div>
                <div class="flex items-center gap-2 mb-0.5">
                  <span class="rounded-full bg-amber-500/20 px-2 py-0.5 text-[9px] font-black uppercase text-amber-300 border border-amber-500/30">
                    EXCLUSIVO PRO ⭐
                  </span>
                  <span class="text-xs font-bold text-white uppercase tracking-tight">Alertas de Troca de Óleo</span>
                </div>
                <p class="text-[11px] sm:text-xs text-slate-300 leading-snug max-w-xl">
                  Evite quebras caras no motor! O Plano PRO calcula o ritmo do seu odômetro e avisa com antecedência o momento exato de trocar o óleo (a cada {{ intervaloOleoConfigurado.toLocaleString('pt-BR') }} KM).
                </p>
              </div>
            </div>

            <router-link
              to="/configuracoes?aba=PLANO"
              class="h-8 px-3 rounded-lg bg-gradient-to-r from-amber-400 to-yellow-500 text-slate-950 font-headline font-black text-[10px] uppercase shadow hover:from-amber-300 hover:to-yellow-400 transition-all flex items-center justify-center gap-1 shrink-0 w-full sm:w-auto"
            >
              <span>Ativar no PRO ⭐</span>
              <span class="material-symbols-outlined text-xs">arrow_forward</span>
            </router-link>
          </div>
        </div>
      </section>

      <!-- Modal atualizar KM -->
      <AtualizarKmModal
        :show="modalKmVisivel"
        :km-atual="motoAtiva?.km_atual ?? 0"
        :iniciar-com-troca-oleo="modalKmIniciarComOleo"
        @close="modalKmVisivel = false"
        @salvo="onKmSalvo"
      />

      <!-- ══ Grid Principal Desktop ══════════════════════════ -->
      <div class="dashboard-grid">

        <!-- ── Coluna Esquerda / Coluna única em mobile ─────── -->
        <div class="dashboard-col-main">

          <!-- Filtro de período -->
          <section class="card-section">
            <p class="label-overline">PERÍODO DA VISÃO</p>

            <div class="period-tabs">
              <button
                class="period-tab"
                :class="{ 'period-tab--active': modoPeriodo === 'HOJE' }"
                @click="aplicarPeriodoRapido('HOJE')"
              >HOJE</button>
              <button
                class="period-tab"
                :class="{ 'period-tab--active': modoPeriodo === 'SEMANA' }"
                @click="aplicarPeriodoRapido('SEMANA')"
              >SEMANA</button>
              <button
                class="period-tab"
                :class="{ 'period-tab--active': modoPeriodo === 'MES' }"
                @click="aplicarPeriodoRapido('MES')"
              >MÊS</button>
            </div>

            <div class="custom-period">
              <p class="label-overline">PERSONALIZADO</p>
              <div class="grid grid-cols-2 gap-2">
                <AppDateInput v-model="dataInicio" tone="system" :disable-future="true" :max="dataFim || undefined" />
                <AppDateInput v-model="dataFim" tone="system" :disable-future="true" :min="dataInicio || undefined" />
              </div>
              <button class="btn-apply" @click="aplicarPeriodoPersonalizado">
                <span class="material-symbols-outlined text-sm">check_circle</span>
                APLICAR PERÍODO
              </button>
            </div>
          </section>

          <!-- Erro de carregamento -->
          <div v-if="erroCarregar" class="error-banner">
            <span class="material-symbols-outlined text-sm">warning</span>
            {{ erroCarregar }}
          </div>

          <!-- Skeleton -->
          <template v-if="carregando && !visao">
            <div class="space-y-4 animate-pulse">
              <div class="h-32 bg-surface-container-low" />
              <div class="grid grid-cols-2 gap-3">
                <div class="h-20 bg-surface-container-low" />
                <div class="h-20 bg-surface-container-low" />
              </div>
            </div>
          </template>

          <template v-else>
            <!-- ── Card principal: Saldo ──────────────────── -->
            <div class="saldo-card">
              <div class="saldo-card__glow" />
              <p class="label-overline">{{ tituloSaldo }}</p>
              <p v-if="faixaPeriodo" class="label-overline">{{ faixaPeriodo }}</p>
              <div class="flex items-baseline gap-2 mt-1">
                <span
                  class="font-headline font-black text-5xl leading-none"
                  :class="saldoPositivo ? 'text-primary-container' : 'text-secondary'"
                >
                  {{ formatarReais(saldo) }}
                </span>
              </div>
              <div
                class="mt-3 flex items-center gap-1.5 text-[9px] font-label font-bold"
                :class="saldoPositivo ? 'text-primary-container' : 'text-secondary'"
              >
                <span class="material-symbols-outlined text-sm">
                  {{ saldoPositivo ? 'trending_up' : 'trending_down' }}
                </span>
                <span>{{ saldoPositivo ? 'SALDO POSITIVO' : 'SALDO NEGATIVO' }}</span>
              </div>
            </div>

            <!-- ── Link histórico ────────────────────────── -->
            <button class="historico-link" @click="router.push({ name: 'historico' })">
              <div class="flex items-center gap-3">
                <span class="material-symbols-outlined text-primary-container">analytics</span>
                <span class="font-label text-xs font-bold tracking-[0.2em] uppercase">HISTÓRICO DETALHADO</span>
              </div>
              <span class="material-symbols-outlined text-on-surface-variant text-sm">chevron_right</span>
            </button>

            <!-- ── Métricas: Ganhos / Despesas ───────────── -->
            <div class="metrics-grid">
              <div class="metric-card">
                <p class="label-overline">GANHOS</p>
                <p class="font-headline font-bold text-lg text-on-surface">{{ formatarReais(ganho) }}</p>
              </div>
              <div class="metric-card">
                <p class="label-overline">DESPESAS</p>
                <p class="font-headline font-bold text-lg text-secondary">{{ formatarReais(despesa) }}</p>
              </div>
            </div>
          </template>
        </div>

        <!-- ── Coluna Direita: Ações + Alertas (desktop) ─── -->
        <div class="dashboard-col-side">

          <!-- Ações rápidas -->
          <section class="card-section">
            <p class="label-overline">AÇÕES RÁPIDAS</p>
            <div class="actions-grid">
              <!-- Lançar Ganho -->
              <button class="action-card action-card--ganho" @click="router.push({ name: 'lancar' })">
                <div class="action-card__icon action-card__icon--ganho">
                  <span class="material-symbols-outlined text-2xl">add_circle</span>
                </div>
                <div class="action-card__text">
                  <span class="action-card__title">LANÇAR GANHO</span>
                  <span class="action-card__sub">Corrida, entrega...</span>
                </div>
              </button>

              <!-- Lançar Despesa -->
              <button
                class="action-card action-card--despesa"
                @click="router.push({ name: 'lancar', query: { tipo: 'DESPESA' } })"
              >
                <div class="action-card__icon action-card__icon--despesa">
                  <span class="material-symbols-outlined text-2xl">remove_circle</span>
                </div>
                <div class="action-card__text">
                  <span class="action-card__title">LANÇAR DESPESA</span>
                  <span class="action-card__sub">Gasolina, manutenção...</span>
                </div>
              </button>
            </div>
          </section>

          <!-- Alertas e Insights -->
          <div v-if="alertas.length" class="alerts-card">
            <p class="label-overline text-on-surface-variant">RESUMO & ALERTAS DO PERÍODO</p>
            <ul class="space-y-2 mt-2">
              <li
                v-for="(alerta, i) in alertas"
                :key="i"
                class="flex items-start gap-2 text-xs text-on-surface font-body leading-snug"
              >
                <span
                  class="material-symbols-outlined text-sm mt-0.5 flex-shrink-0"
                  :class="alertaIcone(alerta).cor"
                >{{ alertaIcone(alerta).icone }}</span>
                <span>{{ alerta }}</span>
              </li>
            </ul>
          </div>
        </div>

      </div>
    </div>
  </AppLayout>
</template>

<style scoped>
/* ─── Page wrapper ───────────────────────────────────────── */
.dashboard-page {
  padding: 1.5rem 1.25rem;
  padding-bottom: 7rem; /* espaço para bottom nav mobile */
  max-width: 100%;
}

@media (min-width: 1024px) {
  .dashboard-page {
    padding: 2rem 2.5rem;
    padding-bottom: 2rem; /* sem bottom nav */
  }
}

/* ─── Cabeçalho da página ────────────────────────────────── */
.page-header {
  margin-bottom: 1.5rem;
}

@media (min-width: 640px) {
  .page-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1rem;
  }
}

.page-title {
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 900;
  font-size: 1.875rem;
  line-height: 1.1;
  text-transform: uppercase;
  letter-spacing: -0.02em;
  color: rgb(var(--color-on-surface));
}

.moto-label {
  font-size: 10px;
  color: rgb(var(--color-primary-container));
  letter-spacing: 0.15em;
  text-transform: uppercase;
  font-weight: 700;
  margin-top: 0.25rem;
}

.label-overline {
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.25em;
  text-transform: uppercase;
  color: rgb(var(--color-on-surface-variant));
  margin-bottom: 0.25rem;
}

/* ─── Odômetro card ──────────────────────────────────────── */
.odometer-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: rgb(var(--color-surface-container));
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  border: 1px solid rgb(var(--color-primary-container) / 0.3);
  margin-top: 0.75rem;
  gap: 1rem;
}

@media (min-width: 640px) {
  .odometer-card {
    margin-top: 0;
    min-width: 280px;
  }
}

/* ─── Alertas ────────────────────────────────────────────── */
.alerts-card {
  background: rgb(var(--color-surface-container-lowest));
  padding: 1.25rem;
  border-radius: 0.75rem;
  border: 1px solid rgb(var(--color-secondary) / 0.3);
}

.btn-km {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  padding: 0.375rem 0.75rem;
  background: rgb(var(--color-primary-container) / 0.1);
  border: 1px solid rgb(var(--color-primary-container) / 0.3);
  color: rgb(var(--color-primary-container));
  font-size: 10px;
  font-weight: 900;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  cursor: pointer;
  transition: all 0.15s;
}

.btn-km:hover {
  background: rgb(var(--color-primary-container));
  color: rgb(var(--color-on-primary-fixed));
}

/* ─── Dashboard grid (2 colunas em desktop) ──────────────── */
.dashboard-grid {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

@media (min-width: 1024px) {
  .dashboard-grid {
    display: grid;
    grid-template-columns: 1fr 380px;
    gap: 2rem;
    align-items: start;
  }
}

.dashboard-col-main,
.dashboard-col-side {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

/* ─── Card section genérico ──────────────────────────────── */
.card-section {
  background: rgb(var(--color-surface-container));
  padding: 1.25rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

/* ─── Period tabs ────────────────────────────────────────── */
.period-tabs {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.5rem;
}

.period-tab {
  padding: 0.625rem;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  border: 1px solid rgb(var(--color-outline-variant));
  cursor: pointer;
  transition: all 0.15s;
  background: rgb(var(--color-surface));
  color: rgb(var(--color-on-surface-variant));
}

.period-tab:hover {
  background: rgb(var(--color-surface-variant));
  color: rgb(var(--color-on-surface));
}

.period-tab--active {
  background: rgb(var(--color-primary-container));
  color: rgb(var(--color-on-primary-fixed));
  border-color: rgb(var(--color-primary-container));
  font-weight: 900;
}

.custom-period {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.btn-apply {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.375rem;
  width: 100%;
  padding: 0.625rem;
  background: rgb(var(--color-surface));
  border: 1px solid rgb(var(--color-outline));
  color: rgb(var(--color-on-surface));
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  cursor: pointer;
  transition: all 0.15s;
}

.btn-apply:hover {
  background: rgb(var(--color-surface-variant));
}

/* ─── Erro ───────────────────────────────────────────────── */
.error-banner {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: rgb(var(--color-error-container));
  color: rgb(var(--color-on-error-container));
  padding: 0.75rem 1rem;
  font-size: 12px;
}

/* ─── Card de Saldo ──────────────────────────────────────── */
.saldo-card {
  background: rgb(var(--color-surface-container-low));
  padding: 1.25rem;
  position: relative;
  overflow: hidden;
}

.saldo-card__glow {
  position: absolute;
  top: -5rem;
  right: -5rem;
  width: 10rem;
  height: 10rem;
  background: rgb(var(--color-primary-container) / 0.1);
  border-radius: 50%;
  filter: blur(2rem);
  pointer-events: none;
}

/* ─── Link histórico ─────────────────────────────────────── */
.historico-link {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  padding: 1rem;
  background: rgb(var(--color-surface-container));
  border: 1px solid rgb(var(--color-outline-variant));
  cursor: pointer;
  transition: all 0.15s;
}

.historico-link:hover {
  background: rgb(var(--color-surface-container-high));
}

/* ─── Métricas ───────────────────────────────────────────── */
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.75rem;
}

.metric-card {
  background: rgb(var(--color-surface-container));
  padding: 1rem;
}

/* ─── Ações rápidas ──────────────────────────────────────── */
.actions-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.625rem;
}

.action-card {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: rgb(var(--color-surface));
  border: 2px solid rgb(var(--color-outline-variant));
  padding: 0.75rem 0.625rem;
  cursor: pointer;
  transition: all 0.2s;
  text-align: left;
  min-width: 0;
  width: 100%;
}

.action-card--ganho:hover {
  border-color: rgb(var(--color-primary-container));
}

.action-card--despesa:hover {
  border-color: rgb(var(--color-secondary));
}

.action-card--manutencao:hover {
  border-color: rgb(var(--color-tertiary));
}

.action-card:active {
  transform: scale(0.97);
}

.action-card__icon {
  width: 2.25rem;
  height: 2.25rem;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: transform 0.2s;
}

.action-card:hover .action-card__icon {
  transform: scale(1.05);
}

.action-card__icon--ganho {
  background: rgb(var(--color-primary-container));
  color: rgb(var(--color-on-primary-fixed));
}

.action-card__icon--despesa {
  background: rgb(var(--color-secondary));
  color: rgb(var(--color-on-secondary));
}

.action-card__icon--manutencao {
  background: rgb(var(--color-tertiary));
  color: rgb(var(--color-on-tertiary));
}

.action-card__text {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-width: 0;
  flex: 1;
}

.action-card__title {
  font-size: 10.5px;
  font-weight: 900;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: rgb(var(--color-on-surface));
  white-space: normal;
  line-height: 1.15;
}

.action-card__sub {
  font-size: 9px;
  color: rgb(var(--color-on-surface-variant));
  text-transform: uppercase;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-top: 2px;
}

/* ─── Alertas ────────────────────────────────────────────── */
.alerts-card {
  background: rgb(var(--color-surface-container-lowest));
  padding: 1.25rem;
  border-radius: 0.75rem;
  border: 1px solid rgb(var(--color-outline-variant) / 0.5);
}
</style>
