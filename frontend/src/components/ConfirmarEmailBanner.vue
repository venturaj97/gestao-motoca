<script setup lang="ts">
import { ref, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { solicitarConfirmacaoEmail, confirmarEmail } from '@/api/recuperacao'
import { estaDispensado, dispensarPorDias } from '@/utils/snooze'

const CHAVE_SNOOZE = 'gm_snooze_email_confirmacao'

const emit = defineEmits<{
  (e: 'dispensado'): void
}>()

const authStore = useAuthStore()

const dispensado = ref(estaDispensado(CHAVE_SNOOZE))
const mostrarModal = ref(false)
const etapa = ref(1) // 1: Pedir envio, 2: Digitar PIN
const pin = ref('')
const carregando = ref(false)
const erro = ref('')
const sucesso = ref('')

const deveExibir = computed(() => {
  if (dispensado.value) return false
  return !!authStore.usuario && !authStore.usuario.email_confirmado
})

function dispensarBanner() {
  dispensarPorDias(CHAVE_SNOOZE, 7)
  dispensado.value = true
  emit('dispensado')
}

async function iniciarEnvio() {
  erro.value = ''
  sucesso.value = ''
  carregando.value = true
  try {
    const res = await solicitarConfirmacaoEmail()
    sucesso.value = res.mensagem || 'Código PIN de 6 dígitos enviado para seu e-mail!'
    etapa.value = 2
  } catch (e: any) {
    erro.value = e?.response?.data?.detail || 'Erro ao enviar código de confirmação.'
  } finally {
    carregando.value = false
  }
}

async function handleConfirmarPin() {
  if (!pin.value || pin.value.trim().length !== 6) {
    erro.value = 'Digite o código PIN completo de 6 dígitos.'
    return
  }
  erro.value = ''
  carregando.value = true
  try {
    await confirmarEmail(pin.value.trim())
    sucesso.value = '✓ E-mail confirmado com sucesso!'
    await authStore.carregarUsuario()
    setTimeout(() => {
      mostrarModal.value = false
      etapa.value = 1
      pin.value = ''
    }, 1500)
  } catch (e: any) {
    erro.value = e?.response?.data?.detail || 'Código PIN inválido ou expirado.'
  } finally {
    carregando.value = false
  }
}

function fecharModal() {
  mostrarModal.value = false
  etapa.value = 1
  pin.value = ''
  erro.value = ''
  sucesso.value = ''
}
</script>

<template>
  <!-- Exibe apenas se o usuário estiver logado, não confirmado e não dispensado -->
  <div v-if="deveExibir" class="mb-3">
    <div
      class="relative overflow-hidden rounded-xl border border-amber-500/30 bg-gradient-to-r from-amber-500/15 via-slate-900/90 to-slate-950 px-3 py-2 sm:px-4 shadow-sm backdrop-blur-md flex items-center justify-between gap-2.5 min-h-[42px]"
    >
      <div class="flex items-center gap-2.5 min-w-0 flex-1">
        <span class="material-symbols-outlined text-amber-400 text-lg flex-shrink-0" aria-hidden="true">mark_email_unread</span>
        <div class="flex items-center gap-2 min-w-0">
          <span class="rounded px-1.5 py-0.5 text-[9px] font-headline font-bold uppercase tracking-wider bg-amber-500/20 text-amber-300 border border-amber-500/30 shrink-0">
            E-MAIL
          </span>
          <span class="text-xs font-body font-medium text-amber-100 truncate">
            Confirme seu e-mail para proteger sua conta
          </span>
        </div>
      </div>

      <div class="flex items-center gap-1.5 shrink-0">
        <button
          type="button"
          aria-label="Abrir modal para confirmar e-mail"
          class="h-7 px-2.5 bg-amber-400 hover:bg-amber-300 active:scale-95 text-amber-950 font-headline font-black text-[10px] uppercase tracking-wider rounded-md flex items-center gap-1 transition-all cursor-pointer shadow-xs"
          @click="mostrarModal = true"
        >
          <span class="material-symbols-outlined text-xs" aria-hidden="true">verified</span>
          <span>Confirmar</span>
        </button>
        <button
          type="button"
          class="w-7 h-7 text-slate-400 hover:text-white hover:bg-slate-800/60 rounded-md flex items-center justify-center transition-colors cursor-pointer"
          title="Dispensar por 7 dias"
          @click="dispensarBanner"
        >
          <span class="material-symbols-outlined text-sm">close</span>
        </button>
      </div>
    </div>

    <!-- Modal de Confirmação -->
    <div
      v-if="mostrarModal"
      class="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4"
    >
      <div class="bg-surface-container-high border border-outline-variant/30 rounded-xl max-w-md w-full p-6 sm:p-8 space-y-6 shadow-2xl relative">
        <button
          class="absolute top-4 right-4 text-on-surface-variant hover:text-on-surface transition-colors"
          @click="fecharModal"
        >
          <span class="material-symbols-outlined">close</span>
        </button>

        <div class="flex items-center gap-3 border-b border-outline-variant/20 pb-4">
          <span class="material-symbols-outlined text-primary-container text-3xl">verified_user</span>
          <div>
            <h3 class="font-headline font-bold text-lg text-on-surface uppercase tracking-tight">
              Confirmar E-mail
            </h3>
            <p class="font-label text-xs text-on-surface-variant">
              {{ authStore.usuario?.email }}
            </p>
          </div>
        </div>

        <!-- Etapa 1: Enviar PIN -->
        <div v-if="etapa === 1" class="space-y-4">
          <p class="font-body text-sm text-on-surface-variant">
            Clique no botão abaixo para receber um código de verificação de 6 dígitos no seu e-mail.
          </p>

          <div v-if="erro" class="bg-error-container text-on-error-container text-xs font-label px-4 py-3">
            {{ erro }}
          </div>

          <button
            :disabled="carregando"
            class="w-full h-14 bg-tactical-gradient text-on-primary-fixed font-headline font-bold
                   text-sm tracking-widest uppercase flex items-center justify-center gap-2
                   disabled:opacity-50 transition-transform active:scale-95"
            @click="iniciarEnvio"
          >
            <span v-if="carregando" class="material-symbols-outlined animate-spin">refresh</span>
            <span v-else>ENVIAR CÓDIGO PIN</span>
          </button>
        </div>

        <!-- Etapa 2: Digitar PIN -->
        <form v-else novalidate class="space-y-4" @submit.prevent="handleConfirmarPin">
          <p class="font-body text-xs text-on-surface-variant">
            Insira abaixo o código de 6 dígitos enviado para <strong>{{ authStore.usuario?.email }}</strong>:
          </p>

          <div v-if="sucesso" class="bg-primary-container text-on-primary-fixed text-xs font-label font-bold px-4 py-3">
            {{ sucesso }}
          </div>

          <div v-if="erro" class="bg-error-container text-on-error-container text-xs font-label px-4 py-3">
            {{ erro }}
          </div>

          <input
            v-model="pin"
            type="text"
            inputmode="numeric"
            pattern="[0-9]*"
            maxlength="6"
            placeholder="000000"
            class="w-full h-14 bg-surface-container-lowest border-0 border-b-2 border-primary-container
                   text-center font-headline font-bold text-2xl tracking-[0.5em] text-on-surface focus:outline-none"
          />

          <div class="flex items-center gap-3 pt-2">
            <button
              type="button"
              class="w-1/3 h-12 border border-outline-variant text-on-surface-variant font-headline text-xs font-bold uppercase tracking-wider"
              @click="iniciarEnvio"
            >
              REENVIAR
            </button>
            <button
              type="submit"
              :disabled="carregando || pin.length !== 6"
              class="w-2/3 h-12 bg-tactical-gradient text-on-primary-fixed font-headline font-bold text-xs tracking-widest uppercase flex items-center justify-center gap-2 disabled:opacity-50"
            >
              <span v-if="carregando" class="material-symbols-outlined animate-spin">refresh</span>
              <span v-else>VALIDAR E-MAIL</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
