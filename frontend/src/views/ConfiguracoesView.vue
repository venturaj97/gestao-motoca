<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useMotoStore } from '@/stores/moto'
import { useAuthStore } from '@/stores/auth'
import OverlayAssinaturaPro from '@/components/OverlayAssinaturaPro.vue'
import { abrirPortalStripe, confirmarRetornoAssinatura } from '@/api/assinaturas'

import { atualizarMoto } from '@/api/motos'
import { listarCategorias, criarCategoria, atualizarCategoria, excluirCategoria } from '@/api/categorias'
import { listarLancamentos, atualizarLancamento, excluirLancamento } from '@/api/lancamentos'
import type {
  CategoriaResposta,
  GrupoDespesa,
  LancamentoCriar,
  LancamentoResposta,
  MotoUsuarioAtualizar,
  PeriodoLancamento,
  TipoLancamento,
} from '@/types'
import AppDateInput from '@/components/AppDateInput.vue'
import AppLayout from '@/components/AppLayout.vue'

import { alterarSenhaLogado } from '@/api/recuperacao'

const router = useRouter()
const route = useRoute()
const motoStore = useMotoStore()
const authStore = useAuthStore()

type AbaConfig = 'MOTO' | 'CATEGORIAS' | 'LANCAMENTOS' | 'SEGURANCA' | 'PLANO' | 'SUPORTE'
const abaAtiva = ref<AbaConfig>('MOTO')


const avisoAssinatura = ref('')
const mostrarRenovacaoPix = ref(false)

// Estados para alteração de senha estando logado
const senhaAtual = ref('')
const novaSenha = ref('')
const confirmaNovaSenha = ref('')
const mostrarSenhaAtual = ref(false)
const mostrarNovaSenha = ref(false)
const mostrarConfirmaNovaSenha = ref(false)
const enviandoSenha = ref(false)
const erroSenha = ref('')
const sucessoSenha = ref('')

async function handleAlterarSenha() {
  if (!senhaAtual.value || !novaSenha.value) {
    erroSenha.value = 'Preencha a senha atual e a nova senha.'
    return
  }
  if (novaSenha.value !== confirmaNovaSenha.value) {
    erroSenha.value = 'A confirmação de senha não confere.'
    return
  }
  if (novaSenha.value.length < 6) {
    erroSenha.value = 'A nova senha deve ter no mínimo 6 caracteres.'
    return
  }

  erroSenha.value = ''
  sucessoSenha.value = ''
  enviandoSenha.value = true

  try {
    const res = await alterarSenhaLogado({
      senha_atual: senhaAtual.value,
      nova_senha: novaSenha.value,
    })
    sucessoSenha.value = res.mensagem || 'Senha alterada com sucesso.'
    senhaAtual.value = ''
    novaSenha.value = ''
    confirmaNovaSenha.value = ''
  } catch (e: any) {
    erroSenha.value = e?.response?.data?.detail || 'Erro ao alterar senha. Verifique a senha atual.'
  } finally {
    enviandoSenha.value = false
  }
}


const moto = computed(() => motoStore.motoAtiva)

const editandoMoto = ref(false)
const enviandoMoto = ref(false)
const erroMoto = ref('')
const sucessoMoto = ref('')
const kmAtual = ref('')
const cor = ref('')
const intervaloOleo = ref('1500')
const intervalosSugeridos = [1000, 1500, 2000, 3000, 5000]

function iniciarEdicaoMoto() {
  if (!moto.value) return
  kmAtual.value = moto.value.km_atual?.toString() ?? ''
  cor.value = moto.value.cor ?? ''
  intervaloOleo.value = moto.value.intervalo_troca_oleo_km?.toString() ?? '1500'
  editandoMoto.value = true
  erroMoto.value = ''
}

function cancelarEdicaoMoto() {
  editandoMoto.value = false
  erroMoto.value = ''
}

async function salvarMoto() {
  if (!moto.value) return
  erroMoto.value = ''
  sucessoMoto.value = ''

  const km = kmAtual.value ? parseInt(kmAtual.value, 10) : undefined
  if (kmAtual.value && (isNaN(km!) || km! < 0)) {
    erroMoto.value = 'KM inválido.'
    return
  }

  const intervalo = intervaloOleo.value ? parseInt(intervaloOleo.value, 10) : undefined
  if (intervaloOleo.value && (isNaN(intervalo!) || intervalo! < 100)) {
    erroMoto.value = 'Intervalo de troca de óleo inválido (mínimo 100 km).'
    return
  }

  enviandoMoto.value = true
  try {
    const payload: MotoUsuarioAtualizar = {}
    if (km !== undefined) payload.km_atual = km
    if (cor.value.trim()) payload.cor = cor.value.trim()
    if (intervalo !== undefined) payload.intervalo_troca_oleo_km = intervalo

    const atualizada = await atualizarMoto(moto.value.id, payload)
    const idx = motoStore.motos.findIndex(m => m.id === atualizada.id)
    if (idx >= 0) motoStore.motos[idx] = atualizada
    sucessoMoto.value = 'Moto atualizada com sucesso.'
    editandoMoto.value = false
  } catch {
    erroMoto.value = 'Não foi possível salvar os dados da moto.'
  } finally {
    enviandoMoto.value = false
  }
}

const categorias = ref<CategoriaResposta[]>([])
const carregandoCategorias = ref(false)
const enviandoCategoria = ref(false)
const erroCategoria = ref('')
const sucessoCategoria = ref('')

const novaCategoriaNome = ref('')
const novaCategoriaTipo = ref<TipoLancamento>('DESPESA')
const novaCategoriaGrupo = ref<GrupoDespesa>('GERAL')

const editCategoriaId = ref<number | null>(null)
const editCategoriaNome = ref('')
const editCategoriaGrupo = ref<GrupoDespesa>('GERAL')

const gruposDespesa: GrupoDespesa[] = ['GERAL', 'MANUTENCAO', 'ABASTECIMENTO', 'IMPOSTO']

const categoriasGanhos = computed(() => categorias.value.filter(c => c.tipo === 'GANHO'))
const categoriasDespesas = computed(() => categorias.value.filter(c => c.tipo === 'DESPESA'))

async function carregarCategorias() {
  carregandoCategorias.value = true
  erroCategoria.value = ''
  try {
    categorias.value = await listarCategorias()
  } catch {
    erroCategoria.value = 'Erro ao carregar categorias.'
  } finally {
    carregandoCategorias.value = false
  }
}

async function criarNovaCategoria() {
  if (!novaCategoriaNome.value.trim()) {
    erroCategoria.value = 'Informe o nome da categoria.'
    return
  }
  enviandoCategoria.value = true
  erroCategoria.value = ''
  sucessoCategoria.value = ''
  try {
    await criarCategoria({
      nome: novaCategoriaNome.value.trim(),
      tipo: novaCategoriaTipo.value,
      grupo_despesa: novaCategoriaTipo.value === 'DESPESA' ? novaCategoriaGrupo.value : null,
    })
    novaCategoriaNome.value = ''
    novaCategoriaTipo.value = 'DESPESA'
    novaCategoriaGrupo.value = 'GERAL'
    sucessoCategoria.value = 'Categoria criada.'
    await carregarCategorias()
  } catch {
    erroCategoria.value = 'Não foi possível criar a categoria.'
  } finally {
    enviandoCategoria.value = false
  }
}

function iniciarEdicaoCategoria(cat: CategoriaResposta) {
  editCategoriaId.value = cat.id
  editCategoriaNome.value = cat.nome
  editCategoriaGrupo.value = (cat.grupo_despesa ?? 'GERAL') as GrupoDespesa
}

function cancelarEdicaoCategoria() {
  editCategoriaId.value = null
  editCategoriaNome.value = ''
}

async function salvarCategoria() {
  if (!editCategoriaId.value) return
  if (!editCategoriaNome.value.trim()) {
    erroCategoria.value = 'Nome da categoria é obrigatório.'
    return
  }
  enviandoCategoria.value = true
  erroCategoria.value = ''
  try {
    const atual = categorias.value.find(c => c.id === editCategoriaId.value)
    await atualizarCategoria(editCategoriaId.value, {
      nome: editCategoriaNome.value.trim(),
      grupo_despesa: atual?.tipo === 'DESPESA' ? editCategoriaGrupo.value : null,
    })
    sucessoCategoria.value = 'Categoria atualizada.'
    editCategoriaId.value = null
    await carregarCategorias()
  } catch {
    erroCategoria.value = 'Não foi possível atualizar a categoria.'
  } finally {
    enviandoCategoria.value = false
  }
}

async function removerCategoria(id: number) {
  if (!confirm('Deseja excluir esta categoria?')) return
  erroCategoria.value = ''
  sucessoCategoria.value = ''
  try {
    await excluirCategoria(id)
    sucessoCategoria.value = 'Categoria removida.'
    await carregarCategorias()
  } catch {
    erroCategoria.value = 'Não foi possível remover a categoria.'
  }
}

function formatarDataIsoLocal(d: Date = new Date()): string {
  const ano = d.getFullYear()
  const mes = String(d.getMonth() + 1).padStart(2, '0')
  const dia = String(d.getDate()).padStart(2, '0')
  return `${ano}-${mes}-${dia}`
}

function formatarIsoParaBr(iso: string): string {
  if (!iso) return ''
  const [ano, mes, dia] = iso.split('-')
  if (!ano || !mes || !dia) return iso
  return `${dia}/${mes}/${ano}`
}

const lancamentos = ref<LancamentoResposta[]>([])
const carregandoLancamentos = ref(false)
const erroLancamento = ref('')
const sucessoLancamento = ref('')
const lancTipoFiltro = ref<TipoLancamento | 'TODOS'>('TODOS')
const hojeIso = formatarDataIsoLocal()
const lancDataInicio = ref(formatarDataIsoLocal())
const lancDataFim = ref(formatarDataIsoLocal())

watch(lancDataInicio, (novaData) => {
  if (!novaData) return
  if (novaData > hojeIso) {
    lancDataInicio.value = hojeIso
  } else if (lancDataFim.value && novaData > lancDataFim.value) {
    lancDataFim.value = novaData
  }
})

watch(lancDataFim, (novaData) => {
  if (!novaData) return
  if (novaData > hojeIso) {
    lancDataFim.value = hojeIso
  } else if (lancDataInicio.value && novaData < lancDataInicio.value) {
    lancDataInicio.value = novaData
  }
})

function aoAlterarLancDataInicio(novaData: string): void {
  if (!novaData) return
  lancDataInicio.value = novaData > hojeIso ? hojeIso : novaData
  if (lancDataFim.value && lancDataInicio.value > lancDataFim.value) {
    lancDataFim.value = lancDataInicio.value
  }
  carregarLancamentos(1)
}

function aoAlterarLancDataFim(novaData: string): void {
  if (!novaData) return
  lancDataFim.value = novaData > hojeIso ? hojeIso : novaData
  if (lancDataInicio.value && lancDataFim.value < lancDataInicio.value) {
    lancDataInicio.value = lancDataFim.value
  }
  carregarLancamentos(1)
}
const lancPagina = ref(1)
const lancTotalPaginas = ref(1)
const lancTotal = ref(0)

const editLancId = ref<number | null>(null)
const editLancCategoriaId = ref<number | null>(null)
const editLancValor = ref('')
const editLancDescricao = ref('')
const editLancData = ref('')
const editLancPeriodo = ref<PeriodoLancamento | null>(null)
const editLancMinutos = ref<number | null>(null)
const editLancKm = ref<string | null>(null)
const editLancTipo = ref<TipoLancamento>('DESPESA')
const editLancMotoId = ref<number | null>(null)
const enviandoLancamento = ref(false)

const categoriasParaEdicaoLancamento = computed(() =>
  categorias.value.filter(c => c.tipo === editLancTipo.value)
)

async function carregarLancamentos(pagina = lancPagina.value) {
  carregandoLancamentos.value = true
  erroLancamento.value = ''
  try {
    const res = await listarLancamentos({
      tipo: lancTipoFiltro.value === 'TODOS' ? undefined : lancTipoFiltro.value,
      data_inicio: lancDataInicio.value || undefined,
      data_fim: lancDataFim.value || undefined,
      pagina,
      limite: 10,
    })
    lancamentos.value = res.itens
    lancPagina.value = res.pagina
    lancTotalPaginas.value = res.total_paginas
    lancTotal.value = res.total
  } catch {
    erroLancamento.value = 'Não foi possível carregar lançamentos.'
  } finally {
    carregandoLancamentos.value = false
  }
}

function iniciarEdicaoLancamento(l: LancamentoResposta) {
  editLancId.value = l.id
  editLancCategoriaId.value = l.categoria_id
  editLancValor.value = String(Number(l.valor).toFixed(2)).replace('.', ',')
  editLancDescricao.value = l.descricao ?? ''
  editLancData.value = l.data_lancamento
  editLancPeriodo.value = l.periodo
  editLancMinutos.value = l.minutos_corrida
  editLancKm.value = l.km_corrida
  editLancTipo.value = l.tipo
  editLancMotoId.value = l.moto_usuario_id
}

function cancelarEdicaoLancamento() {
  editLancId.value = null
  editLancValor.value = ''
  editLancDescricao.value = ''
}

async function salvarLancamento() {
  if (!editLancId.value || !editLancCategoriaId.value) return
  const valor = Number(editLancValor.value.replace(',', '.'))
  if (!valor || valor <= 0) {
    erroLancamento.value = 'Valor inválido.'
    return
  }

  const payload: LancamentoCriar = {
    categoria_id: editLancCategoriaId.value,
    tipo: editLancTipo.value,
    valor,
    descricao: editLancDescricao.value || undefined,
    periodo: editLancTipo.value === 'GANHO' ? (editLancPeriodo.value ?? undefined) : undefined,
    minutos_corrida: editLancPeriodo.value === 'CORRIDA' ? (editLancMinutos.value ?? undefined) : undefined,
    km_corrida: editLancPeriodo.value === 'CORRIDA' && editLancKm.value ? Number(editLancKm.value) : undefined,
    data_lancamento: editLancData.value || undefined,
    moto_usuario_id: editLancMotoId.value ?? undefined,
  }

  enviandoLancamento.value = true
  erroLancamento.value = ''
  sucessoLancamento.value = ''
  try {
    await atualizarLancamento(editLancId.value, payload)
    sucessoLancamento.value = 'Lançamento atualizado.'
    editLancId.value = null
    await carregarLancamentos(1)
  } catch {
    erroLancamento.value = 'Não foi possível atualizar o lançamento.'
  } finally {
    enviandoLancamento.value = false
  }
}

async function removerLancamento(id: number) {
  if (!confirm('Deseja excluir este lançamento?')) return
  erroLancamento.value = ''
  sucessoLancamento.value = ''
  try {
    await excluirLancamento(id)
    sucessoLancamento.value = 'Lançamento excluído.'
    await carregarLancamentos(1)
  } catch {
    erroLancamento.value = 'Não foi possível excluir o lançamento.'
  }
}

function periodoRapidoLancamentos(dias: number) {
  const fim = new Date()
  const ini = new Date()
  ini.setDate(fim.getDate() - dias)
  lancDataFim.value = formatarDataIsoLocal(fim)
  lancDataInicio.value = formatarDataIsoLocal(ini)
  carregarLancamentos(1)
}

function formatarReais(valor: string | number): string {
  const n = typeof valor === 'string' ? parseFloat(valor) : valor
  if (isNaN(n)) return 'R$ 0,00'
  return n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
}

function formatarKm(km: number): string {
  return km.toLocaleString('pt-BR') + ' KM'
}

function tipoClasseBadge(tipo: TipoLancamento): string {
  return tipo === 'GANHO'
    ? 'bg-primary-container/10 text-primary-container border-primary-container/40'
    : 'bg-secondary/10 text-secondary border-secondary/40'
}

const carregandoPortal = ref(false)

async function gerenciarNoPortalStripe() {
  try {
    carregandoPortal.value = true
    const res = await abrirPortalStripe()
    if (res.portal_url) {
      window.location.href = res.portal_url
    }
  } catch (e: any) {
    avisoAssinatura.value = e?.response?.data?.detail || 'Erro ao abrir portal do Stripe.'
  } finally {
    carregandoPortal.value = false
  }
}

function sincronizarAbaComRota() {
  if (route.name === 'plano' || route.path === '/plano' || route.query.aba === 'PLANO') {
    abaAtiva.value = 'PLANO'
  } else if (route.name === 'suporte' || route.path === '/suporte' || route.query.aba === 'SUPORTE') {
    abaAtiva.value = 'SUPORTE'
  } else {
    if (abaAtiva.value === 'PLANO' || abaAtiva.value === 'SUPORTE') {
      abaAtiva.value = 'MOTO'
    }
  }
}

function selecionarAba(aba: AbaConfig) {
  abaAtiva.value = aba
  if (aba === 'PLANO') {
    if (route.name !== 'plano' && route.path !== '/plano') {
      router.push({ name: 'plano' })
    }
  } else if (aba === 'SUPORTE') {
    if (route.name !== 'suporte' && route.path !== '/suporte') {
      router.push({ name: 'suporte' })
    }
  } else {
    if (route.name !== 'configuracoes' && route.path !== '/configuracoes') {
      router.push({ name: 'configuracoes' })
    }
  }
}

watch(
  () => [route.path, route.query.aba],
  () => {
    sincronizarAbaComRota()
  },
  { immediate: true },
)

onMounted(async () => {
  sincronizarAbaComRota()
  await authStore.carregarStatusAssinatura()

  if (route.query.assinatura === 'sucesso') {
    abaAtiva.value = 'PLANO'
    const orderNsu = (route.query.order_nsu as string) || undefined
    const txNsu = (route.query.transaction_nsu as string) || (route.query.slug as string) || (route.query.transaction_id as string) || (route.query.session_id as string) || undefined
    const txKey = `gm_tx_${orderNsu || txNsu || 'sucesso'}`

    if (!sessionStorage.getItem(txKey)) {
      sessionStorage.setItem(txKey, '1')
      try {
        await confirmarRetornoAssinatura({
          order_nsu: orderNsu,
          transaction_nsu: txNsu,
        })
      } catch (e) {
        console.error('Erro ao confirmar retorno da assinatura:', e)
      }
    }

    if (route.query.gateway === 'infinitepay') {
      avisoAssinatura.value = 'Pagamento via InfinitePay recebido com sucesso! Sua conta agora é Gestão Motoca PRO.'
    } else {
      avisoAssinatura.value = 'Pagamento confirmado! Sua conta agora é Gestão Motoca PRO.'
    }

    // Limpa a URL imediatamente para que recarregar (F5/Refresh) não repita os parâmetros de sucesso!
    router.replace({ name: 'plano' })

    await authStore.carregarUsuario()
    await authStore.carregarStatusAssinatura()
  } else if (route.query.assinatura === 'cancelado') {
    abaAtiva.value = 'PLANO'
    avisoAssinatura.value = 'O pagamento não foi concluído. Se precisar de ajuda, entre em contato.'
    router.replace({ name: 'plano' })
  }
  await Promise.all([carregarCategorias(), carregarLancamentos(1)])
})
</script>

<template>
  <AppLayout>
  <div class="bg-background text-on-surface font-body min-h-screen">
    <main class="px-5 py-5 lg:px-8 lg:py-6 space-y-4 max-w-4xl mx-auto pb-36 lg:pb-12">
      <div>
        <p class="font-label text-[9px] font-bold tracking-[0.25em] text-on-surface-variant uppercase mb-1">CENTRO DE CONTROLE</p>
        <h2 class="font-headline font-extrabold text-3xl uppercase tracking-tight">CONFIGURAÇÕES</h2>
      </div>

      <div class="grid grid-cols-3 sm:grid-cols-6 gap-1.5 font-mono">
        <button
          class="h-10 font-label text-[9px] font-bold tracking-widest uppercase border rounded-lg truncate px-1 cursor-pointer transition-colors"
          :class="abaAtiva === 'MOTO' ? 'bg-primary-container text-on-primary-fixed border-primary-container' : 'bg-surface-container text-on-surface-variant border-outline-variant hover:bg-surface-container-high'"
          @click="selecionarAba('MOTO')"
        >MOTO</button>
        <button
          class="h-10 font-label text-[9px] font-bold tracking-widest uppercase border rounded-lg truncate px-1 cursor-pointer transition-colors"
          :class="abaAtiva === 'CATEGORIAS' ? 'bg-primary-container text-on-primary-fixed border-primary-container' : 'bg-surface-container text-on-surface-variant border-outline-variant hover:bg-surface-container-high'"
          @click="selecionarAba('CATEGORIAS')"
        >CATEGORIAS</button>
        <button
          class="h-10 font-label text-[9px] font-bold tracking-widest uppercase border rounded-lg truncate px-1 cursor-pointer transition-colors"
          :class="abaAtiva === 'LANCAMENTOS' ? 'bg-primary-container text-on-primary-fixed border-primary-container' : 'bg-surface-container text-on-surface-variant border-outline-variant hover:bg-surface-container-high'"
          @click="selecionarAba('LANCAMENTOS')"
        >LANÇAMENTOS</button>
        <button
          class="h-10 font-label text-[9px] font-bold tracking-widest uppercase border rounded-lg truncate px-1 cursor-pointer transition-colors"
          :class="abaAtiva === 'SEGURANCA' ? 'bg-primary-container text-on-primary-fixed border-primary-container' : 'bg-surface-container text-on-surface-variant border-outline-variant hover:bg-surface-container-high'"
          @click="selecionarAba('SEGURANCA')"
        >SENHA</button>
        <button
          class="h-10 font-label text-[9px] font-bold tracking-widest uppercase border rounded-lg truncate px-1 flex items-center justify-center gap-1 min-h-[44px] cursor-pointer transition-colors"
          :class="abaAtiva === 'PLANO' ? 'bg-primary-container text-on-primary-fixed border-primary-container font-black' : 'bg-surface-container text-primary-container border-primary-container/30 hover:bg-surface-container-high'"
          @click="selecionarAba('PLANO')"
        >
          <span class="material-symbols-outlined text-sm">workspace_premium</span>
          <span>PLANO</span>
        </button>
        <button
          class="h-10 font-label text-[9px] font-bold tracking-widest uppercase border rounded-lg truncate px-1 flex items-center justify-center gap-1 cursor-pointer transition-colors"
          :class="abaAtiva === 'SUPORTE' ? 'bg-emerald-500 text-white border-emerald-400 font-bold' : 'bg-surface-container text-emerald-400 border-emerald-500/30 hover:bg-surface-container-high'"
          @click="selecionarAba('SUPORTE')"
        >
          <span class="material-symbols-outlined text-sm">support_agent</span>
          <span>SUPORTE</span>
        </button>
      </div>


      <section v-if="abaAtiva === 'MOTO'" class="space-y-3">
        <div v-if="!moto" class="flex flex-col items-center justify-center py-12 gap-4 text-on-surface-variant bg-surface-container p-5">
          <span class="material-symbols-outlined text-5xl opacity-30">two_wheeler</span>
          <p class="font-label text-xs tracking-widest uppercase">Nenhuma moto vinculada</p>
          <button
            class="btn-primary h-11 w-auto px-6 text-xs"
            @click="router.push({ name: 'vincular-moto' })"
          >
            <span class="material-symbols-outlined text-sm">link</span>
            VINCULAR MOTO
          </button>
        </div>

        <template v-else>
          <p class="font-label text-[9px] font-bold tracking-[0.25em] text-on-surface-variant uppercase">
            MOTO ATIVA
          </p>

          <div class="bg-surface-container-low p-4 relative rounded-xl border border-primary-container/30 overflow-hidden">
            <span class="material-symbols-outlined absolute right-4 top-4 text-5xl text-primary-container opacity-10">two_wheeler</span>

            <div class="space-y-3">
              <div>
                <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase mb-1">QUILOMETRAGEM</p>
                <p class="font-headline font-black text-2xl text-on-surface">
                  {{ moto.km_atual !== null ? formatarKm(moto.km_atual) : '—' }}
                </p>
              </div>

              <div class="h-[1px] bg-surface-container"></div>

              <div v-if="moto.placa" class="flex justify-between items-center">
                <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">PLACA</p>
                <p class="font-headline font-black text-base tracking-widest text-on-surface">{{ moto.placa }}</p>
              </div>

              <div class="flex justify-between items-center">
                <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">COR</p>
                <p class="font-label text-xs font-bold text-on-surface uppercase">{{ moto.cor || '—' }}</p>
              </div>

              <div class="flex justify-between items-center">
                <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">TROCA DE ÓLEO</p>
                <div class="text-right">
                  <p class="font-label text-xs font-bold text-amber-400 uppercase flex items-center justify-end gap-1">
                    <span class="material-symbols-outlined text-xs">oil_barrel</span>
                    A cada {{ (moto.intervalo_troca_oleo_km || 1500).toLocaleString('pt-BR') }} KM
                  </p>
                  <p class="text-[9px] font-semibold flex items-center justify-end gap-1 mt-0.5" :class="authStore.ehPro ? 'text-emerald-400' : 'text-amber-400/90'">
                    <span>{{ authStore.ehPro ? '🟢 Notificações ativas no PRO' : '🔒 Notificações exclusivas PRO' }}</span>
                  </p>
                </div>
              </div>
            </div>
          </div>
        </template>

        <div v-if="erroMoto" class="bg-error-container text-on-error-container text-xs px-3 py-2">{{ erroMoto }}</div>
        <div v-if="sucessoMoto" class="bg-primary-container/20 text-primary-container text-xs px-3 py-2">{{ sucessoMoto }}</div>

        <div v-if="editandoMoto && moto" class="bg-surface-container-low rounded-xl border border-outline-variant/30 p-4 space-y-3">
          <p class="font-label text-[9px] font-bold tracking-[0.25em] text-primary-container uppercase">ATUALIZAR DADOS DA MOTO</p>
          <div class="grid grid-cols-2 gap-2 bg-surface-container p-2 border border-outline-variant">
            <div>
              <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">KM ATUAL</p>
              <p class="font-headline text-sm font-bold text-on-surface">
                {{ moto.km_atual !== null ? formatarKm(moto.km_atual) : '—' }}
              </p>
            </div>
            <div>
              <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">COR ATUAL</p>
              <p class="font-label text-xs font-bold text-on-surface uppercase">{{ moto.cor || '—' }}</p>
            </div>
          </div>

          <div>
            <label class="block font-label text-[10px] font-bold tracking-[0.2em] text-on-surface-variant mb-1 uppercase">NOVO KM</label>
            <div class="relative">
              <input v-model="kmAtual" type="number" min="0" :placeholder="moto.km_atual?.toString() ?? '0'" class="tactical-input py-2.5 pl-3 pr-12 text-sm" />
              <span class="absolute right-3 top-1/2 -translate-y-1/2 font-label text-on-surface-variant text-xs font-bold">KM</span>
            </div>
          </div>

          <div>
            <label class="block font-label text-[10px] font-bold tracking-[0.2em] text-on-surface-variant mb-1 uppercase">COR</label>
            <input v-model="cor" type="text" placeholder="Ex: Preta, Vermelha" class="tactical-input py-2.5 px-3 text-sm" />
          </div>

          <div>
            <label class="block font-label text-[10px] font-bold tracking-[0.2em] text-on-surface-variant mb-1 uppercase">INTERVALO DA TROCA DE ÓLEO</label>
            <div class="flex flex-wrap gap-1.5 mb-2">
              <button
                v-for="sug in intervalosSugeridos"
                :key="sug"
                type="button"
                class="px-2.5 py-1 text-[10px] font-mono font-bold rounded border transition-all"
                :class="intervaloOleo === String(sug) ? 'bg-amber-400 text-amber-950 border-amber-300 font-black' : 'bg-surface-container text-on-surface-variant border-outline-variant hover:border-amber-400/50'"
                @click="intervaloOleo = String(sug)"
              >
                {{ sug.toLocaleString('pt-BR') }} KM
              </button>
            </div>
            <div class="relative">
              <input v-model="intervaloOleo" type="number" min="100" placeholder="Ex: 1500" class="tactical-input py-2.5 pl-3 pr-12 text-sm" />
              <span class="absolute right-3 top-1/2 -translate-y-1/2 font-label text-on-surface-variant text-xs font-bold">KM</span>
            </div>
            <p class="text-[10px] text-on-surface-variant/70 mt-1">Defina a cada quantos km você costuma trocar o óleo (ex: 1.000, 1.500, 2.000 ou 3.000 km).</p>
            <p v-if="authStore.ehPro" class="text-[10px] text-emerald-400 mt-1.5 flex items-center gap-1">
              <span class="material-symbols-outlined text-xs">check_circle</span>
              Como assinante PRO, você recebe notificações automáticas no painel quando estiver próximo desta marca.
            </p>
            <p v-else class="text-[10px] text-amber-300/90 mt-1.5 flex items-center gap-1">
              <span class="material-symbols-outlined text-xs">workspace_premium</span>
              Dica: O alerta e notificação de troca de óleo ao atingir esta marca é exclusivo do Plano PRO.
            </p>
          </div>

          <div class="grid grid-cols-2 gap-2 pt-1">
            <button class="h-10 border border-outline-variant bg-surface-container text-xs uppercase font-label" @click="cancelarEdicaoMoto">Cancelar</button>
            <button class="h-10 bg-primary-container text-on-primary-fixed text-xs uppercase font-label font-bold" @click="salvarMoto" :disabled="enviandoMoto">
              {{ enviandoMoto ? 'Salvando...' : 'Salvar' }}
            </button>
          </div>
        </div>
        <button v-else-if="moto" class="h-10 w-full border border-outline-variant text-xs uppercase font-label bg-surface-container hover:bg-surface-container-high" @click="iniciarEdicaoMoto">
          Editar dados da moto
        </button>
      </section>

      <section v-if="abaAtiva === 'CATEGORIAS'" class="space-y-3">
        <div v-if="erroCategoria" class="bg-error-container text-on-error-container text-xs px-3 py-2">{{ erroCategoria }}</div>
        <div v-if="sucessoCategoria" class="bg-primary-container/20 text-primary-container text-xs px-3 py-2">{{ sucessoCategoria }}</div>

        <div class="bg-surface-container p-3 space-y-2">
          <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">Nova categoria</p>
          <input v-model="novaCategoriaNome" type="text" placeholder="Nome da categoria" class="tactical-input px-3.5 py-2 text-sm" />
          <div class="grid grid-cols-2 gap-2">
            <select v-model="novaCategoriaTipo" class="tactical-input px-3.5 py-2 text-sm">
              <option value="GANHO">GANHO</option>
              <option value="DESPESA">DESPESA</option>
            </select>
            <select v-if="novaCategoriaTipo === 'DESPESA'" v-model="novaCategoriaGrupo" class="tactical-input px-3.5 py-2 text-sm">
              <option v-for="g in gruposDespesa" :key="g" :value="g">{{ g }}</option>
            </select>
          </div>
          <button class="h-10 w-full bg-primary-container text-on-primary-fixed text-xs uppercase font-label" @click="criarNovaCategoria" :disabled="enviandoCategoria">
            {{ enviandoCategoria ? 'Salvando...' : 'Criar categoria' }}
          </button>
        </div>

        <div v-if="carregandoCategorias" class="h-20 bg-surface-container-low animate-pulse"></div>
        <div v-else class="space-y-2">
          <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase">Ganhos</p>
          <div v-for="cat in categoriasGanhos" :key="cat.id" class="bg-surface-container p-3 rounded-xl border border-outline-variant/40 hover:border-primary-container/40 transition-colors">
            <div v-if="editCategoriaId !== cat.id" class="flex items-center justify-between gap-2">
              <div class="space-y-1">
                <p class="font-label text-xs font-bold">{{ cat.nome }}</p>
                <span class="inline-flex items-center h-5 px-2 rounded-md border text-[9px] uppercase font-label tracking-wider" :class="tipoClasseBadge('GANHO')">GANHO</span>
              </div>
              <div class="flex gap-1">
                <button
                  class="w-8 h-8 rounded-lg flex items-center justify-center text-on-surface-variant hover:text-primary-container border border-outline-variant cursor-pointer"
                  title="Editar"
                  @click="iniciarEdicaoCategoria(cat)"
                >
                  <span class="material-symbols-outlined text-base">edit</span>
                </button>
                <button
                  class="w-8 h-8 rounded-lg flex items-center justify-center text-on-surface-variant hover:text-secondary border border-outline-variant cursor-pointer"
                  title="Excluir"
                  @click="removerCategoria(cat.id)"
                >
                  <span class="material-symbols-outlined text-base">delete</span>
                </button>
              </div>
            </div>
            <div v-else class="space-y-2">
              <input v-model="editCategoriaNome" type="text" class="tactical-input px-3.5 py-2 text-sm" />
              <div class="grid grid-cols-2 gap-2">
                <button class="h-9 rounded-lg border border-outline-variant text-xs cursor-pointer" @click="cancelarEdicaoCategoria">Cancelar</button>
                <button class="h-9 rounded-lg bg-primary-container text-on-primary-fixed text-xs font-bold cursor-pointer" @click="salvarCategoria">Salvar</button>
              </div>
            </div>
          </div>

          <p class="font-label text-[9px] font-bold tracking-widest text-on-surface-variant uppercase mt-3">Despesas</p>
          <div v-for="cat in categoriasDespesas" :key="cat.id" class="bg-surface-container p-3 rounded-xl border border-outline-variant/40 hover:border-secondary/40 transition-colors">
            <div v-if="editCategoriaId !== cat.id" class="flex items-center justify-between gap-2">
              <div>
                <p class="font-label text-xs font-bold">{{ cat.nome }}</p>
                <div class="flex items-center gap-1.5 mt-1">
                  <span class="inline-flex items-center h-5 px-2 rounded-md border text-[9px] uppercase font-label tracking-wider" :class="tipoClasseBadge('DESPESA')">DESPESA</span>
                  <p class="font-label text-[9px] text-on-surface-variant">{{ cat.grupo_despesa }}</p>
                </div>
              </div>
              <div class="flex gap-1">
                <button
                  class="w-8 h-8 rounded-lg flex items-center justify-center text-on-surface-variant hover:text-primary-container border border-outline-variant cursor-pointer"
                  title="Editar"
                  @click="iniciarEdicaoCategoria(cat)"
                >
                  <span class="material-symbols-outlined text-base">edit</span>
                </button>
                <button
                  class="w-8 h-8 rounded-lg flex items-center justify-center text-on-surface-variant hover:text-secondary border border-outline-variant cursor-pointer"
                  title="Excluir"
                  @click="removerCategoria(cat.id)"
                >
                  <span class="material-symbols-outlined text-base">delete</span>
                </button>
              </div>
            </div>
            <div v-else class="space-y-2">
              <input v-model="editCategoriaNome" type="text" class="tactical-input px-3.5 py-2 text-sm" />
              <select v-model="editCategoriaGrupo" class="tactical-input px-3.5 py-2 text-sm">
                <option v-for="g in gruposDespesa" :key="g" :value="g">{{ g }}</option>
              </select>
              <div class="grid grid-cols-2 gap-2">
                <button class="h-9 border border-outline-variant text-xs" @click="cancelarEdicaoCategoria">Cancelar</button>
                <button class="h-9 bg-primary-container text-on-primary-fixed text-xs" @click="salvarCategoria">Salvar</button>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section v-if="abaAtiva === 'LANCAMENTOS'" class="space-y-3">
        <div class="space-y-2 bg-surface-container p-3">
          <div class="grid grid-cols-3 gap-2">
            <button class="h-9 text-[9px] uppercase border border-outline-variant" @click="periodoRapidoLancamentos(0)">Hoje</button>
            <button class="h-9 text-[9px] uppercase border border-outline-variant" @click="periodoRapidoLancamentos(7)">7 dias</button>
            <button class="h-9 text-[9px] uppercase border border-outline-variant" @click="periodoRapidoLancamentos(30)">30 dias</button>
          </div>
          <div class="grid grid-cols-2 gap-2">
            <AppDateInput
              :model-value="lancDataInicio"
              tone="system"
              :disable-future="true"
              :max="hojeIso"
              @update:model-value="aoAlterarLancDataInicio"
            />
            <AppDateInput
              :model-value="lancDataFim"
              tone="system"
              :disable-future="true"
              :min="lancDataInicio || undefined"
              :max="hojeIso"
              @update:model-value="aoAlterarLancDataFim"
            />
          </div>
          <div>
            <select
              v-model="lancTipoFiltro"
              class="tactical-input px-3.5 py-2 text-sm w-full"
              @change="carregarLancamentos(1)"
            >
              <option value="TODOS">TODOS OS TIPOS</option>
              <option value="GANHO">SOMENTE GANHOS</option>
              <option value="DESPESA">SOMENTE DESPESAS</option>
            </select>
          </div>
        </div>

        <div v-if="erroLancamento" class="bg-error-container text-on-error-container text-xs px-3 py-2">{{ erroLancamento }}</div>
        <div v-if="sucessoLancamento" class="bg-primary-container/20 text-primary-container text-xs px-3 py-2">{{ sucessoLancamento }}</div>

        <div v-if="carregandoLancamentos" class="h-20 bg-surface-container-low animate-pulse"></div>
        <div v-else-if="!lancamentos.length" class="text-center text-on-surface-variant text-xs py-6 uppercase">Nenhum lançamento</div>
        <ul v-else class="space-y-2">
          <li
            v-for="l in lancamentos"
            :key="l.id"
            class="bg-surface-container p-3 rounded-xl border border-outline-variant/40"
            :class="l.tipo === 'GANHO' ? 'hover:border-primary-container/40' : 'hover:border-secondary/40'"
          >
            <div v-if="editLancId !== l.id" class="flex items-start justify-between gap-2">
              <div>
                <p class="font-label text-[9px] text-on-surface-variant uppercase">{{ formatarIsoParaBr(l.data_lancamento) }} · {{ l.tipo }}</p>
                <p class="font-label text-xs font-bold">{{ l.categoria_nome || 'Sem categoria' }}</p>
                <p v-if="l.descricao" class="font-label text-[10px] text-on-surface-variant">{{ l.descricao }}</p>
                <span
                  class="inline-flex items-center mt-1 h-5 px-2 rounded-md border text-[9px] uppercase font-label tracking-wider"
                  :class="tipoClasseBadge(l.tipo)"
                >
                  {{ l.tipo }}
                </span>
              </div>
              <div class="text-right">
                <p class="font-headline text-sm" :class="l.tipo === 'GANHO' ? 'text-primary-container' : 'text-secondary'">{{ formatarReais(l.valor) }}</p>
                <div class="flex gap-1 justify-end mt-1">
                  <button
                    class="w-8 h-8 flex items-center justify-center text-on-surface-variant hover:text-primary-container border border-outline-variant"
                    title="Editar"
                    @click="iniciarEdicaoLancamento(l)"
                  >
                    <span class="material-symbols-outlined text-base">edit</span>
                  </button>
                  <button
                    class="w-8 h-8 flex items-center justify-center text-on-surface-variant hover:text-secondary border border-outline-variant"
                    title="Excluir"
                    @click="removerLancamento(l.id)"
                  >
                    <span class="material-symbols-outlined text-base">delete</span>
                  </button>
                </div>
              </div>
            </div>
            <div v-else class="space-y-2">
              <select v-model.number="editLancCategoriaId" class="tactical-input px-3.5 py-2 text-sm">
                <option v-for="cat in categoriasParaEdicaoLancamento" :key="cat.id" :value="cat.id">{{ cat.nome }}</option>
              </select>
              <input v-model="editLancValor" type="text" inputmode="decimal" class="tactical-input px-3.5 py-2 text-sm" placeholder="Valor" />
              <input v-model="editLancDescricao" type="text" class="tactical-input px-3.5 py-2 text-sm" placeholder="Descrição" />
              <AppDateInput v-model="editLancData" :tone="editLancTipo === 'DESPESA' ? 'despesa' : 'system'" />
              <div class="grid grid-cols-2 gap-2">
                <button class="h-9 border border-outline-variant text-xs" @click="cancelarEdicaoLancamento">Cancelar</button>
                <button class="h-9 bg-primary-container text-on-primary-fixed text-xs" :disabled="enviandoLancamento" @click="salvarLancamento">
                  {{ enviandoLancamento ? 'Salvando...' : 'Salvar' }}
                </button>
              </div>
            </div>
          </li>
        </ul>

        <div class="flex items-center justify-center gap-3" v-if="lancTotalPaginas > 1">
          <button class="w-9 h-9 border border-outline-variant" :disabled="lancPagina <= 1" @click="carregarLancamentos(lancPagina - 1)">
            <span class="material-symbols-outlined text-base">chevron_left</span>
          </button>
          <p class="font-label text-[9px] text-on-surface-variant uppercase">Pág {{ lancPagina }} / {{ lancTotalPaginas }} · {{ lancTotal }}</p>
          <button class="w-9 h-9 border border-outline-variant" :disabled="lancPagina >= lancTotalPaginas" @click="carregarLancamentos(lancPagina + 1)">
            <span class="material-symbols-outlined text-base">chevron_right</span>
          </button>
        </div>
      </section>

      <section v-if="abaAtiva === 'SEGURANCA'" class="space-y-4">
        <div class="bg-surface-container-low p-5 rounded-xl border border-primary-container/30 space-y-4">
          <div>
            <p class="font-label text-[9px] font-bold tracking-[0.25em] text-on-surface-variant uppercase mb-1">SEGURANÇA E CONTA</p>
            <h3 class="font-headline font-black text-xl text-on-surface uppercase">ALTERAR MINHA SENHA</h3>
          </div>

          <form class="space-y-4" @submit.prevent="handleAlterarSenha">
            <div>
              <label class="block font-label text-[10px] font-bold tracking-[0.2em] text-on-surface-variant mb-1 uppercase">SENHA ATUAL</label>
              <div class="relative">
                <input
                  v-model="senhaAtual"
                  :type="mostrarSenhaAtual ? 'text' : 'password'"
                  required
                  placeholder="••••••••"
                  class="tactical-input h-11 px-3 pr-10"
                />
                <button
                  type="button"
                  tabindex="-1"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-on-surface-variant hover:text-on-surface focus:outline-none flex items-center justify-center"
                  @click="mostrarSenhaAtual = !mostrarSenhaAtual"
                  :title="mostrarSenhaAtual ? 'Ocultar senha' : 'Exibir senha'"
                >
                  <span class="material-symbols-outlined text-lg">
                    {{ mostrarSenhaAtual ? 'visibility_off' : 'visibility' }}
                  </span>
                </button>
              </div>
            </div>

            <div>
              <label class="block font-label text-[10px] font-bold tracking-[0.2em] text-on-surface-variant mb-1 uppercase">NOVA SENHA</label>
              <div class="relative">
                <input
                  v-model="novaSenha"
                  :type="mostrarNovaSenha ? 'text' : 'password'"
                  required
                  minlength="6"
                  placeholder="••••••••"
                  class="tactical-input h-11 px-3 pr-10"
                />
                <button
                  type="button"
                  tabindex="-1"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-on-surface-variant hover:text-on-surface focus:outline-none flex items-center justify-center"
                  @click="mostrarNovaSenha = !mostrarNovaSenha"
                  :title="mostrarNovaSenha ? 'Ocultar senha' : 'Exibir senha'"
                >
                  <span class="material-symbols-outlined text-lg">
                    {{ mostrarNovaSenha ? 'visibility_off' : 'visibility' }}
                  </span>
                </button>
              </div>
            </div>

            <div>
              <label class="block font-label text-[10px] font-bold tracking-[0.2em] text-on-surface-variant mb-1 uppercase">CONFIRMAR NOVA SENHA</label>
              <div class="relative">
                <input
                  v-model="confirmaNovaSenha"
                  :type="mostrarConfirmaNovaSenha ? 'text' : 'password'"
                  required
                  minlength="6"
                  placeholder="••••••••"
                  class="tactical-input h-11 px-3 pr-10"
                />
                <button
                  type="button"
                  tabindex="-1"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-on-surface-variant hover:text-on-surface focus:outline-none flex items-center justify-center"
                  @click="mostrarConfirmaNovaSenha = !mostrarConfirmaNovaSenha"
                  :title="mostrarConfirmaNovaSenha ? 'Ocultar senha' : 'Exibir senha'"
                >
                  <span class="material-symbols-outlined text-lg">
                    {{ mostrarConfirmaNovaSenha ? 'visibility_off' : 'visibility' }}
                  </span>
                </button>
              </div>
            </div>

            <div v-if="erroSenha" class="bg-error-container text-on-error-container text-xs p-3 font-label">
              {{ erroSenha }}
            </div>
            <div v-if="sucessoSenha" class="bg-primary-container/15 text-primary-container border border-primary-container/40 rounded-xl text-xs p-3.5 font-label flex items-center gap-2">
              <span class="material-symbols-outlined text-sm">check_circle</span>
              <span>{{ sucessoSenha }}</span>
            </div>

            <button
              type="submit"
              :disabled="enviandoSenha"
              class="btn-primary h-12 w-full text-xs tracking-widest uppercase disabled:opacity-50"
            >
              <span v-if="enviandoSenha" class="material-symbols-outlined animate-spin mr-1">refresh</span>
              ATUALIZAR SENHA
            </button>
          </form>
        </div>
      </section>

      <!-- ── ABA PLANO & ASSINATURA ── -->
      <section v-if="abaAtiva === 'PLANO'" class="space-y-4">
        <!-- Aviso / Notificação de Retorno de Checkout -->
        <div v-if="avisoAssinatura" class="rounded-xl border border-primary-container/40 bg-primary-container/10 p-4 text-xs font-semibold text-primary-container flex items-center gap-2">
          <span class="material-symbols-outlined text-base">info</span>
          <span>{{ avisoAssinatura }}</span>
        </div>

        <!-- Se o Usuário for Assinante PRO Pago (Não está em Trial) -->
        <div v-if="authStore.ehPro && !authStore.statusAssinatura?.em_trial" class="rounded-2xl border border-outline-variant/40 bg-surface-container-low p-6 space-y-6">
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-3">
              <div
                class="flex h-12 w-12 items-center justify-center rounded-2xl border"
                :class="authStore.statusAssinatura?.cancel_at_period_end
                  ? 'bg-amber-500/15 text-amber-400 border-amber-500/30'
                  : 'bg-primary-container/15 text-primary-container border-primary-container/30'"
              >
                <span class="material-symbols-outlined text-2xl">
                  {{ authStore.statusAssinatura?.cancel_at_period_end ? 'event_busy' : 'workspace_premium' }}
                </span>
              </div>
              <div>
                <span
                  v-if="authStore.statusAssinatura?.cancel_at_period_end"
                  class="rounded-full bg-amber-500/15 px-2.5 py-0.5 text-[10px] font-bold uppercase text-amber-400 border border-amber-500/30"
                >
                  Cancelamento Agendado
                </span>
                <span
                  v-else-if="authStore.statusAssinatura?.gateway === 'infinitepay' || !authStore.statusAssinatura?.recorrente"
                  class="rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-[10px] font-bold uppercase text-emerald-400 border border-emerald-500/30"
                >
                  Plano PRO Ativo (Pix / Pagamento Único)
                </span>
                <span
                  v-else
                  class="rounded-full bg-primary-container/15 px-2.5 py-0.5 text-[10px] font-bold uppercase text-primary-container border border-primary-container/30"
                >
                  Plano PRO Ativo
                </span>
                <h3 class="text-xl font-headline font-black text-white mt-1 uppercase tracking-tight">Gestão Motoca PRO</h3>
              </div>
            </div>
          </div>

          <!-- Alerta visual caso o cancelamento tenha sido solicitado no Stripe -->
          <div
            v-if="authStore.statusAssinatura?.cancel_at_period_end"
            class="rounded-xl border border-amber-500/30 bg-amber-500/10 p-3.5 text-xs text-amber-200/90 flex items-start gap-2.5"
          >
            <span class="material-symbols-outlined text-amber-400 text-lg shrink-0 mt-0.5">info</span>
            <div>
              <strong class="text-amber-300 font-bold block mb-0.5">Assinatura cancelada no Stripe</strong>
              Seu cancelamento foi processado e nenhuma renovação futura será cobrada. Como este ciclo mensal já foi pago, seu acesso PRO continua liberado até
              <strong>{{ authStore.usuario?.plano_expira_em ? new Date(authStore.usuario.plano_expira_em).toLocaleDateString('pt-BR') : 'o fim do período' }}</strong>.
            </div>
          </div>

          <!-- Alerta visual para quem pagou via InfinitePay / Pix (Sem renovação automática) -->
          <div
            v-else-if="authStore.statusAssinatura?.gateway === 'infinitepay' || !authStore.statusAssinatura?.recorrente"
            class="rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3.5 text-xs text-emerald-200/90 flex items-start gap-2.5"
          >
            <span class="material-symbols-outlined text-emerald-400 text-lg shrink-0 mt-0.5">verified_user</span>
            <div>
              <strong class="text-emerald-300 font-bold block mb-0.5">Pagamento Avulso (Sem Renovação Automática)</strong>
              Seu plano PRO foi ativado via InfinitePay / Pix e está liberado até
              <strong>{{ authStore.usuario?.plano_expira_em ? new Date(authStore.usuario.plano_expira_em).toLocaleDateString('pt-BR') : 'o término da vigência' }}</strong>.
              Como este pagamento é avulso, não há cobrança automática em cartão.
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
            <div class="rounded-xl border border-outline-variant/30 bg-surface-container p-3.5 space-y-1">
              <span class="text-on-surface-variant font-label text-[10px] uppercase tracking-wider">Situação da Assinatura</span>
              <p
                class="text-sm font-bold flex items-center gap-1.5"
                :class="authStore.statusAssinatura?.cancel_at_period_end ? 'text-amber-400' : 'text-primary-container'"
              >
                <span
                  class="h-2 w-2 rounded-full"
                  :class="authStore.statusAssinatura?.cancel_at_period_end ? 'bg-amber-400' : 'bg-primary-container'"
                ></span>
                {{
                  authStore.statusAssinatura?.cancel_at_period_end
                    ? 'Cancelada (Sem renovação)'
                    : (!authStore.statusAssinatura?.recorrente || authStore.statusAssinatura?.gateway === 'infinitepay')
                    ? 'Ativa (Sem renovação automática)'
                    : 'Ativa (Renovação automática)'
                }}
              </p>
            </div>

            <div class="rounded-xl border border-outline-variant/30 bg-surface-container p-3.5 space-y-1">
              <span class="text-on-surface-variant font-label text-[10px] uppercase tracking-wider">
                {{
                  (authStore.statusAssinatura?.cancel_at_period_end || !authStore.statusAssinatura?.recorrente || authStore.statusAssinatura?.gateway === 'infinitepay')
                    ? 'Acesso Liberado Até'
                    : 'Próxima Cobrança'
                }}
              </span>
              <p class="text-sm font-bold text-on-surface">
                <template v-if="authStore.usuario?.plano_expira_em">
                  {{ new Date(authStore.usuario.plano_expira_em).toLocaleDateString('pt-BR') }}
                  <span v-if="authStore.statusAssinatura?.cancel_at_period_end" class="text-[11px] text-amber-400 font-normal ml-1">
                    (Encerramento)
                  </span>
                </template>
                <template v-else>
                  Ativo
                </template>
              </p>
            </div>
          </div>

          <!-- Ação: Gerenciar no Portal Stripe APENAS se for assinatura recorrente Stripe -->
          <div v-if="authStore.statusAssinatura?.recorrente && authStore.statusAssinatura?.stripe_subscription_id" class="pt-2">
            <button
              type="button"
              @click="gerenciarNoPortalStripe"
              :disabled="carregandoPortal"
              class="inline-flex items-center gap-2 rounded-xl bg-primary-container/20 px-4 py-2.5 text-xs font-bold text-primary-container hover:bg-primary-container/30 border border-primary-container/40 transition-all cursor-pointer disabled:opacity-50 shadow-sm"
            >
              <span class="material-symbols-outlined text-base">manage_accounts</span>
              <span>
                {{
                  carregandoPortal
                    ? 'Abrindo portal...'
                    : authStore.statusAssinatura?.cancel_at_period_end
                    ? 'Gerenciar / Reativar Assinatura no Stripe'
                    : 'Gerenciar Assinatura no Stripe (Cartão, Planos e Faturas)'
                }}
              </span>
            </button>
          </div>

          <!-- Ação para quem pagou via InfinitePay / Pix: Estender / Renovar -->
          <div v-else-if="!authStore.statusAssinatura?.recorrente || authStore.statusAssinatura?.gateway === 'infinitepay'" class="pt-2">
            <button
              type="button"
              @click="mostrarRenovacaoPix = !mostrarRenovacaoPix"
              class="inline-flex items-center gap-2 rounded-xl bg-emerald-500/20 px-4 py-2.5 text-xs font-bold text-emerald-300 hover:bg-emerald-500/30 border border-emerald-500/40 transition-all cursor-pointer shadow-sm"
            >
              <span class="material-symbols-outlined text-base">{{ mostrarRenovacaoPix ? 'expand_less' : 'add_circle' }}</span>
              <span>{{ mostrarRenovacaoPix ? 'Ocultar opções de pagamento' : 'Estender Acesso / Renovar via Pix' }}</span>
            </button>
          </div>
        </div>

        <!-- Vitrine para estender / renovar via Pix/Cartão para quem já é PRO avulso -->
        <div v-if="authStore.ehPro && !authStore.statusAssinatura?.em_trial && mostrarRenovacaoPix" class="space-y-4">
          <OverlayAssinaturaPro
            titulo="Adicionar Mais Dias ao Seu Plano PRO"
            descricao="O novo período será somado aos dias que você já tem de acesso, sem perder nenhum dia!"
          />
        </div>

        <!-- Se o Usuário estiver no Período de Teste Grátis (Trial) -->
        <div v-else-if="authStore.statusAssinatura?.em_trial" class="space-y-6">
          <div class="rounded-2xl border border-outline-variant/40 bg-surface-container-low p-6 space-y-5">
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-3">
                <div class="flex h-12 w-12 items-center justify-center rounded-2xl bg-primary-container/15 text-primary-container border border-primary-container/30">
                  <span class="material-symbols-outlined text-2xl">card_giftcard</span>
                </div>
                <div>
                  <span class="rounded-full bg-primary-container/15 px-2.5 py-0.5 text-[10px] font-bold uppercase text-primary-container border border-primary-container/30">
                    Período de Teste Grátis (7 Dias)
                  </span>
                  <h3 class="text-xl font-headline font-black text-white mt-1 uppercase tracking-tight">Degustação PRO Liberada</h3>
                </div>
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
              <div class="rounded-xl border border-outline-variant/30 bg-surface-container p-3.5 space-y-1">
                <span class="text-on-surface-variant font-label text-[10px] uppercase tracking-wider">Status da Degustação</span>
                <p class="text-sm font-bold text-primary-container flex items-center gap-1.5">
                  <span class="h-2 w-2 rounded-full bg-primary-container animate-pulse"></span>
                  Todas as funções liberadas
                </p>
              </div>

              <div class="rounded-xl border border-outline-variant/30 bg-surface-container p-3.5 space-y-1">
                <span class="text-on-surface-variant font-label text-[10px] uppercase tracking-wider">Dias de Teste Restantes</span>
                <p class="text-sm font-bold text-primary-container">
                  {{ authStore.statusAssinatura.dias_trial_restantes }} dias grátis
                </p>
              </div>
            </div>

            <div class="rounded-xl border border-primary-container/25 bg-primary-container/5 p-4 flex items-start gap-3">
              <span class="material-symbols-outlined text-xl text-primary-container shrink-0 mt-0.5">lightbulb</span>
              <div class="text-xs text-on-surface space-y-1">
                <p class="font-bold text-primary-container">Gostando do app?</p>
                <p class="text-on-surface-variant">
                  Você pode garantir sua assinatura agora mesmo! Seus dias restantes de teste grátis serão somados ao novo plano, sem perder nenhum dia.
                </p>
              </div>
            </div>
          </div>

          <!-- Vitrine de Planos para contratação antecipada -->
          <OverlayAssinaturaPro
            titulo="Escolha seu Plano PRO"
            descricao="Garanta acesso ilimitado sem interrupções. Os dias restantes do seu teste continuam garantidos!"
          />
        </div>

        <!-- Se o Usuário for FREE (Sem trial ativo e sem assinatura) -->
        <div v-else>
          <OverlayAssinaturaPro />
        </div>
      </section>

      <!-- ── ABA SUPORTE & AJUDA ── -->
      <section v-if="abaAtiva === 'SUPORTE'" class="space-y-4">
        <div class="bg-surface-container-low p-6 rounded-2xl border border-outline-variant/30 space-y-6">
          <div class="flex items-center gap-4">
            <div class="w-12 h-12 rounded-xl bg-emerald-500/20 text-emerald-400 flex items-center justify-center border border-emerald-500/30">
              <span class="material-symbols-outlined text-2xl">support_agent</span>
            </div>
            <div>
              <h3 class="text-lg font-headline font-black text-on-surface uppercase">Central de Ajuda & Atendimento</h3>
              <p class="text-xs text-on-surface-variant">Estamos aqui para apoiar seu trabalho diário. Escolha o canal de sua preferência:</p>
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <!-- WhatsApp Direct Card -->
            <a
              href="https://wa.me/5521980115136?text=Ol%C3%A1!%20Preciso%20de%20ajuda%20no%20Gest%C3%A3o%20Motoca."
              target="_blank"
              rel="noopener noreferrer"
              class="group p-5 rounded-xl bg-[#25D366]/10 border border-[#25D366]/30 hover:bg-[#25D366]/20 transition-all flex flex-col justify-between gap-4"
            >
              <div class="flex items-start justify-between">
                <div class="flex items-center gap-3">
                  <div class="w-10 h-10 rounded-lg bg-[#25D366] text-white flex items-center justify-center shadow-md">
                    <svg class="w-6 h-6 fill-current" viewBox="0 0 24 24">
                      <path d="M.057 24l1.687-6.163c-1.041-1.804-1.588-3.849-1.587-5.946.003-6.556 5.338-11.891 11.893-11.891 3.181.001 6.167 1.24 8.413 3.488 2.245 2.248 3.481 5.236 3.48 8.414-.003 6.557-5.338 11.892-11.893 11.892-1.99-.001-3.951-.5-5.688-1.448l-6.305 1.654zm6.597-3.807c1.676.995 3.276 1.591 5.392 1.592 5.448 0 9.886-4.434 9.889-9.885.002-5.462-4.415-9.89-9.881-9.892-5.452 0-9.887 4.434-9.889 9.884-.001 2.225.651 3.891 1.746 5.634l-.999 3.648 3.742-.981zm11.387-5.464c-.074-.124-.272-.198-.57-.347-.297-.149-1.758-.868-2.031-.967-.272-.099-.47-.149-.669.149-.198.297-.768.967-.941 1.165-.173.198-.347.223-.644.074-.297-.149-1.255-.462-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.297-.347.446-.521.151-.172.2-.296.3-.495.099-.198.05-.372-.025-.521-.075-.148-.669-1.611-.916-2.206-.242-.579-.487-.501-.669-.51l-.57-.01c-.198 0-.52.074-.792.372s-1.04 1.016-1.04 2.479 1.065 2.876 1.213 3.074c.149.198 2.095 3.2 5.076 4.487.709.306 1.263.489 1.694.626.712.226 1.36.194 1.872.118.571-.085 1.758-.719 2.006-1.413.248-.695.248-1.29.173-1.414z" />
                    </svg>
                  </div>
                  <div>
                    <h4 class="font-bold text-[#25D366] text-sm">Atendimento via WhatsApp</h4>
                    <p class="text-xs font-mono text-on-surface-variant">(21) 98011-5136</p>
                  </div>
                </div>
                <span class="material-symbols-outlined text-xl text-[#25D366] group-hover:translate-x-1 transition-transform">open_in_new</span>
              </div>
              <span class="w-full text-center py-2 px-3 rounded-lg bg-[#25D366] text-slate-950 font-black text-xs uppercase tracking-wider">
                Conversar no WhatsApp
              </span>
            </a>

            <!-- Email Card -->
            <div class="p-5 rounded-xl bg-surface border border-outline-variant/30 flex flex-col justify-between gap-4">
              <div class="flex items-center gap-3">
                <div class="w-10 h-10 rounded-lg bg-surface-container-high text-primary-container flex items-center justify-center">
                  <span class="material-symbols-outlined text-xl">mail</span>
                </div>
                <div>
                  <h4 class="font-bold text-on-surface text-sm">Suporte via E-mail</h4>
                  <p class="text-xs font-mono text-on-surface-variant truncate">contato@gestaomotoca.com.br</p>
                </div>
              </div>
              <a
                href="mailto:contato@gestaomotoca.com.br"
                class="w-full text-center py-2 px-3 rounded-lg bg-surface-container-high hover:bg-surface-container-highest text-on-surface font-bold text-xs uppercase tracking-wider flex items-center justify-center gap-1.5 transition-colors"
              >
                <span class="material-symbols-outlined text-sm">send</span>
                Enviar E-mail
              </a>
            </div>
          </div>

          <!-- Termos de Uso e Privacidade Discretos -->
          <div class="pt-4 pb-6 border-t border-outline-variant/15 text-center text-[10px] font-label text-on-surface-variant/60">
            <div class="flex flex-wrap items-center justify-center gap-3">
              <span>© 2026 Gestão Motoca</span>
              <span class="opacity-30">•</span>
              <router-link to="/termos" class="hover:text-primary-container underline transition-colors">Termos de Uso</router-link>
              <span class="opacity-30">•</span>
              <router-link to="/privacidade" class="hover:text-primary-container underline transition-colors">Privacidade (LGPD)</router-link>
            </div>
          </div>
        </div>
      </section>
    </main>

  </div>
  </AppLayout>
</template>

