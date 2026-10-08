<script setup lang="ts">
import { ref, onMounted, onUnmounted, nextTick, computed } from 'vue'
import { loadStripe, type StripeEmbeddedCheckout } from '@stripe/stripe-js'
import {
  criarCheckoutStripe,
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
const periodoSelecionado = ref<'mensal' | 'anual'>('mensal')
const tipoPagamento = ref<'avulso' | 'recorrente'>('avulso')
const precos = ref<PrecosAssinaturaResposta | null>(null)
const modoEmbedded = ref(false)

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

const textoBotaoCTA = computed(() => {
  if (tipoPagamento.value === 'avulso') {
    return periodoSelecionado.value === 'anual'
      ? 'Pagar R$ 119,90 (Avulso 1 ano)'
      : 'Pagar R$ 14,90 (Avulso 30 dias)'
  }
  return periodoSelecionado.value === 'anual'
    ? 'Assinar Plano Anual (R$ 119,90/ano)'
    : 'Assinar Plano Mensal (R$ 14,90/mês)'
})

async function assinar() {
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

    let priceId = ''

    if (tipoPagamento.value === 'avulso') {
      // Preços avulsos (One-time): libera Pix e Cartão no Stripe sem renovação automática
      priceId = periodoSelecionado.value === 'anual'
        ? (precos.value?.pix_anual?.price_id || precos.value?.anual?.price_id || '')
        : (precos.value?.pix_mensal?.price_id || precos.value?.mensal?.price_id || '')
    } else {
      // Preços recorrentes: Assinatura mensal/anual no Cartão
      priceId = periodoSelecionado.value === 'anual'
        ? (precos.value?.anual?.price_id || '')
        : (precos.value?.mensal?.price_id || '')
    }

    const publishableKey = precos.value?.stripe_publishable_key

    if (!publishableKey || !priceId) {
      erro.value = 'Configuração de pagamento ausente no servidor.'
      return
    }

    const { client_secret, checkout_url } = await criarCheckoutStripe(priceId)

    // Se a página local for HTTP (sem SSL) e houver URL do Stripe Checkout oficial, redireciona diretamente:
    const isHttps = window.location.protocol === 'https:'
    if ((!isHttps || !client_secret) && checkout_url) {
      window.location.href = checkout_url
      return
    }

    if (client_secret) {
      modoEmbedded.value = true
      await nextTick()

      const stripe = await loadStripe(publishableKey)
      if (!stripe) {
        if (checkout_url) {
          window.location.href = checkout_url
          return
        }
        erro.value = 'Erro ao carregar Stripe.'
        modoEmbedded.value = false
        return
      }

      destruirCheckout()

      try {
        const initEmbedded = (stripe as any).createEmbeddedCheckoutPage || (stripe as any).initEmbeddedCheckout
        const checkout = await initEmbedded.call(stripe, {
          clientSecret: client_secret,
        })
        embeddedCheckoutInstance = checkout
        if (embeddedCheckoutInstance) {
          embeddedCheckoutInstance.mount('#stripe-checkout-mount')
        }
      } catch (embErr: any) {
        if (embErr?.message?.includes('HTTPS') && checkout_url) {
          window.location.href = checkout_url
          return
        }
        throw embErr
      }
    } else if (checkout_url) {
      window.location.href = checkout_url
    }
  } catch (err: any) {
    console.error('Erro no checkout Stripe:', err)
    if (err?.message?.includes('HTTPS')) {
      erro.value = 'Chaves Live da Stripe exigem HTTPS. Teste através de túnel seguro (HTTPS) ou use o redirecionamento oficial.'
    } else {
      erro.value = err?.response?.data?.detail || err?.message || 'Erro ao iniciar checkout.'
    }
    modoEmbedded.value = false
  } finally {
    carregando.value = false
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
          class="flex min-h-[44px] items-center gap-2 rounded-xl border border-slate-700 bg-slate-800/80 px-4 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-700 hover:text-white transition-all focus:outline-none focus:ring-2 focus:ring-amber-500 cursor-pointer"
        >
          <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
          </svg>
          Voltar para escolha de plano
        </button>

        <span
          class="rounded-full px-3 py-1.5 text-[11px] font-extrabold uppercase tracking-wider border"
          :class="tipoPagamento === 'avulso' ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30' : 'bg-indigo-500/20 text-indigo-300 border-indigo-500/30'"
        >
          {{ tipoPagamento === 'avulso' ? 'Pagamento Avulso' : 'Assinatura Recorrente' }} ({{ periodoSelecionado === 'anual' ? 'Anual' : 'Mensal' }})
        </span>
      </div>

      <!-- Container do Stripe Checkout Incorporado com Tema Escuro -->
      <div class="min-h-[450px] w-full rounded-2xl bg-slate-900/90 border border-slate-800/80 p-3 md:p-5 shadow-2xl overflow-hidden backdrop-blur-md">
        <div id="stripe-checkout-mount"></div>
      </div>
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

      <!-- Seletor de Período (Mensal vs Anual) -->
      <div class="mb-5 flex w-full max-w-md gap-2 rounded-xl bg-slate-950/80 p-1.5 border border-slate-800" role="radiogroup" aria-label="Selecione o plano">
        <button
          type="button"
          data-testid="plano-mensal"
          role="radio"
          :aria-checked="periodoSelecionado === 'mensal'"
          @click="periodoSelecionado = 'mensal'"
          class="flex-1 rounded-lg py-3 text-xs font-bold transition-all focus:outline-none focus:ring-2 focus:ring-primary-container cursor-pointer"
          :class="periodoSelecionado === 'mensal' ? 'bg-surface-container-highest text-white shadow-sm border border-outline-variant/40' : 'text-slate-400 hover:text-slate-200'"
        >
          <div class="uppercase tracking-wider">Mensal</div>
          <div class="mt-1 font-headline font-black text-sm text-primary-container">
            R$ 14,90 <span class="text-[10px] font-normal text-slate-400">{{ tipoPagamento === 'avulso' ? '/30 dias' : '/mês' }}</span>
          </div>
        </button>

        <button
          type="button"
          data-testid="plano-anual"
          role="radio"
          :aria-checked="periodoSelecionado === 'anual'"
          @click="periodoSelecionado = 'anual'"
          class="relative flex-1 rounded-lg py-3 text-xs font-bold transition-all focus:outline-none focus:ring-2 focus:ring-primary-container cursor-pointer"
          :class="periodoSelecionado === 'anual' ? 'bg-surface-container-highest text-white shadow-sm border border-outline-variant/40' : 'text-slate-400 hover:text-slate-200'"
        >
          <span class="absolute -top-2.5 right-2 rounded-full bg-emerald-500 px-2 py-0.5 text-[9px] font-black uppercase text-emerald-950 tracking-wider shadow-sm">
            33% OFF
          </span>
          <div class="uppercase tracking-wider">Anual</div>
          <div class="mt-1 font-headline font-black text-sm text-primary-container">
            R$ 119,90 <span class="text-[10px] font-normal text-slate-400">{{ tipoPagamento === 'avulso' ? '/1 ano' : '/ano (~R$ 9,99/mês)' }}</span>
          </div>
        </button>
      </div>

      <!-- Escolha de Modalidade (Pagamento Avulso vs Assinatura Recorrente) -->
      <div class="mb-5 flex w-full max-w-md flex-col gap-2.5 text-left">
        <label class="text-[11px] font-bold uppercase tracking-wider text-slate-400">
          Modalidade de Pagamento
        </label>
        <div class="grid grid-cols-2 gap-2">
          <!-- Opção PAGAMENTO AVULSO -->
          <button
            type="button"
            data-testid="tipo-avulso"
            @click="tipoPagamento = 'avulso'"
            class="flex items-center justify-between rounded-xl border p-3 transition-all cursor-pointer text-left"
            :class="tipoPagamento === 'avulso'
              ? 'border-emerald-500/80 bg-emerald-500/15 text-white ring-1 ring-emerald-500/50'
              : 'border-slate-800 bg-slate-900/60 text-slate-400 hover:border-slate-700'"
          >
            <div>
              <div class="font-bold text-xs flex items-center gap-1.5 text-emerald-400">
                <span class="inline-block h-2 w-2 rounded-full bg-emerald-400"></span>
                Pagamento Avulso
              </div>
              <div class="text-[10px] text-slate-300 font-medium mt-0.5">Pix ou Cartão</div>
              <div class="text-[9px] text-slate-400">Sem renovação automática</div>
            </div>
            <span v-if="tipoPagamento === 'avulso'" class="material-symbols-outlined text-base text-emerald-400">check_circle</span>
          </button>

          <!-- Opção ASSINATURA RECORRENTE -->
          <button
            type="button"
            data-testid="tipo-recorrente"
            @click="tipoPagamento = 'recorrente'"
            class="flex items-center justify-between rounded-xl border p-3 transition-all cursor-pointer text-left"
            :class="tipoPagamento === 'recorrente'
              ? 'border-indigo-500/80 bg-indigo-500/15 text-white ring-1 ring-indigo-500/50'
              : 'border-slate-800 bg-slate-900/60 text-slate-400 hover:border-slate-700'"
          >
            <div>
              <div class="font-bold text-xs flex items-center gap-1.5 text-indigo-400">
                <span class="inline-block h-2 w-2 rounded-full bg-indigo-400"></span>
                Assinatura Recorrente
              </div>
              <div class="text-[10px] text-slate-300 font-medium mt-0.5">Cartão de Crédito</div>
              <div class="text-[9px] text-slate-400">Renovação automática</div>
            </div>
            <span v-if="tipoPagamento === 'recorrente'" class="material-symbols-outlined text-base text-indigo-400">check_circle</span>
          </button>
        </div>

        <!-- Mensagem explicativa sobre Pix (KISS) -->
        <p class="text-[11px] text-slate-400 text-center pt-0.5">
          💡 Para pagamento via <strong class="text-emerald-400 font-semibold">Pix</strong>, selecione a opção <strong class="text-slate-200 font-medium">Pagamento Avulso</strong>.
        </p>
      </div>

      <!-- Erro ao Iniciar Assinatura -->
      <div v-if="erro" class="mb-4 max-w-md rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-xs text-red-200">
        {{ erro }}
      </div>

      <!-- Botão de Ação CTA -->
      <button
        type="button"
        data-testid="btn-cta-assinar"
        @click="assinar"
        :disabled="carregando"
        class="w-full max-w-xs min-h-[48px] rounded-xl px-6 py-3.5 text-sm font-black shadow-lg transition-all hover:brightness-110 active:scale-95 disabled:opacity-50 focus:outline-none focus:ring-2 cursor-pointer"
        :class="tipoPagamento === 'avulso'
          ? 'bg-emerald-400 text-emerald-950 shadow-emerald-500/20 focus:ring-emerald-400'
          : 'bg-primary-container text-on-primary-fixed shadow-primary-container/20 focus:ring-primary-container'"
      >
        <span v-if="carregando" class="flex items-center justify-center gap-2">
          <svg class="h-4 w-4 animate-spin" fill="none" viewBox="0 0 24 24" aria-hidden="true">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          Iniciando pagamento...
        </span>
        <span v-else class="flex items-center justify-center gap-2">
          <span>{{ textoBotaoCTA }}</span>
        </span>
      </button>

      <!-- Métodos de Pagamento Aceitos -->
      <div class="mt-5 flex flex-wrap items-center justify-center gap-3 text-[11px] font-medium text-slate-400">
        <span class="flex items-center gap-1.5">
          <svg class="h-4 w-4 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          Pix, Cartões de Crédito, Apple Pay & Google Pay
        </span>
        <span aria-hidden="true">•</span>
        <span class="flex items-center gap-1.5">
          <svg class="h-4 w-4 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          Processamento seguro pela Stripe
        </span>
      </div>

      <!-- Termos e Privacidade de Assinatura -->
      <div class="mt-4 text-center text-[10px] text-slate-400">
        Ao continuar, você concorda com nossos
        <router-link to="/termos" target="_blank" class="underline text-amber-400 hover:text-amber-300">Termos de Uso</router-link>
        e
        <router-link to="/privacidade" target="_blank" class="underline text-amber-400 hover:text-amber-300">Política de Privacidade</router-link>.
      </div>
    </div>
  </div>
</template>
