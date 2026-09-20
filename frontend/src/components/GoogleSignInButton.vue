<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { loginGoogle, obterGoogleClientId } from '@/api/auth'

const props = withDefaults(
  defineProps<{
    buttonText?: 'signin_with' | 'signup_with' | 'continue_with'
  }>(),
  {
    buttonText: 'continue_with',
  }
)

const emit = defineEmits<{
  (e: 'erro', mensagem: string): void
  (e: 'sucesso'): void
}>()

const router = useRouter()
const authStore = useAuthStore()

const containerRef = ref<HTMLDivElement | null>(null)
const carregando = ref(false)

const googleClientId = ref<string>(import.meta.env.VITE_GOOGLE_CLIENT_ID || '')

async function carregarClientIdSeNecessario(): Promise<string> {
  if (googleClientId.value) return googleClientId.value
  try {
    const res = await obterGoogleClientId()
    if (res?.client_id) {
      googleClientId.value = res.client_id
      return res.client_id
    }
  } catch (e) {
    console.warn('Não foi possível obter o Google Client ID do servidor:', e)
  }
  return ''
}

async function handleCredentialResponse(response: any) {
  console.log('[GoogleSignIn] Recebido callback do Google Identity Services')
  if (!response?.credential) {
    emit('erro', 'Nenhuma credencial recebida do Google.')
    return
  }

  carregando.value = true
  try {
    console.log('[GoogleSignIn] Enviando credencial ao backend...')
    const dados = await loginGoogle(response.credential)
    console.log('[GoogleSignIn] Login autorizado, salvando tokens...')
    authStore.salvarToken(dados.access_token, dados.refresh_token)
    await authStore.carregarUsuario()
    console.log('[GoogleSignIn] Usuário carregado com sucesso. Redirecionando...')
    emit('sucesso')
    try {
      await router.push({ name: 'dashboard' })
    } catch {
      window.location.href = '/'
    }
  } catch (err: any) {
    console.error('[GoogleSignIn] Erro no login Google:', err)
    const detalhe = err?.response?.data?.detail || 'Não foi possível autenticar com o Google. Tente novamente.'
    emit('erro', detalhe)
  } finally {
    carregando.value = false
  }
}

async function inicializarBotaoGoogle() {
  const cid = await carregarClientIdSeNecessario()
  if (!cid) {
    console.error('Google Client ID não encontrado nem no Vite nem no Backend.')
    return
  }

  const g = (window as any).google
  if (!g?.accounts?.id || !containerRef.value) return

  try {
    g.accounts.id.initialize({
      client_id: cid,
      callback: handleCredentialResponse,
      auto_select: false,
      cancel_on_tap_outside: true,
    })

    // Renderiza o botão oficial do Google com tema escuro
    containerRef.value.innerHTML = ''
    g.accounts.id.renderButton(containerRef.value, {
      theme: 'filled_black',
      size: 'large',
      type: 'standard',
      shape: 'rectangular',
      text: props.buttonText,
      logo_alignment: 'left',
      width: 320,
      locale: 'pt-BR',
    })
  } catch (e) {
    console.warn('Erro ao inicializar botão do Google:', e)
  }
}

onMounted(() => {
  // Se o script da Google já carregou, inicializa direto; se não, aguarda evento ou checa periodicamente
  if ((window as any).google?.accounts?.id) {
    inicializarBotaoGoogle()
  } else {
    let tentativas = 0
    const intervalo = setInterval(() => {
      tentativas++
      if ((window as any).google?.accounts?.id) {
        clearInterval(intervalo)
        inicializarBotaoGoogle()
      } else if (tentativas > 25) {
        clearInterval(intervalo)
      }
    }, 200)
  }
})
</script>

<template>
  <div class="w-full flex flex-col items-center">
    <div v-if="carregando" class="flex items-center gap-2 py-3 text-xs font-label uppercase tracking-widest text-primary-fixed">
      <span class="inline-block w-4 h-4 border-2 border-primary-fixed border-t-transparent rounded-full animate-spin"></span>
      <span>Conectando com o Google...</span>
    </div>
    
    <div
      v-show="!carregando"
      ref="containerRef"
      class="w-full flex justify-center min-h-[44px] transition-opacity duration-200"
    ></div>
  </div>
</template>
