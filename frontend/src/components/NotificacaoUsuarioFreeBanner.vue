<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { estaDispensado, dispensarPorDias } from '@/utils/snooze'

const CHAVE_SNOOZE = 'gm_snooze_aviso_pro'

const emit = defineEmits<{
  (e: 'dispensado'): void
}>()

const router = useRouter()
const authStore = useAuthStore()

const dispensado = ref(estaDispensado(CHAVE_SNOOZE))

function fecharNotificacao() {
  dispensarPorDias(CHAVE_SNOOZE, 7)
  dispensado.value = true
  emit('dispensado')
}

function irParaPlanos() {
  router.push({ name: 'configuracoes', query: { aba: 'PLANO' } })
}

// Caso 1: Usuário em período de teste com 3 dias ou menos para terminar
const trialTerminando = computed(() => {
  if (!authStore.usuario) return false
  const status = authStore.statusAssinatura
  if (!status?.em_trial) return false
  return (status.dias_trial_restantes ?? 0) <= 3
})

// Caso 2: Usuário FREE (trial já expirou e não assinou plano pago)
const usuarioFreeExpirado = computed(() => {
  if (!authStore.usuario) return false
  return !authStore.ehPro
})

// Exibição estritamente exclusiva: apenas um dos dois ou nenhum
const deveExibir = computed(() => {
  if (dispensado.value) return false
  return trialTerminando.value || usuarioFreeExpirado.value
})

const diasRestantes = computed(() => authStore.statusAssinatura?.dias_trial_restantes ?? 0)
</script>

<template>
  <div v-if="deveExibir" class="mb-3">
    <div
      class="relative overflow-hidden rounded-xl border px-3 py-2 sm:px-4 shadow-sm backdrop-blur-md flex items-center justify-between gap-2.5 min-h-[42px] transition-all"
      :class="trialTerminando
        ? 'border-amber-500/35 bg-gradient-to-r from-amber-500/15 via-slate-900/90 to-slate-950'
        : 'border-primary-container/30 bg-gradient-to-r from-primary-container/10 via-slate-900/90 to-slate-950'"
    >
      <!-- Conteúdo do Banner: Ícone + Badge + Texto -->
      <div class="flex items-center gap-2.5 min-w-0 flex-1">
        <span
          class="material-symbols-outlined text-lg flex-shrink-0"
          :class="trialTerminando ? 'text-amber-400' : 'text-primary-container'"
        >
          {{ trialTerminando ? 'hourglass_top' : 'workspace_premium' }}
        </span>

        <div class="flex items-center gap-2 min-w-0">
          <span
            class="rounded px-1.5 py-0.5 text-[9px] font-headline font-bold uppercase tracking-wider shrink-0 border"
            :class="trialTerminando
              ? 'bg-amber-500/20 text-amber-300 border-amber-500/30'
              : 'bg-primary-container/20 text-primary-container border-primary-container/30'"
          >
            {{ trialTerminando ? `TESTE ${diasRestantes}D` : 'PRO' }}
          </span>

          <span class="text-xs font-body font-medium text-slate-200 truncate">
            {{ trialTerminando
              ? `Restam ${diasRestantes} ${diasRestantes === 1 ? 'dia' : 'dias'} de teste! Garanta o PRO sem interrupção.`
              : 'Desbloqueie relatórios por KM, metas e alertas inteligentes.' }}
          </span>
        </div>
      </div>

      <!-- Ações: Botão CTA + Botão Fechar -->
      <div class="flex items-center gap-1.5 shrink-0">
        <button
          type="button"
          class="h-7 px-2.5 rounded-md font-headline font-black text-[10px] uppercase tracking-wider shadow-xs transition-all flex items-center gap-1 shrink-0 cursor-pointer active:scale-95"
          :class="trialTerminando
            ? 'bg-amber-400 hover:bg-amber-300 text-amber-950'
            : 'bg-primary-container hover:brightness-110 text-on-primary-fixed'"
          @click="irParaPlanos"
        >
          <span>{{ trialTerminando ? 'Garantir PRO' : 'Seja PRO' }}</span>
          <span class="material-symbols-outlined text-xs">arrow_forward</span>
        </button>

        <button
          type="button"
          class="w-7 h-7 text-slate-400 hover:text-white hover:bg-slate-800/60 rounded-md flex items-center justify-center transition-colors cursor-pointer"
          title="Dispensar por 7 dias"
          @click="fecharNotificacao"
        >
          <span class="material-symbols-outlined text-sm">close</span>
        </button>
      </div>
    </div>
  </div>
</template>

