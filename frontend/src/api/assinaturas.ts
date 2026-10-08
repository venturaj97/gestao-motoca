import api from './client'
import type { AssinaturaStatusResposta, PrecosAssinaturaResposta } from '@/types'

export async function obterStatusAssinatura(): Promise<AssinaturaStatusResposta> {
  const res = await api.get<AssinaturaStatusResposta>('/assinaturas/status')
  return res.data
}

export async function obterPrecosAssinatura(): Promise<PrecosAssinaturaResposta> {
  const res = await api.get<PrecosAssinaturaResposta>('/assinaturas/precos')
  return res.data
}

export async function criarCheckoutStripe(priceId: string): Promise<{ client_secret: string; checkout_url?: string }> {
  const res = await api.post<{ client_secret: string; checkout_url?: string }>('/assinaturas/checkout', {
    price_id: priceId,
  })
  return res.data
}

export async function cancelarAssinaturaStripe(): Promise<{ mensagem: string }> {
  const res = await api.post<{ mensagem: string }>('/assinaturas/cancelar')
  return res.data
}

export async function abrirPortalStripe(): Promise<{ portal_url: string }> {
  const res = await api.post<{ portal_url: string }>('/assinaturas/portal')
  return res.data
}

export async function confirmarRetornoAssinatura(params?: {
  order_nsu?: string
  transaction_nsu?: string
  session_id?: string
}): Promise<{ sucesso: boolean; plano: string; meses?: number; dias?: number; ja_processado?: boolean }> {
  const res = await api.post<{ sucesso: boolean; plano: string; meses?: number; dias?: number; ja_processado?: boolean }>(
    '/assinaturas/confirmar-retorno',
    null,
    { params }
  )
  return res.data
}




