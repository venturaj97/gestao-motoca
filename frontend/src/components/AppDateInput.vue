<script setup lang="ts">
import { ref, computed } from 'vue'

const props = withDefaults(
  defineProps<{
    modelValue: string
    tone?: 'system' | 'despesa' | 'ganho'
    min?: string
    max?: string
    disableFuture?: boolean
    placeholder?: string
  }>(),
  {
    tone: 'system',
    disableFuture: false,
    placeholder: 'DD/MM/AA',
  }
)

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
}>()

const modalAberto = ref(false)
const inputNativeRef = ref<HTMLInputElement | null>(null)

function formatarDataIso(d: Date): string {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const dia = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${dia}`
}

const hojeIso = formatarDataIso(new Date())

// Formata ISO YYYY-MM-DD para DD/MM/AA (ano com 2 dígitos)
const dataExibicao = computed(() => {
  if (!props.modelValue) return ''
  const parts = props.modelValue.split('-')
  if (parts.length !== 3) return props.modelValue
  const [ano, mes, dia] = parts
  const ano2 = ano.length === 4 ? ano.slice(2) : ano
  return `${dia}/${mes}/${ano2}`
})

// Estado de navegação do calendário no Modal
const hoje = new Date()
const anoAtual = hoje.getFullYear()
const mesAtual = hoje.getMonth() // 0-11

const anoVisualizacao = ref(anoAtual)
const mesVisualizacao = ref(mesAtual)

const nomesMeses = [
  'Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
  'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'
]

const nomesDiasSemana = ['D', 'S', 'T', 'Q', 'Q', 'S', 'S']

function sincronizarVisualizacao() {
  if (props.modelValue && props.modelValue.includes('-')) {
    const [y, m] = props.modelValue.split('-').map(Number)
    if (y && m) {
      anoVisualizacao.value = y
      mesVisualizacao.value = m - 1
      return
    }
  }
  anoVisualizacao.value = anoAtual
  mesVisualizacao.value = mesAtual
}

function abrirModal() {
  sincronizarVisualizacao()
  modalAberto.value = true
}

function fecharModal() {
  modalAberto.value = false
}

// Tentativa de abrir o seletor nativo no desktop se suportado
function abrirPickerOuModal() {
  if (inputNativeRef.value && 'showPicker' in inputNativeRef.value) {
    try {
      inputNativeRef.value.showPicker()
      return
    } catch {
      // Fallback para o modal se o picker nativo falhar ou for bloqueado
    }
  }
  abrirModal()
}

function mesAnterior() {
  if (mesVisualizacao.value === 0) {
    mesVisualizacao.value = 11
    anoVisualizacao.value--
  } else {
    mesVisualizacao.value--
  }
}

function proximoMes() {
  if (mesVisualizacao.value === 11) {
    mesVisualizacao.value = 0
    anoVisualizacao.value++
  } else {
    mesVisualizacao.value++
  }
}

// Converte ano e mês para a grade de dias
const diasCalendario = computed(() => {
  const y = anoVisualizacao.value
  const m = mesVisualizacao.value
  const primeiroDiaSemana = new Date(y, m, 1).getDay()
  const totalDiasMes = new Date(y, m + 1, 0).getDate()

  const dias = []
  // Espaços vazios
  for (let i = 0; i < primeiroDiaSemana; i++) {
    dias.push({ dia: null, iso: '' })
  }
  // Dias do mês
  for (let d = 1; d <= totalDiasMes; d++) {
    const mesStr = String(m + 1).padStart(2, '0')
    const diaStr = String(d).padStart(2, '0')
    const iso = `${y}-${mesStr}-${diaStr}`
    dias.push({ dia: d, iso })
  }
  return dias
})

const maxEfetivo = computed(() => {
  if (props.disableFuture) {
    if (props.max && props.max < hojeIso) return props.max
    return hojeIso
  }
  return props.max
})

function ehDataDesabilitada(iso: string) {
  if (!iso) return true
  if (props.min && iso < props.min) return true
  if (maxEfetivo.value && iso > maxEfetivo.value) return true
  return false
}

function selecionarData(iso: string) {
  if (!iso || ehDataDesabilitada(iso)) return
  emit('update:modelValue', iso)
  fecharModal()
}

// Atalhos rápidos
function selecionarHoje() {
  const y = hoje.getFullYear()
  const m = String(hoje.getMonth() + 1).padStart(2, '0')
  const d = String(hoje.getDate()).padStart(2, '0')
  selecionarData(`${y}-${m}-${d}`)
}

function selecionarOntem() {
  const d = new Date()
  d.setDate(d.getDate() - 1)
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const diaStr = String(d.getDate()).padStart(2, '0')
  selecionarData(`${y}-${m}-${diaStr}`)
}

function selecionarMesPassado() {
  const d = new Date()
  d.setMonth(d.getMonth() - 1)
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  anoVisualizacao.value = y
  mesVisualizacao.value = d.getMonth()
  selecionarData(`${y}-${m}-01`)
}

function selecionarEsteMes() {
  const y = hoje.getFullYear()
  const m = String(hoje.getMonth() + 1).padStart(2, '0')
  anoVisualizacao.value = y
  mesVisualizacao.value = hoje.getMonth()
  selecionarData(`${y}-${m}-01`)
}

function onNativeInput(e: Event) {
  const val = (e.target as HTMLInputElement).value
  if (val) {
    emit('update:modelValue', val)
  }
}
</script>

<template>
  <div class="relative w-full">
    <!-- Campo Visual de Data (com formato DD/MM/AA) -->
    <div
      class="app-date-field group cursor-pointer flex items-center justify-between w-full bg-white dark:bg-background border border-outline-variant hover:border-primary-container px-2.5 py-2 text-xs text-on-surface font-semibold shadow-2xs transition-colors rounded-lg"
      @click="abrirPickerOuModal"
    >
      <span class="font-mono tracking-wider font-bold">
        {{ dataExibicao || placeholder }}
      </span>
      <span
        class="material-symbols-outlined text-base transition-transform group-hover:scale-110"
        :class="tone === 'despesa' ? 'text-secondary' : 'text-primary-container'"
      >
        calendar_month
      </span>
    </div>

    <!-- Input Nativo Oculto (compatibilidade e acessibilidade) -->
    <input
      ref="inputNativeRef"
      type="date"
      :value="modelValue"
      :min="min"
      :max="maxEfetivo"
      class="sr-only"
      tabindex="-1"
      @input="onNativeInput"
    />

    <!-- MODAL DE SELEÇÃO DE DATA -->
    <Teleport to="body">
      <Transition name="fade">
        <div
          v-if="modalAberto"
          class="fixed inset-0 z-50 flex items-center justify-center p-3 bg-slate-950/80 backdrop-blur-sm"
          @click.self="fecharModal"
        >
          <div class="w-full max-w-sm bg-surface-container-low border border-outline-variant/30 rounded-2xl p-4 shadow-2xl overflow-hidden animate-in fade-in zoom-in-95 duration-150">
            <!-- Cabeçalho do Modal -->
            <div class="flex items-center justify-between pb-3 mb-3 border-b border-outline-variant/20">
              <div class="flex items-center gap-2">
                <span class="material-symbols-outlined text-primary-container text-xl">event</span>
                <div>
                  <h3 class="text-xs font-headline font-black text-on-surface uppercase tracking-wider">
                    Selecionar Data
                  </h3>
                  <p class="text-[11px] font-mono text-primary-container font-bold">
                    {{ dataExibicao || 'Nenhuma data' }}
                  </p>
                </div>
              </div>
              <button
                class="p-1 rounded-lg text-on-surface-variant hover:text-on-surface hover:bg-surface-container transition-colors"
                @click="fecharModal"
              >
                <span class="material-symbols-outlined text-xl">close</span>
              </button>
            </div>

            <!-- Atalhos Rápidos -->
            <div class="grid grid-cols-4 gap-1.5 mb-3 font-mono text-[10px]">
              <button
                class="py-1.5 px-1 rounded-lg bg-surface-container hover:bg-surface-container-high text-on-surface font-bold transition-colors text-center border border-outline-variant/20"
                @click="selecionarHoje"
              >
                Hoje
              </button>
              <button
                class="py-1.5 px-1 rounded-lg bg-surface-container hover:bg-surface-container-high text-on-surface font-bold transition-colors text-center border border-outline-variant/20"
                @click="selecionarOntem"
              >
                Ontem
              </button>
              <button
                class="py-1.5 px-1 rounded-lg bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 font-bold transition-colors text-center border border-emerald-500/30"
                @click="selecionarMesPassado"
              >
                Mês Pas.
              </button>
              <button
                class="py-1.5 px-1 rounded-lg bg-primary-container/10 hover:bg-primary-container/20 text-primary-container font-bold transition-colors text-center border border-primary-container/30"
                @click="selecionarEsteMes"
              >
                Este Mês
              </button>
            </div>

            <!-- Controle do Mês / Ano -->
            <div class="flex items-center justify-between bg-surface-container p-2 rounded-xl mb-3 border border-outline-variant/20">
              <button
                class="p-1.5 rounded-lg hover:bg-surface-container-high text-on-surface transition-colors"
                title="Mês Anterior"
                @click="mesAnterior"
              >
                <span class="material-symbols-outlined text-lg">chevron_left</span>
              </button>
              <div class="text-center font-headline font-bold text-xs text-on-surface flex items-center gap-1.5">
                <span>{{ nomesMeses[mesVisualizacao] }}</span>
                <span class="text-primary-container font-mono">'{{ String(anoVisualizacao).slice(2) }}</span>
              </div>
              <button
                class="p-1.5 rounded-lg hover:bg-surface-container-high text-on-surface transition-colors"
                title="Próximo Mês"
                @click="proximoMes"
              >
                <span class="material-symbols-outlined text-lg">chevron_right</span>
              </button>
            </div>

            <!-- Grade de Dias da Semana -->
            <div class="grid grid-cols-7 gap-1 text-center font-mono text-[10px] font-bold text-on-surface-variant mb-1">
              <div v-for="(diaSem, idx) in nomesDiasSemana" :key="idx" class="py-1">
                {{ diaSem }}
              </div>
            </div>

            <!-- Grade de Dias do Mês -->
            <div class="grid grid-cols-7 gap-1 text-center font-mono text-xs mb-3">
              <div
                v-for="(item, index) in diasCalendario"
                :key="index"
                class="aspect-square flex items-center justify-center"
              >
                <button
                  v-if="item.dia"
                  class="w-8 h-8 rounded-lg flex items-center justify-center transition-all font-semibold"
                  :class="[
                    item.iso === modelValue
                      ? 'bg-primary-container text-slate-950 font-black shadow-md scale-105'
                      : 'hover:bg-surface-container-high text-on-surface',
                    ehDataDesabilitada(item.iso) ? 'opacity-30 cursor-not-allowed' : 'cursor-pointer active:scale-95'
                  ]"
                  :disabled="ehDataDesabilitada(item.iso)"
                  @click="selecionarData(item.iso)"
                >
                  {{ item.dia }}
                </button>
              </div>
            </div>

            <!-- Rodapé com Fechar -->
            <div class="pt-2 border-t border-outline-variant/20 flex justify-end">
              <button
                class="px-4 py-1.5 rounded-lg bg-surface-container-high hover:bg-surface-container-highest text-on-surface text-xs font-bold transition-colors"
                @click="fecharModal"
              >
                Concluído
              </button>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.15s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
