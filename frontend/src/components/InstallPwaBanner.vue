<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

interface BeforeInstallPromptEvent extends Event {
  prompt: () => Promise<void>
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>
}

import { estaDispensado, dispensarPorDias } from '@/utils/snooze'

const CHAVE_SNOOZE = 'gm_snooze_pwa_banner'

const deferredPrompt = ref<BeforeInstallPromptEvent | null>(null)
const mostrarBanner = ref(false)
const ehIos = ref(false)
const jaInstalado = ref(false)

function checarModoStandalone(): boolean {
  if (typeof window === 'undefined') return false
  const isStandaloneMatch = window.matchMedia('(display-mode: standalone)').matches
  const isIosStandalone = (navigator as any).standalone === true
  return isStandaloneMatch || isIosStandalone
}

function handleBeforeInstallPrompt(e: Event) {
  e.preventDefault()
  window.deferredPwaPrompt = e
  deferredPrompt.value = e as BeforeInstallPromptEvent
  if (!estaDispensado(CHAVE_SNOOZE) && !jaInstalado.value) {
    mostrarBanner.value = true
  }
}

async function instalarApp() {
  if (!deferredPrompt.value) return
  mostrarBanner.value = false
  await deferredPrompt.value.prompt()
  const choice = await deferredPrompt.value.userChoice
  if (choice.outcome === 'accepted') {
    console.log('Usuário aceitou a instalação do PWA')
    window.deferredPwaPrompt = null
  }
  deferredPrompt.value = null
}

function fecharBanner() {
  mostrarBanner.value = false
  dispensarPorDias(CHAVE_SNOOZE, 7)
}

onMounted(() => {
  jaInstalado.value = checarModoStandalone()
  if (jaInstalado.value) return

  // Detecta iOS (Safari no iPhone/iPad)
  const ua = navigator.userAgent || ''
  const isIosDevice = /iPad|iPhone|iPod/.test(ua) && !(window as any).MSStream
  ehIos.value = isIosDevice

  // Checa se o evento já foi capturado globalmente em window
  if (window.deferredPwaPrompt) {
    deferredPrompt.value = window.deferredPwaPrompt as BeforeInstallPromptEvent
  }

  // Se não dispensou nos últimos 7 dias e (tem o prompt ou é iOS), mostra o banner
  if (!estaDispensado(CHAVE_SNOOZE)) {
    if (deferredPrompt.value || ehIos.value) {
      mostrarBanner.value = true
    }
  }

  window.addEventListener('beforeinstallprompt', handleBeforeInstallPrompt)
})

onUnmounted(() => {
  window.removeEventListener('beforeinstallprompt', handleBeforeInstallPrompt)
})
</script>

<template>
  <Transition name="fade">
    <div
      v-if="mostrarBanner && !jaInstalado"
      class="bg-gradient-to-r from-slate-900 via-slate-850 to-slate-900 border border-primary-container/40 p-3.5 rounded-2xl shadow-xl flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 text-on-surface my-3 relative overflow-hidden"
    >
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-primary-container text-slate-950 flex items-center justify-center flex-shrink-0 font-black shadow-md">
          <span class="material-symbols-outlined text-2xl">install_mobile</span>
        </div>
        <div>
          <h4 class="font-headline font-extrabold text-xs uppercase tracking-wider text-primary-container">
            Instalar Gestão Motoca no Celular
          </h4>
          <p v-if="ehIos && !deferredPrompt" class="font-label text-[11px] text-on-surface-variant leading-tight mt-0.5">
            No iPhone: toque no ícone
            <svg class="w-4 h-4 inline-block align-middle text-primary-container mx-0.5 -mt-0.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <!-- Caixa retangular com topo aberto -->
              <path d="M4 12v7a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-7"></path>
              <!-- Seta apontando para cima -->
              <polyline points="16 6 12 2 8 6"></polyline>
              <line x1="12" y1="2" x2="12" y2="15"></line>
            </svg>
            <strong>Compartilhar</strong> e selecione <strong>Adicionar à Tela de Início</strong>.
          </p>
          <p v-else class="font-label text-[10px] text-on-surface-variant leading-tight">
            Acesse o Gestão Motoca direto da sua tela inicial como um app nativo.
          </p>
        </div>
      </div>

      <div class="flex items-center gap-2 self-end sm:self-auto flex-shrink-0">
        <button
          v-if="deferredPrompt"
          class="px-3.5 py-1.5 bg-primary-container text-slate-950 font-label text-[10px] font-extrabold tracking-widest uppercase rounded-lg hover:brightness-110 active:scale-95 transition-all shadow-sm cursor-pointer"
          @click="instalarApp"
        >
          Instalar
        </button>
        <button
          class="p-1 rounded-lg text-on-surface-variant hover:text-on-surface hover:bg-surface-container transition-colors cursor-pointer"
          title="Fechar"
          @click="fecharBanner"
        >
          <span class="material-symbols-outlined text-lg">close</span>
        </button>
      </div>
    </div>
  </Transition>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}
</style>
