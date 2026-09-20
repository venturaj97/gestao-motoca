<script setup lang="ts">
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { loadStripe, type StripeEmbeddedCheckout } from '@stripe/stripe-js'
import {
  criarCheckoutStripe,
  criarCheckoutInfinitePay,
  obterPrecosAssinatura,
} from '@/api/assinaturas'
import type { PrecosAssinaturaResposta } from '@/types'

const props = defineProps<{
  titulo?: string
  descricao?: string
  mostrarModal?: boolean
}>()

const emit = defineEmits(['fechar'])

const carregando = ref(false)
const erro = ref('')
const periodoSelecionado = ref<'mensal' | 'anual' | 'pix_avulso'>('mensal')
const gatewaySelecionado = ref<'infinitepay' | 'stripe'>('infinitepay')
const precos = ref<PrecosAssinaturaResposta | null>(null)
const modoEmbedded = ref(false)
const exibindoPix = ref(false)
const pixAprovado = ref(false)
const dadosPix = ref<any>(null)
const copiado = ref(false)

function copiarCodigoPix() {
  if (!dadosPix.value?.qr_code_text) return
  navigator.clipboard.writeText(dadosPix.value.qr_code_text)
  copiado.value = true
  setTimeout(() => { copiado.value = false }, 2000)
}


let embeddedCheckoutInstance: StripeEmbeddedCheckout | null = null

onMounted(async () => {
  try {
    precos.value = await obterPrecosAssinatura()
  } catch (e) {
    console.error('Erro ao carregar preços:', e)
  }
})

onUnmounted(() => {
  destruirCheckout()
})

function destruirCheckout() {
  if (embeddedCheckoutInstance) {
    try {
      embeddedCheckoutInstance.destroy()
    } catch (e) {
      console.error('Erro ao destruir checkout:', e)
    }
    embeddedCheckoutInstance = null
  }
}

function voltarParaPlanos() {
  destruirCheckout()
  modoEmbedded.value = false
  erro.value = ''
}

async function assinarInfinitePay() {
  try {
    carregando.value = true
    erro.value = ''

    const res = await criarCheckoutInfinitePay(periodoSelecionado.value)
    if (res.checkout_url) {
      window.location.href = res.checkout_url
    } else {
      erro.value = 'Não foi possível gerar o link de checkout da InfinitePay. Tente novamente.'
    }
  } catch (err: any) {
    console.error('Erro no checkout InfinitePay:', err)
    erro.value = err?.response?.data?.detail || err?.message || 'Erro ao gerar checkout da InfinitePay. Tente novamente.'
  } finally {
    carregando.value = false
  }
}

async function assinarStripe() {
  try {
    carregando.value = true
    erro.value = ''

    if (!precos.value) {
      try {
        precos.value = await obterPrecosAssinatura()
      } catch (e: any) {
        erro.value = 'Não foi possível carregar as informações de pagamento do servidor.'
        return
      }
    }

    const priceId = periodoSelecionado.value === 'anual'
      ? precos.value?.anual?.price_id || ''
      : precos.value?.mensal?.price_id || ''

    const publishableKey = precos.value?.stripe_publishable_key

    if (!publishableKey || !priceId) {
      erro.value = 'Configuração do Stripe ausente no servidor.'
      return
    }

    const { client_secret, checkout_url } = await criarCheckoutStripe(priceId)

    if (client_secret) {
      modoEmbedded.value = true
      await nextTick()

      const stripe = await loadStripe(publishableKey)
      if (!stripe) {
        erro.value = 'Erro ao carregar Stripe.'
        modoEmbedded.value = false
        return
      }

      destruirCheckout()

      const initEmbedded = (stripe as any).createEmbeddedCheckoutPage || (stripe as any).initEmbeddedCheckout
      const checkout = await initEmbedded.call(stripe, {
        clientSecret: client_secret,
      })
      embeddedCheckoutInstance = checkout
      if (embeddedCheckoutInstance) {
        embeddedCheckoutInstance.mount('#stripe-checkout-mount')
      }
    } else if (checkout_url) {
      window.location.href = checkout_url
    }
  } catch (err: any) {
    console.error('Erro no checkout Stripe:', err)
    erro.value = err?.response?.data?.detail || err?.message || 'Erro ao iniciar checkout.'
    modoEmbedded.value = false
  } finally {
    carregando.value = false
  }
}

async function assinar() {
  if (gatewaySelecionado.value === 'infinitepay') {
    await assinarInfinitePay()
  } else {
    await assinarStripe()
  }
}


</script>

<template>
  <div
    role="region"
    aria-label="Plano Gestão Motoca PRO"
    class="relative overflow-hidden rounded-2xl border border-amber-500/30 bg-gradient-to-b from-amber-500/10 via-slate-900/95 to-slate-950 p-5 md:p-8 shadow-2xl backdrop-blur-xl"
  >
    <!-- Efeito de iluminação sutil de fundo -->
    <div class="pointer-events-none absolute -right-20 -top-20 h-64 w-64 rounded-full bg-amber-500/10 blur-3xl"></div>
    <div class="pointer-events-none absolute -bottom-20 -left-20 h-64 w-64 rounded-full bg-emerald-500/10 blur-3xl"></div>

    <!-- MODO EMBEDDED CHECKOUT (Stripe Incorporado) -->
    <div v-if="modoEmbedded" class="relative z-10 space-y-4">
      <div class="flex items-center justify-between border-b border-slate-800 pb-3">
        <button
          type="button"
          @click="voltarParaPlanos"
          aria-label="Voltar para a escolha de planos"
          class="flex min-h-[44px] items-center gap-2 rounded-xl border border-slate-700 bg-slate-800/80 px-4 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-700 hover:text-white transition-all focus:outline-none focus:ring-2 focus:ring-amber-500"
        >
          <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
          </svg>
          Voltar para escolha de plano
        </button>

        <span class="rounded-full bg-amber-500/20 px-3 py-1.5 text-[11px] font-extrabold uppercase tracking-wider text-amber-300 border border-amber-500/30">
          {{ periodoSelecionado === 'anual' ? 'Plano Anual' : periodoSelecionado === 'pix_avulso' ? 'Pix Avulso (30 dias)' : 'Plano Mensal' }}
        </span>
      </div>

      <!-- Container do Stripe Checkout Incorporado com Tema Escuro -->
      <div class="min-h-[450px] w-full rounded-2xl bg-slate-900/90 border border-slate-800/80 p-3 md:p-5 shadow-2xl overflow-hidden backdrop-blur-md">
        <div id="stripe-checkout-mount"></div>
      </div>
    </div>

    <!-- MODO PIX DIRETO NA TELA (QR CODE & COPIA E COLA) -->
    <div v-else-if="exibindoPix" class="relative z-10 space-y-5 text-center">
      <!-- MODO PIX APROVADO (CELEBRAÇÃO) -->
      <div v-if="pixAprovado" class="py-6 space-y-4 animate-fade-in">
        <div class="mx-auto flex h-20 w-20 items-center justify-center rounded-2xl bg-emerald-500/20 text-emerald-400 border border-emerald-400/40 shadow-xl">
          <span class="material-symbols-outlined text-4xl">check_circle</span>
        </div>
        <div>
          <span class="rounded-full bg-emerald-500/20 px-3 py-1 text-xs font-black uppercase text-emerald-300 border border-emerald-500/30">
            PAGAMENTO CONFIRMADO
          </span>
          <h3 class="mt-2 text-2xl font-black text-white md:text-3xl">Seja Bem-Vindo ao Gestão Motoca PRO!</h3>
          <p class="mt-1 text-sm text-slate-300 max-w-md mx-auto">
            Sua conta foi atualizada com sucesso. Agora você tem acesso ilimitado a relatórios, metas e cofres!
          </p>
        </div>
        <button
          type="button"
          @click="voltarParaPlanos"
          class="w-full max-w-xs min-h-[48px] rounded-xl bg-emerald-400 px-6 py-3.5 text-sm font-black text-emerald-950 shadow-lg shadow-emerald-500/20 transition-all hover:bg-emerald-300 active:scale-95 cursor-pointer"
        >
          Aproveitar Recursos PRO
        </button>
      </div>

      <!-- MODO PIX AGUARDANDO PAGAMENTO -->
      <template v-else>
        <div class="flex items-center justify-between border-b border-slate-800 pb-3">
          <button
            type="button"
            @click="voltarParaPlanos"
            class="flex min-h-[44px] items-center gap-2 rounded-xl border border-slate-700 bg-slate-800/80 px-4 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-700 hover:text-white transition-all"
          >
            <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
            </svg>
            Trocar forma de pagamento
          </button>

          <span class="rounded-full bg-emerald-500/20 px-3 py-1.5 text-[11px] font-extrabold uppercase tracking-wider text-emerald-300 border border-emerald-500/30">
            {{ dadosPix?.valor_formatado }}
          </span>
        </div>

        <div class="space-y-4 max-w-md mx-auto">
          <div>
            <h3 class="text-xl font-extrabold text-white">Escaneie o QR Code no seu Banco</h3>
            <p class="text-xs text-slate-300 mt-1">Abra o app do seu banco e escolha a opção <strong>Pagar via Pix</strong>.</p>
          </div>

          <!-- Imagem do QR Code Pix -->
          <div class="flex flex-col items-center justify-center p-3 bg-white rounded-2xl border-4 border-slate-800 shadow-2xl w-56 h-56 mx-auto">
            <img
              v-if="dadosPix?.qr_code_url"
              :src="dadosPix.qr_code_url"
              alt="QR Code Pix"
              class="w-full h-full object-contain rounded-lg"
            />
          </div>

          <!-- Caixas Pix Copia e Cola -->
          <div class="space-y-2 text-left">
            <label class="block text-[10px] font-bold tracking-widest text-slate-400 uppercase">OU COPIE O CÓDIGO PIX</label>
            <div class="relative flex items-center">
              <input
                type="text"
                readonly
                :value="dadosPix?.qr_code_text"
                class="w-full rounded-xl border border-slate-800 bg-slate-950 p-3 pr-24 text-xs font-mono text-slate-300 outline-none truncate"
              />
              <button
                type="button"
                @click="copiarCodigoPix"
                class="absolute right-1.5 top-1/2 -translate-y-1/2 min-h-[36px] rounded-lg bg-emerald-500 px-3 py-1.5 text-xs font-black text-emerald-950 hover:bg-emerald-400 transition-all flex items-center gap-1 shadow"
              >
                <span v-if="copiado">✓ Copiado!</span>
                <span v-else>📋 Copiar</span>
              </button>
            </div>
          </div>

          <!-- Indicador de Status em Tempo Real -->
          <div class="flex items-center justify-center gap-2.5 rounded-xl border border-amber-500/30 bg-amber-500/10 p-3 text-xs font-bold text-amber-300 animate-pulse">
            <span class="relative flex h-3 w-3">
              <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-amber-400 opacity-75"></span>
              <span class="relative inline-flex rounded-full h-3 w-3 bg-amber-500"></span>
            </span>
            <span>Aguardando confirmação do seu pagamento em tempo real...</span>
          </div>
        </div>
      </template>
    </div>

    <!-- MODO APRESENTAÇÃO / SELEÇÃO DE PLANO -->
    <div v-else class="relative z-10 flex flex-col items-center text-center">
      <!-- Badge PRO -->
      <div class="mb-4 inline-flex items-center gap-2 rounded-full border border-primary-container/40 bg-primary-container/15 px-4 py-1.5 text-xs font-bold uppercase tracking-widest text-primary-container shadow-md">
        <span class="material-symbols-outlined text-sm">workspace_premium</span>
        <span>Recurso Exclusivo Gestão Motoca PRO</span>
      </div>

      <h2 class="text-2xl font-extrabold tracking-tight text-white md:text-3xl">
        {{ titulo || 'Desbloqueie o Máximo Potencial do Seu Dia a Dia' }}
      </h2>
      
      <p class="mt-2 max-w-lg text-sm text-slate-300 md:text-base leading-relaxed">
        {{ descricao || 'Tenha acesso total a Relatórios Inteligentes, Metas Semanais/Mensais e Cofres de Economia para acelerar seus resultados.' }}
      </p>

      <!-- Benefícios PRO -->
      <div class="my-6 grid w-full max-w-md grid-cols-1 gap-3 text-left sm:grid-cols-2">
        <div class="flex items-center gap-3 rounded-xl border border-slate-800/80 bg-slate-900/70 p-3.5 text-xs text-slate-200 backdrop-blur-sm shadow-sm">
          <span class="material-symbols-outlined text-base text-primary-container">bar_chart</span>
          <span>Relatórios de Rendimento e Custo por KM</span>
        </div>
        <div class="flex items-center gap-3 rounded-xl border border-slate-800/80 bg-slate-900/70 p-3.5 text-xs text-slate-200 backdrop-blur-sm shadow-sm">
          <span class="material-symbols-outlined text-base text-primary-container">flag</span>
          <span>Metas Semanais e Alertas de Progresso</span>
        </div>
        <div class="flex items-center gap-3 rounded-xl border border-slate-800/80 bg-slate-900/70 p-3.5 text-xs text-slate-200 backdrop-blur-sm shadow-sm">
          <span class="material-symbols-outlined text-base text-primary-container">savings</span>
          <span>Cofres para Manutenção e IPVA</span>
        </div>
        <div class="flex items-center gap-3 rounded-xl border border-slate-800/80 bg-slate-900/70 p-3.5 text-xs text-slate-200 backdrop-blur-sm shadow-sm">
          <span class="material-symbols-outlined text-base text-primary-container">insights</span>
          <span>Recomendações Inteligentes</span>
        </div>
      </div>

      <!-- Seletor de Plano -->
      <div class="mb-6 flex w-full max-w-md gap-2 rounded-xl bg-slate-950/80 p-1.5 border border-slate-800" role="radiogroup" aria-label="Selecione o plano de assinatura">
        <button
          type="button"
          role="radio"
          :aria-checked="periodoSelecionado === 'mensal'"
          @click="periodoSelecionado = 'mensal'"
          class="flex-1 rounded-lg py-3 text-xs font-bold transition-all focus:outline-none focus:ring-2 focus:ring-primary-container cursor-pointer"
          :class="periodoSelecionado === 'mensal' ? 'bg-surface-container-highest text-white shadow-sm border border-outline-variant/40' : 'text-slate-400 hover:text-slate-200'"
        >
          <div class="uppercase tracking-wider">Mensal</div>
          <div class="mt-1 font-headline font-black text-sm text-primary-container">R$ 9,90 <span class="text-[10px] font-normal text-slate-400">/mês</span></div>
        </button>

        <button
          type="button"
          role="radio"
          :aria-checked="periodoSelecionado === 'anual'"
          @click="periodoSelecionado = 'anual'"
          class="relative flex-1 rounded-lg py-3 text-xs font-bold transition-all focus:outline-none focus:ring-2 focus:ring-primary-container cursor-pointer"
          :class="periodoSelecionado === 'anual' ? 'bg-surface-container-highest text-white shadow-sm border border-outline-variant/40' : 'text-slate-400 hover:text-slate-200'"
        >
          <span class="absolute -top-2.5 right-2 rounded-full bg-primary-container px-2 py-0.5 text-[9px] font-black uppercase text-on-primary-fixed tracking-wider shadow-sm">
            25% OFF
          </span>
          <div class="uppercase tracking-wider">Anual</div>
          <div class="mt-1 font-headline font-black text-sm text-primary-container">R$ 89,90 <span class="text-[10px] font-normal text-slate-400">/ano</span></div>
        </button>
      </div>

      <!-- Escolha de Gateway -->
      <div class="mb-6 flex w-full max-w-md flex-col gap-2 text-left">
        <label class="text-[11px] font-bold uppercase tracking-wider text-slate-400">
          Forma de Pagamento Preferida
        </label>
        <div class="grid grid-cols-2 gap-2">
          <button
            type="button"
            @click="gatewaySelecionado = 'infinitepay'"
            class="flex items-center justify-between rounded-xl border p-3 transition-all cursor-pointer"
            :class="gatewaySelecionado === 'infinitepay'
              ? 'border-emerald-500/80 bg-emerald-500/10 text-white'
              : 'border-slate-800 bg-slate-900/60 text-slate-400 hover:border-slate-700'"
          >
            <div>
              <div class="font-bold text-xs flex items-center gap-1.5">
                <span class="inline-block h-2 w-2 rounded-full bg-emerald-400"></span>
                Pix / Cartão
              </div>
              <div class="text-[10px] text-slate-400">InfinitePay (Rápido)</div>
            </div>
            <span v-if="gatewaySelecionado === 'infinitepay'" class="material-symbols-outlined text-base text-emerald-400">check</span>
          </button>

          <button
            type="button"
            @click="gatewaySelecionado = 'stripe'"
            class="flex items-center justify-between rounded-xl border p-3 transition-all cursor-pointer"
            :class="gatewaySelecionado === 'stripe'
              ? 'border-indigo-500/80 bg-indigo-500/10 text-white'
              : 'border-slate-800 bg-slate-900/60 text-slate-400 hover:border-slate-700'"
          >
            <div>
              <div class="font-bold text-xs flex items-center gap-1.5">
                <span class="inline-block h-2 w-2 rounded-full bg-indigo-400"></span>
                Cartão Internacional
              </div>
              <div class="text-[10px] text-slate-400">Stripe Checkout</div>
            </div>
            <span v-if="gatewaySelecionado === 'stripe'" class="material-symbols-outlined text-base text-indigo-400">check</span>
          </button>
        </div>
      </div>

      <!-- Erro ao Iniciar Assinatura -->
      <div v-if="erro" class="mb-4 max-w-md rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-xs text-red-200">
        {{ erro }}
      </div>

      <!-- Botão de Ação CTA -->
      <button
        type="button"
        @click="assinar"
        :disabled="carregando"
        class="w-full max-w-xs min-h-[48px] rounded-xl bg-primary-container px-6 py-3.5 text-sm font-black text-on-primary-fixed shadow-lg shadow-primary-container/20 transition-all hover:brightness-110 active:scale-95 disabled:opacity-50 focus:outline-none focus:ring-2 focus:ring-primary-container cursor-pointer"
      >
        <span v-if="carregando" class="flex items-center justify-center gap-2">
          <svg class="h-4 w-4 animate-spin text-on-primary-fixed" fill="none" viewBox="0 0 24 24" aria-hidden="true">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          Redirecionando...
        </span>
        <span v-else class="flex items-center justify-center gap-2">
          <span v-if="gatewaySelecionado === 'infinitepay'">
            Pagar {{ periodoSelecionado === 'anual' ? 'R$ 89,90' : 'R$ 9,90' }} via InfinitePay
          </span>
          <span v-else-if="periodoSelecionado === 'anual'">Assinar Plano Anual</span>
          <span v-else>Quero Ser PRO Agora</span>
        </span>
      </button>

      <!-- Métodos de Pagamento Aceitos -->
      <div class="mt-5 flex flex-wrap items-center justify-center gap-3 text-[11px] font-medium text-slate-400">
        <span class="flex items-center gap-1.5">
          <svg class="h-4 w-4 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          Pix, Crédito Parcelado, Google Pay & Apple Pay
        </span>
        <span aria-hidden="true">•</span>
        <span class="flex items-center gap-1.5">
          <svg class="h-4 w-4 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          Sem taxa de entrega / endereço
        </span>
      </div>

      <!-- Termos e Privacidade de Assinatura -->
      <div class="mt-4 text-center text-[10px] text-slate-400">
        Ao assinar, você concorda com nossos
        <router-link to="/termos" target="_blank" class="underline text-amber-400 hover:text-amber-300">Termos de Uso</router-link>
        e
        <router-link to="/privacidade" target="_blank" class="underline text-amber-400 hover:text-amber-300">Política de Privacidade</router-link>.
      </div>
    </div>
  </div>
</template>


