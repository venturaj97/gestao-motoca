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
      erro.value = 'Chaves Live da Stripe exigem HTTPS. Acesse o sistema através de conexão segura.'
    } else {
      const serverDetail = err?.response?.data?.detail
      const serverData = err?.response?.data
      if (typeof serverDetail === 'string' && serverDetail.trim() && !serverDetail.includes('Internal Server Error')) {
        erro.value = serverDetail
      } else if (typeof serverData === 'string' && serverData.trim() && !serverData.includes('<!DOCTYPE') && !serverData.includes('Internal Server Error')) {
        erro.value = serverData
      } else if (err?.response?.status === 500) {
        erro.value = 'Instabilidade momentânea no servidor de pagamentos. Por favor, tente novamente em instantes.'
      } else if (err?.code === 'ERR_NETWORK') {
        erro.value = 'Não foi possível conectar ao servidor. Verifique sua conexão com a internet.'
      } else {
        erro.value = 'Não foi possível iniciar o pagamento no momento. Por favor, tente novamente em alguns instantes.'
      }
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
    class="relative overflow-hidden rounded-[14px] border border-white/[0.08] bg-[#0E0E12] p-5 sm:p-7 shadow-[0_8px_32px_rgba(0,0,0,0.6)]"
  >
    <!-- MODO EMBEDDED CHECKOUT (Stripe Incorporado) -->
    <div v-if="modoEmbedded" class="relative z-10 space-y-4">
      <div class="flex items-center justify-between border-b border-white/[0.08] pb-3">
        <button
          type="button"
          @click="voltarParaPlanos"
          aria-label="Voltar para a escolha de planos"
          class="flex min-h-[40px] items-center gap-1.5 rounded-[8px] border border-white/[0.1] bg-[#141419] px-3.5 py-1.5 font-headline text-xs font-bold uppercase tracking-wider text-[#F8F8FA] hover:bg-[#1E1E26] transition-all cursor-pointer"
        >
          <span class="material-symbols-outlined text-sm">arrow_back</span>
          Voltar para escolha de plano
        </button>

        <span
          class="rounded-[6px] px-3 py-1 font-mono text-[11px] font-bold uppercase tracking-wider border border-primary/30 bg-primary/10 text-primary"
        >
          {{ tipoPagamento === 'avulso' ? 'Pagamento Avulso' : 'Assinatura Recorrente' }} ({{ periodoSelecionado === 'anual' ? 'Anual' : 'Mensal' }})
        </span>
      </div>

      <!-- Container do Stripe Checkout Incorporado com Tema Escuro -->
      <div class="min-h-[450px] w-full rounded-[12px] bg-[#121216] border border-white/[0.08] p-3 md:p-5 shadow-2xl overflow-hidden">
        <div id="stripe-checkout-mount"></div>
      </div>
    </div>

    <!-- MODO APRESENTAÇÃO / SELEÇÃO DE PLANO -->
    <div v-else class="relative z-10 flex flex-col items-center text-center">
      <!-- Indicador de Status Telemetria -->
      <div class="mb-2.5 flex items-center gap-2">
        <span class="inline-block h-2 w-2 rounded-full bg-primary"></span>
        <span class="font-mono text-[11px] font-bold tracking-widest text-primary uppercase">Plano Gestão Motoca PRO</span>
      </div>

      <h2 class="font-headline text-2xl font-bold tracking-tight text-[#F8F8FA] sm:text-3xl">
        {{ titulo || 'Desbloqueie o Máximo Potencial do Seu Dia a Dia' }}
      </h2>
      
      <p class="mt-2 max-w-md font-body text-xs sm:text-sm text-[#9E9EA8] leading-relaxed">
        {{ descricao || 'Tenha acesso completo a relatórios de custo por KM, metas inteligentes de faturamento e cofres dedicados de manutenção.' }}
      </p>

      <!-- Checklist de Telemetria PRO -->
      <div class="my-5 w-full max-w-md rounded-[10px] border border-white/[0.06] bg-[#141419] p-3.5 text-left">
        <div class="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
          <div class="flex items-center gap-2.5 text-[#F8F8FA]">
            <span class="material-symbols-outlined text-base text-primary">bar_chart</span>
            <span class="font-body text-xs font-medium">Custo por KM & Rendimento</span>
          </div>
          <div class="flex items-center gap-2.5 text-[#F8F8FA]">
            <span class="material-symbols-outlined text-base text-primary">flag</span>
            <span class="font-body text-xs font-medium">Metas Semanais & Alertas</span>
          </div>
          <div class="flex items-center gap-2.5 text-[#F8F8FA]">
            <span class="material-symbols-outlined text-base text-primary">savings</span>
            <span class="font-body text-xs font-medium">Cofres Manutenção & IPVA</span>
          </div>
          <div class="flex items-center gap-2.5 text-[#F8F8FA]">
            <span class="material-symbols-outlined text-base text-primary">insights</span>
            <span class="font-body text-xs font-medium">Recomendações de Lucro</span>
          </div>
        </div>
      </div>

      <!-- Seletor de Período (Mensal vs Anual) -->
      <div class="mb-4 flex w-full max-w-md gap-2 rounded-[10px] bg-[#141419] p-1.5 border border-white/[0.06]" role="radiogroup" aria-label="Selecione o plano">
        <button
          type="button"
          data-testid="plano-mensal"
          role="radio"
          :aria-checked="periodoSelecionado === 'mensal'"
          @click="periodoSelecionado = 'mensal'"
          class="flex-1 rounded-[8px] py-2.5 px-3 text-center transition-all cursor-pointer focus:outline-none"
          :class="periodoSelecionado === 'mensal'
            ? 'bg-[#1E1E26] text-white border border-white/[0.12] shadow-sm'
            : 'text-[#9E9EA8] hover:text-white border border-transparent'"
        >
          <div class="font-headline text-[11px] font-bold uppercase tracking-wider">Mensal</div>
          <div class="mt-0.5 font-headline font-bold text-sm text-primary">
            R$ 14,90 <span class="font-body text-[10px] font-normal text-[#9E9EA8]">{{ tipoPagamento === 'avulso' ? '/30 dias' : '/mês' }}</span>
          </div>
        </button>

        <button
          type="button"
          data-testid="plano-anual"
          role="radio"
          :aria-checked="periodoSelecionado === 'anual'"
          @click="periodoSelecionado = 'anual'"
          class="relative flex-1 rounded-[8px] py-2.5 px-3 text-center transition-all cursor-pointer focus:outline-none"
          :class="periodoSelecionado === 'anual'
            ? 'bg-[#1E1E26] text-white border border-white/[0.12] shadow-sm'
            : 'text-[#9E9EA8] hover:text-white border border-transparent'"
        >
          <span class="absolute -top-2 right-2 rounded-[4px] bg-primary px-1.5 py-0.5 text-[9px] font-mono font-black uppercase text-[#0A0A0C] tracking-tight">
            33% OFF
          </span>
          <div class="font-headline text-[11px] font-bold uppercase tracking-wider">Anual</div>
          <div class="mt-0.5 font-headline font-bold text-sm text-primary">
            R$ 119,90 <span class="font-body text-[10px] font-normal text-[#9E9EA8]">{{ tipoPagamento === 'avulso' ? '/1 ano' : '/ano (~R$ 9,99/mês)' }}</span>
          </div>
        </button>
      </div>

      <!-- Escolha de Modalidade (Pagamento Avulso vs Assinatura Recorrente) -->
      <div class="mb-4 flex w-full max-w-md flex-col gap-2 text-left">
        <span class="font-mono text-[10px] font-bold uppercase tracking-widest text-[#9E9EA8]">
          Modalidade de Pagamento
        </span>
        <div class="grid grid-cols-2 gap-2">
          <!-- Opção PAGAMENTO AVULSO -->
          <button
            type="button"
            data-testid="tipo-avulso"
            @click="tipoPagamento = 'avulso'"
            class="flex items-start justify-between rounded-[10px] border p-2.5 sm:p-3 transition-all cursor-pointer"
            :class="tipoPagamento === 'avulso'
              ? 'border-primary/80 bg-primary/[0.08] text-white ring-1 ring-primary/40'
              : 'border-white/[0.06] bg-[#141419] text-[#9E9EA8] hover:border-white/[0.15] hover:text-white'"
          >
            <div>
              <div class="font-headline text-[11px] sm:text-xs font-bold text-[#F8F8FA] flex items-center gap-1.5">
                <span class="inline-block h-1.5 w-1.5 rounded-full" :class="tipoPagamento === 'avulso' ? 'bg-primary' : 'bg-[#666672]'"></span>
                Pagamento Avulso
              </div>
              <div class="font-body text-[10px] sm:text-[11px] font-medium text-white/90 mt-1">Pix ou Cartão</div>
              <div class="font-body text-[9px] sm:text-[10px] text-[#9E9EA8]">Sem renovação automática</div>
            </div>
            <span v-if="tipoPagamento === 'avulso'" class="material-symbols-outlined text-sm sm:text-base text-primary shrink-0 ml-1">check_circle</span>
          </button>

          <!-- Opção ASSINATURA RECORRENTE -->
          <button
            type="button"
            data-testid="tipo-recorrente"
            @click="tipoPagamento = 'recorrente'"
            class="flex items-start justify-between rounded-[10px] border p-2.5 sm:p-3 transition-all cursor-pointer"
            :class="tipoPagamento === 'recorrente'
              ? 'border-primary/80 bg-primary/[0.08] text-white ring-1 ring-primary/40'
              : 'border-white/[0.06] bg-[#141419] text-[#9E9EA8] hover:border-white/[0.15] hover:text-white'"
          >
            <div>
              <div class="font-headline text-[11px] sm:text-xs font-bold text-[#F8F8FA] flex items-center gap-1.5">
                <span class="inline-block h-1.5 w-1.5 rounded-full" :class="tipoPagamento === 'recorrente' ? 'bg-primary' : 'bg-[#666672]'"></span>
                Assinatura Recorrente
              </div>
              <div class="font-body text-[10px] sm:text-[11px] font-medium text-white/90 mt-1">Cartão de Crédito</div>
              <div class="font-body text-[9px] sm:text-[10px] text-[#9E9EA8]">Renovação automática</div>
            </div>
            <span v-if="tipoPagamento === 'recorrente'" class="material-symbols-outlined text-sm sm:text-base text-primary shrink-0 ml-1">check_circle</span>
          </button>
        </div>

        <!-- Mensagem explicativa sobre Pix (Sem emoji, com Material Icon) -->
        <div class="flex items-center justify-center gap-1.5 pt-1 text-[11px] text-[#9E9EA8]">
          <span class="material-symbols-outlined text-sm text-primary">info</span>
          <span>Para pagamento via <strong class="text-white font-medium">Pix</strong>, selecione a opção <strong class="text-white font-medium">Pagamento Avulso</strong>.</span>
        </div>
      </div>

      <!-- Erro ao Iniciar Assinatura -->
      <div v-if="erro" class="mb-4 max-w-md rounded-[8px] border border-red-500/30 bg-red-500/10 p-3 text-xs text-red-200">
        {{ erro }}
      </div>

      <!-- Botão de Ação CTA (Cockpit Primary Button) -->
      <button
        type="button"
        data-testid="btn-cta-assinar"
        @click="assinar"
        :disabled="carregando"
        class="w-full max-w-sm min-h-[48px] rounded-[10px] bg-primary px-6 py-3.5 text-sm font-headline font-bold uppercase tracking-wider text-[#0A0A0C] shadow-md transition-all hover:bg-primary-dim active:scale-[0.98] disabled:opacity-50 cursor-pointer focus:outline-none focus:ring-2 focus:ring-primary/50"
      >
        <span v-if="carregando" class="flex items-center justify-center gap-2">
          <svg class="h-4 w-4 animate-spin text-[#0A0A0C]" fill="none" viewBox="0 0 24 24" aria-hidden="true">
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
      <div class="mt-4 flex flex-wrap items-center justify-center gap-2 text-[11px] font-medium text-[#9E9EA8]">
        <span class="flex items-center gap-1">
          <span class="material-symbols-outlined text-sm text-primary">verified_user</span>
          <span>Pix, Cartões de Crédito, Apple Pay & Google Pay</span>
        </span>
        <span aria-hidden="true" class="text-white/20">•</span>
        <span class="flex items-center gap-1">
          <span class="material-symbols-outlined text-sm text-primary">lock</span>
          <span>Processamento seguro via Stripe</span>
        </span>
      </div>

      <!-- Termos e Privacidade de Assinatura -->
      <div class="mt-3 text-center text-[10px] text-[#666672]">
        Ao continuar, você concorda com nossos
        <router-link to="/termos" target="_blank" class="underline text-[#9E9EA8] hover:text-white">Termos de Uso</router-link>
        e
        <router-link to="/privacidade" target="_blank" class="underline text-[#9E9EA8] hover:text-white">Política de Privacidade</router-link>.
      </div>
    </div>
  </div>
</template>
