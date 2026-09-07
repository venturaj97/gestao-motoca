import type { LancamentoResposta } from '@/types'

export interface DadosExportacaoExtrato {
  lancamentos: LancamentoResposta[]
  nomeUsuario: string
  motoDescricao?: string
  periodoTexto: string
}

function formatarDataBr(iso: string): string {
  if (!iso) return ''
  const partes = iso.split('-')
  if (partes.length !== 3) return iso
  return `${partes[2]}/${partes[1]}/${partes[0]}`
}

function formatarNumeroBr(val: number | string): string {
  const num = typeof val === 'number' ? val : parseFloat(val || '0')
  return isNaN(num) ? '0,00' : num.toFixed(2).replace('.', ',')
}

export function exportarExtratoCsv(dados: DadosExportacaoExtrato): void {
  const { lancamentos, nomeUsuario, motoDescricao, periodoTexto } = dados

  let totalGanhos = 0
  let totalDespesas = 0

  const linhas: string[] = []

  // Metadados do Cabeçalho
  linhas.push(`"EXTRATO FINANCEIRO - GESTÃO MOTOCA"`)
  linhas.push(`"Piloto: ${nomeUsuario || 'Não informado'} | Moto: ${motoDescricao || 'Geral'}"`)
  linhas.push(`"Período: ${periodoTexto}"`)
  linhas.push(`"Emitido em: ${new Date().toLocaleString('pt-BR')}"`)
  linhas.push('')

  // Cabeçalho das Colunas
  linhas.push('Data;Tipo;Categoria;Descrição;Valor (R$)')

  // Linhas de Lançamento
  for (const item of lancamentos) {
    const valorNum = Number(item.valor) || 0
    if (item.tipo === 'GANHO') {
      totalGanhos += valorNum
    } else {
      totalDespesas += valorNum
    }

    const dataFormatada = formatarDataBr(item.data_lancamento)
    const tipo = item.tipo
    const categoria = (item.categoria_nome || 'Sem categoria').replace(/;/g, ',')
    const descricao = (item.descricao || '').replace(/;/g, ',')
    const valorStr = formatarNumeroBr(valorNum)

    linhas.push(`"${dataFormatada}";"${tipo}";"${categoria}";"${descricao}";"${valorStr}"`)
  }

  const saldoLiquido = totalGanhos - totalDespesas

  // Resumo Final
  linhas.push('')
  linhas.push(`"";"";"";"TOTAL GANHOS";"${formatarNumeroBr(totalGanhos)}"`)
  linhas.push(`"";"";"";"TOTAL DESPESAS";"${formatarNumeroBr(totalDespesas)}"`)
  linhas.push(`"";"";"";"SALDO LÍQUIDO";"${formatarNumeroBr(saldoLiquido)}"`)

  // BOM UTF-8 (\uFEFF) para garantir abertura correta no Excel brasileiro
  const csvContent = '\uFEFF' + linhas.join('\r\n')
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)

  const hojeStr = new Date().toISOString().split('T')[0]
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', `extrato_gestao_motoca_${hojeStr}.csv`)
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}
