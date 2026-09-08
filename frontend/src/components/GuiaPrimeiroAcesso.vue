<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useMotoStore } from '@/stores/moto'

const props = defineProps<{
  totalLancamentos?: number
}>()

const router = useRouter()
const motoStore = useMotoStore()

const dispensado = ref(false)
const extratoConsultado = ref(false)

onMounted(() => {
  dispensado.value = localStorage.getItem('gm_onboarding_dispensado') === 'true'
  extratoConsultado.value = localStorage.getItem('gm_extrato_consultado') === 'true'
  if (contaJaConfigurada.value) {
    localStorage.setItem('gm_onboarding_dispensado', 'true')
  }
})

function dispensarGuia() {
  dispensado.value = true
  localStorage.setItem('gm_onboarding_dispensado', 'true')
}

// 1. Passo Moto
const passoMotoConcluido = computed(() => !!motoStore.motoAtiva)

// 2. Passo Lançamento
const passoLancamentoConcluido = computed(() => (props.totalLancamentos ?? 0) > 0)

// 3. Passo Extrato / Histórico (se o usuário já tem lançamentos ou já consultou o extrato)
const passoExtratoConcluido = computed(() => extratoConsultado.value || (props.totalLancamentos ?? 0) > 0)

// Progresso total
const passosConcluidos = computed(() => {
  let count = 0
  if (passoMotoConcluido.value) count++
  if (passoLancamentoConcluido.value) count++
  if (passoExtratoConcluido.value) count++
  return count
})

const progressoPorcentagem = computed(() => Math.round((passosConcluidos.value / 3) * 100))
const tudoConcluido = computed(() => passosConcluidos.value === 3)

// Conta já configurada e ativa (possui moto e já possui lançamentos)
const contaJaConfigurada = computed(() => passoMotoConcluido.value && passoLancamentoConcluido.value)

// Se tudo estiver concluído, se a conta já é estabelecida ou se o usuário dispensou, não mostra
const visivel = computed(() => !dispensado.value && !tudoConcluido.value && !contaJaConfigurada.value)
</script>

<template>
  <div
    v-if="visivel"
    class="relative overflow-hidden rounded-2xl border transition-all duration-300"
    :class="tudoConcluido
      ? 'bg-gradient-to-r from-emerald-950/40 via-surface-container to-emerald-950/30 border-emerald-500/40'
      : 'bg-surface-container-low border-primary-container/30'"
  >
    <!-- Background Decorativo -->
    <div class="absolute -right-10 -bottom-10 opacity-5 pointer-events-none">
      <span class="material-symbols-outlined text-[160px] text-primary-container">two_wheeler</span>
    </div>

    <div class="relative z-10 p-5 space-y-4">
      <!-- Topo do Card -->
      <div class="flex items-start justify-between gap-3">
        <div class="space-y-1">
          <div class="flex items-center gap-2">
            <span class="px-2 py-0.5 rounded text-[9px] font-black tracking-widest uppercase"
              :class="tudoConcluido ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' : 'bg-primary-container/20 text-primary-container border border-primary-container/30'">
              {{ tudoConcluido ? 'Jornada Pronta' : 'Primeiros Passos' }}
            </span>
            <span class="text-xs font-mono text-on-surface-variant font-bold">
              {{ passosConcluidos }} de 3 concluídos ({{ progressoPorcentagem }}%)
            </span>
          </div>
          <h3 class="text-base sm:text-lg font-headline font-black text-on-surface uppercase">
            {{ tudoConcluido ? 'Tudo pronto para acelerar!' : 'Configure sua conta em 3 passos' }}
          </h3>
          <p class="text-xs text-on-surface-variant">
            {{ tudoConcluido
              ? 'Você completou as etapas essenciais. Seus relatórios e médias já estão funcionando.'
              : 'Complete essas etapas para ter controle real sobre o que entra e sai no seu dia.'
            }}
          </p>
        </div>

        <button
          type="button"
          class="w-7 h-7 rounded-full bg-surface-container hover:bg-surface-container-high text-on-surface-variant hover:text-on-surface flex items-center justify-center transition-colors"
          title="Dispensar guia"
          @click="dispensarGuia"
        >
          <span class="material-symbols-outlined text-base">close</span>
        </button>
      </div>

      <!-- Barra de Progresso -->
      <div class="w-full h-1.5 bg-surface-container rounded-full overflow-hidden">
        <div
          class="h-full transition-all duration-500 rounded-full"
          :class="tudoConcluido ? 'bg-emerald-400' : 'bg-primary-container'"
          :style="{ width: `${progressoPorcentagem}%` }"
        ></div>
      </div>

      <!-- Itens do Checklist -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-3 pt-1">
        <!-- Passo 1: Moto -->
        <div
          class="p-3.5 rounded-xl border flex flex-col justify-between gap-3 transition-all"
          :class="passoMotoConcluido
            ? 'bg-emerald-500/5 border-emerald-500/20'
            : 'bg-surface-container border-outline-variant/40 hover:border-primary-container/40'"
        >
          <div class="flex items-start gap-2.5">
            <span
              class="material-symbols-outlined text-lg"
              :class="passoMotoConcluido ? 'text-emerald-400' : 'text-on-surface-variant/60'"
            >
              {{ passoMotoConcluido ? 'check_circle' : 'radio_button_unchecked' }}
            </span>
            <div>
              <p class="text-xs font-bold text-on-surface" :class="{ 'line-through opacity-70': passoMotoConcluido }">
                1. Cadastrar sua Moto
              </p>
              <p class="text-[11px] text-on-surface-variant mt-0.5">
                {{ passoMotoConcluido ? 'Moto vinculada com odômetro ativo' : 'Informe placa ou modelo e KM inicial' }}
              </p>
            </div>
          </div>
          <button
            v-if="!passoMotoConcluido"
            type="button"
            class="h-8 w-full bg-primary-container text-on-primary-fixed font-label text-[10px] font-bold tracking-widest uppercase rounded flex items-center justify-center gap-1 hover:brightness-110 active:scale-98 transition-all"
            @click="router.push({ name: 'vincular-moto' })"
          >
            <span>Vincular</span>
            <span class="material-symbols-outlined text-xs">arrow_forward</span>
          </button>
        </div>

        <!-- Passo 2: Lançamento -->
        <div
          class="p-3.5 rounded-xl border flex flex-col justify-between gap-3 transition-all"
          :class="passoLancamentoConcluido
            ? 'bg-emerald-500/5 border-emerald-500/20'
            : 'bg-surface-container border-outline-variant/40 hover:border-primary-container/40'"
        >
          <div class="flex items-start gap-2.5">
            <span
              class="material-symbols-outlined text-lg"
              :class="passoLancamentoConcluido ? 'text-emerald-400' : 'text-on-surface-variant/60'"
            >
              {{ passoLancamentoConcluido ? 'check_circle' : 'radio_button_unchecked' }}
            </span>
            <div>
              <p class="text-xs font-bold text-on-surface" :class="{ 'line-through opacity-70': passoLancamentoConcluido }">
                2. Registrar 1º Lançamento
              </p>
              <p class="text-[11px] text-on-surface-variant mt-0.5">
                {{ passoLancamentoConcluido ? 'Ganhos ou despesas registrados' : 'Lance sua 1ª corrida ou gasto de rua' }}
              </p>
            </div>
          </div>
          <button
            v-if="!passoLancamentoConcluido"
            type="button"
            class="h-8 w-full bg-primary-container text-on-primary-fixed font-label text-[10px] font-bold tracking-widest uppercase rounded flex items-center justify-center gap-1 hover:brightness-110 active:scale-98 transition-all"
            @click="router.push({ name: 'lancar' })"
          >
            <span>Lançar</span>
            <span class="material-symbols-outlined text-xs">arrow_forward</span>
          </button>
        </div>

        <!-- Passo 3: Acompanhar no Histórico -->
        <div
          class="p-3.5 rounded-xl border flex flex-col justify-between gap-3 transition-all"
          :class="passoExtratoConcluido
            ? 'bg-emerald-500/5 border-emerald-500/20'
            : 'bg-surface-container border-outline-variant/40 hover:border-primary-container/40'"
        >
          <div class="flex items-start gap-2.5">
            <span
              class="material-symbols-outlined text-lg"
              :class="passoExtratoConcluido ? 'text-emerald-400' : 'text-on-surface-variant/60'"
            >
              {{ passoExtratoConcluido ? 'check_circle' : 'radio_button_unchecked' }}
            </span>
            <div>
              <p class="text-xs font-bold text-on-surface" :class="{ 'line-through opacity-70': passoExtratoConcluido }">
                3. Acompanhar no Histórico
              </p>
              <p class="text-[11px] text-on-surface-variant mt-0.5">
                {{ passoExtratoConcluido ? 'Histórico e saldo diário explorados' : 'Consulte seu lucro real e médias por KM' }}
              </p>
            </div>
          </div>
          <button
            v-if="!passoExtratoConcluido"
            type="button"
            class="h-8 w-full bg-primary-container text-on-primary-fixed font-label text-[10px] font-bold tracking-widest uppercase rounded flex items-center justify-center gap-1 hover:brightness-110 active:scale-98 transition-all"
            @click="router.push({ name: 'historico' })"
          >
            <span>Ver Extrato</span>
            <span class="material-symbols-outlined text-xs">arrow_forward</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
