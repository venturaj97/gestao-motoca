<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

// Permite fechar a notificação temporariamente na sessão
const fechado = ref(sessionStorage.getItem('notificacao_assinatura_fechada') === 'true')

function fecharNotificacao() {
  fechado.value = true
  sessionStorage.setItem('notificacao_assinatura_fechada', 'true')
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
  if (fechado.value) return false
  return trialTerminando.value || usuarioFreeExpirado.value
})

const diasRestantes = computed(() => authStore.statusAssinatura?.dias_trial_restantes ?? 0)
</script>

<template>
  <div v-if="deveExibir" class="mb-3">
    <div
      class="relative overflow-hidden rounded-xl border p-2.5 sm:py-2.5 sm:px-3.5 shadow-md backdrop-blur-md transition-all"
      :class="trialTerminando
        ? 'border-amber-500/40 bg-gradient-to-r from-amber-500/15 via-slate-900/95 to-slate-950'
        : 'border-amber-500/25 bg-gradient-to-r from-amber-500/10 via-slate-900/90 to-slate-950'"
    >
      <!-- Botão de Fechar discreto -->
      <button
        type="button"
        class="absolute top-2 right-2 text-slate-400 hover:text-white transition-colors p-1 rounded-md hover:bg-slate-800/60 z-10"
        title="Ocultar aviso"
        @click="fecharNotificacao"
      >
        <span class="material-symbols-outlined text-sm">close</span>
      </button>

      <div class="relative z-10 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2.5 pr-6 sm:pr-0">
        <!-- Conteúdo do Banner -->
        <div class="flex items-center gap-2.5 min-w-0">
          <div
            class="hidden sm:flex h-8 w-8 items-center justify-center rounded-lg shrink-0 border"
            :class="trialTerminando
              ? 'bg-amber-500/25 text-amber-300 border-amber-500/40 text-base'
              : 'bg-amber-500/15 text-amber-300 border-amber-500/30 text-base'"
          >
            <span>{{ trialTerminando ? '⏳' : '⭐' }}</span>
          </div>

          <div class="space-y-0.5 min-w-0">
            <!-- Header do banner -->
            <div class="flex items-center gap-1.5 flex-wrap">
              <span
                class="rounded-full px-2 py-0.5 text-[9px] font-black uppercase tracking-wider border"
                :class="trialTerminando
                  ? 'bg-amber-400 text-slate-950 border-amber-300'
                  : 'bg-amber-500/20 text-amber-300 border-amber-500/30'"
              >
                {{ trialTerminando ? `TESTE GRÁTIS (${diasRestantes}D)` : 'PLANO PRO ⭐' }}
              </span>
              <span class="text-xs font-bold text-white tracking-tight truncate">
                {{ trialTerminando
                  ? `Restam apenas ${diasRestantes} ${diasRestantes === 1 ? 'dia' : 'dias'} de teste!`
                  : 'Desbloqueie todo o poder do Gestão Motoca' }}
              </span>
            </div>

            <!-- Texto compacto -->
            <p class="text-[11px] text-slate-300 leading-tight">
              {{ trialTerminando
                ? 'Garanta sua assinatura agora e mantenha relatórios por KM, metas e alertas sem interrupção.'
                : 'Acesse relatórios completos por KM, metas financeiras e alertas inteligentes de manutenção.' }}
            </p>
          </div>
        </div>

        <!-- Botão CTA compacto -->
        <button
          type="button"
          class="h-7.5 px-3 rounded-lg bg-gradient-to-r from-amber-400 to-yellow-500 hover:from-amber-300 hover:to-yellow-400 text-slate-950 font-headline font-black text-[10px] uppercase shadow-sm transition-all flex items-center justify-center gap-1 shrink-0 w-full sm:w-auto cursor-pointer active:scale-95"
          @click="irParaPlanos"
        >
          <span>{{ trialTerminando ? 'Garantir PRO ⭐' : 'Seja PRO ⭐' }}</span>
          <span class="material-symbols-outlined text-xs">arrow_forward</span>
        </button>
      </div>
    </div>
  </div>
</template>

