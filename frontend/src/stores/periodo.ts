import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export type ModoPeriodo = 'HOJE' | 'SEMANA' | 'MES' | 'PERSONALIZADO'

const CHAVE_STORAGE = 'gm_filtro_periodo'

export function formatarDataIso(data: Date): string {
  const ano = data.getFullYear()
  const mes = String(data.getMonth() + 1).padStart(2, '0')
  const dia = String(data.getDate()).padStart(2, '0')
  return `${ano}-${mes}-${dia}`
}

export function formatarIsoParaBr(iso: string): string {
  const [ano, mes, dia] = iso.split('-')
  if (!ano || !mes || !dia) return iso
  return `${dia}/${mes}/${ano}`
}

export function obterInicioSemanaAtual(): Date {
  const hoje = new Date()
  const inicio = new Date(hoje)
  const diaSemana = inicio.getDay()
  const deslocamento = diaSemana === 0 ? 6 : diaSemana - 1
  inicio.setDate(inicio.getDate() - deslocamento)
  return inicio
}

export function obterFimSemanaAtual(): Date {
  const inicio = obterInicioSemanaAtual()
  const fim = new Date(inicio)
  fim.setDate(inicio.getDate() + 6)
  return fim
}

export function obterInicioMesAtual(): Date {
  const hoje = new Date()
  return new Date(hoje.getFullYear(), hoje.getMonth(), 1)
}

export function obterFimMesAtual(): Date {
  const hoje = new Date()
  return new Date(hoje.getFullYear(), hoje.getMonth() + 1, 0)
}

export const usePeriodoStore = defineStore('periodo', () => {
  const modoPeriodo = ref<ModoPeriodo>('MES')
  const dataInicio = ref<string>('')
  const dataFim = ref<string>('')
  const inicializado = ref<boolean>(false)

  function salvar(): void {
    try {
      localStorage.setItem(
        CHAVE_STORAGE,
        JSON.stringify({
          modoPeriodo: modoPeriodo.value,
          dataInicio: dataInicio.value,
          dataFim: dataFim.value,
        })
      )
    } catch {
      // Ignora erro em ambientes restritos de armazenamento
    }
  }

  function aplicarPeriodoRapido(modo: Exclude<ModoPeriodo, 'PERSONALIZADO'>): void {
    modoPeriodo.value = modo
    const hoje = new Date()

    if (modo === 'HOJE') {
      const isoHoje = formatarDataIso(hoje)
      dataInicio.value = isoHoje
      dataFim.value = isoHoje
      salvar()
      return
    }

    if (modo === 'SEMANA') {
      dataInicio.value = formatarDataIso(obterInicioSemanaAtual())
      dataFim.value = formatarDataIso(obterFimSemanaAtual())
      salvar()
      return
    }

    // MES: Período mensal completo (1º dia ao último dia do mês corrente)
    dataInicio.value = formatarDataIso(obterInicioMesAtual())
    dataFim.value = formatarDataIso(obterFimMesAtual())
    salvar()
  }

  function definirDataInicio(novaData: string): void {
    if (!novaData) return
    dataInicio.value = novaData
    if (dataFim.value && novaData > dataFim.value) {
      dataFim.value = novaData
    }
    modoPeriodo.value = 'PERSONALIZADO'
    salvar()
  }

  function definirDataFim(novaData: string): void {
    if (!novaData) return
    dataFim.value = novaData
    if (dataInicio.value && novaData < dataInicio.value) {
      dataInicio.value = novaData
    }
    modoPeriodo.value = 'PERSONALIZADO'
    salvar()
  }

  function definirPeriodoPersonalizado(inicio: string, fim: string): void {
    if (!inicio || !fim) return
    dataInicio.value = inicio
    dataFim.value = fim
    modoPeriodo.value = 'PERSONALIZADO'
    salvar()
  }

  function resetarParaMes(): void {
    aplicarPeriodoRapido('MES')
    inicializado.value = true
  }

  function inicializar(): void {
    if (inicializado.value) return

    try {
      const salvo = localStorage.getItem(CHAVE_STORAGE)
      if (salvo) {
        const parsed = JSON.parse(salvo)
        if (
          parsed &&
          ['HOJE', 'SEMANA', 'MES', 'PERSONALIZADO'].includes(parsed.modoPeriodo)
        ) {
          if (parsed.modoPeriodo === 'PERSONALIZADO') {
            if (parsed.dataInicio && parsed.dataFim) {
              dataInicio.value = parsed.dataInicio
              dataFim.value = parsed.dataFim
              modoPeriodo.value = 'PERSONALIZADO'
              inicializado.value = true
              return
            }
          } else {
            aplicarPeriodoRapido(parsed.modoPeriodo)
            inicializado.value = true
            return
          }
        }
      }
    } catch {
      // Fallback em caso de parsing inválido
    }

    aplicarPeriodoRapido('MES')
    inicializado.value = true
  }

  const faixaPeriodo = computed(() => {
    if (!dataInicio.value || !dataFim.value) return ''
    const inicio = formatarIsoParaBr(dataInicio.value)
    const fim = formatarIsoParaBr(dataFim.value)
    return inicio === fim ? inicio : `${inicio} até ${fim}`
  })

  const anoMesReferencia = computed((): { ano: number; mes: number } => {
    if (dataInicio.value && dataInicio.value.includes('-')) {
      const [y, m] = dataInicio.value.split('-').map(Number)
      if (y && m >= 1 && m <= 12) {
        return { ano: y, mes: m }
      }
    }
    const now = new Date()
    return { ano: now.getFullYear(), mes: now.getMonth() + 1 }
  })

  return {
    modoPeriodo,
    dataInicio,
    dataFim,
    inicializado,
    faixaPeriodo,
    anoMesReferencia,
    aplicarPeriodoRapido,
    definirDataInicio,
    definirDataFim,
    definirPeriodoPersonalizado,
    resetarParaMes,
    inicializar,
  }
})
