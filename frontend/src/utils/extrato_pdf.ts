import { LOGO_GESTAO_MOTOCA_BASE64 } from './logo_base64'
import type { DadosExportacaoExtrato } from './extrato_csv'

function formatarDataBr(iso: string): string {
  if (!iso) return ''
  const partes = iso.split('-')
  if (partes.length !== 3) return iso
  return `${partes[2]}/${partes[1]}/${partes[0]}`
}

function formatarMoeda(val: number | string): string {
  const num = typeof val === 'number' ? val : parseFloat(val || '0')
  return isNaN(num) ? 'R$ 0,00' : num.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
}

export async function exportarExtratoPdf(dados: DadosExportacaoExtrato): Promise<void> {
  const { default: jsPDF } = await import('jspdf')
  const autoTableModule = await import('jspdf-autotable')
  const autoTable = (autoTableModule as any).default || autoTableModule

  const { lancamentos, nomeUsuario, motoDescricao, periodoTexto } = dados

  const doc = new jsPDF({
    orientation: 'portrait',
    unit: 'mm',
    format: 'a4',
  })

  // 1. Logotipo e Título
  try {
    // Dimensões do logo no cabeçalho (48mm x 12mm)
    doc.addImage(LOGO_GESTAO_MOTOCA_BASE64, 'PNG', 14, 10, 48, 12)
  } catch {
    // Fallback texto se imagem falhar
    doc.setFont('helvetica', 'bold')
    doc.setFontSize(16)
    doc.setTextColor(22, 163, 74)
    doc.text('GESTÃO MOTOCA', 14, 18)
  }

  // Título e Subtítulo à direita
  doc.setFont('helvetica', 'bold')
  doc.setFontSize(11)
  doc.setTextColor(30, 41, 59)
  doc.text('RELATÓRIO FINANCEIRO & COMPROVANTE', 196, 15, { align: 'right' })

  doc.setFont('helvetica', 'normal')
  doc.setFontSize(8)
  doc.setTextColor(100, 116, 139)
  doc.text('Plataforma de Gestão Operacional para Pilotos', 196, 19, { align: 'right' })

  // Linha divisória verde
  doc.setDrawColor(22, 163, 74)
  doc.setLineWidth(0.7)
  doc.line(14, 25, 196, 25)

  // 2. Caixa de Informações do Piloto & Período
  doc.setFillColor(248, 250, 252)
  doc.setDrawColor(226, 232, 240)
  doc.setLineWidth(0.3)
  doc.roundedRect(14, 28, 182, 18, 2, 2, 'FD')

  doc.setFont('helvetica', 'bold')
  doc.setFontSize(8)
  doc.setTextColor(71, 85, 105)
  doc.text('PILOTO:', 18, 34)
  doc.text('VEÍCULO:', 18, 41)

  doc.setFont('helvetica', 'normal')
  doc.setTextColor(15, 23, 42)
  doc.text(nomeUsuario || 'Não informado', 36, 34)
  doc.text(motoDescricao || 'Geral / Não vinculado', 36, 41)

  doc.setFont('helvetica', 'bold')
  doc.setTextColor(71, 85, 105)
  doc.text('PERÍODO:', 115, 34)
  doc.text('EMISSÃO:', 115, 41)

  doc.setFont('helvetica', 'normal')
  doc.setTextColor(15, 23, 42)
  doc.text(periodoTexto, 134, 34)
  doc.text(new Date().toLocaleString('pt-BR'), 134, 41)

  // 3. Cálculo de Totais
  let totalGanhos = 0
  let totalDespesas = 0

  const bodyData = lancamentos.map(item => {
    const valorNum = Number(item.valor) || 0
    if (item.tipo === 'GANHO') {
      totalGanhos += valorNum
    } else {
      totalDespesas += valorNum
    }
    return [
      formatarDataBr(item.data_lancamento),
      item.tipo,
      item.categoria_nome || 'Sem categoria',
      item.descricao || '—',
      formatarMoeda(valorNum),
    ]
  })

  const saldoLiquido = totalGanhos - totalDespesas

  // 4. Cards Resumo (Ganhos, Despesas, Saldo Líquido)
  const cardY = 49
  const cardW = 58
  const cardH = 14
  const gap = 4

  // Card Ganhos
  doc.setFillColor(240, 253, 244)
  doc.setDrawColor(187, 247, 208)
  doc.roundedRect(14, cardY, cardW, cardH, 2, 2, 'FD')
  doc.setFont('helvetica', 'bold')
  doc.setFontSize(7)
  doc.setTextColor(22, 101, 52)
  doc.text('TOTAL GANHOS', 18, cardY + 5)
  doc.setFontSize(10)
  doc.text(formatarMoeda(totalGanhos), 18, cardY + 11)

  // Card Despesas
  doc.setFillColor(254, 242, 242)
  doc.setDrawColor(254, 202, 202)
  doc.roundedRect(14 + cardW + gap, cardY, cardW, cardH, 2, 2, 'FD')
  doc.setFont('helvetica', 'bold')
  doc.setFontSize(7)
  doc.setTextColor(153, 27, 27)
  doc.text('TOTAL DESPESAS', 14 + cardW + gap + 4, cardY + 5)
  doc.setFontSize(10)
  doc.text(formatarMoeda(totalDespesas), 14 + cardW + gap + 4, cardY + 11)

  // Card Saldo Líquido
  const saldoPositivo = saldoLiquido >= 0
  doc.setFillColor(saldoPositivo ? 236 : 254, saldoPositivo ? 253 : 242, saldoPositivo ? 245 : 242)
  doc.setDrawColor(saldoPositivo ? 167 : 254, saldoPositivo ? 243 : 202, saldoPositivo ? 208 : 202)
  doc.roundedRect(14 + (cardW + gap) * 2, cardY, cardW, cardH, 2, 2, 'FD')
  doc.setFont('helvetica', 'bold')
  doc.setFontSize(7)
  doc.setTextColor(saldoPositivo ? 21 : 185, saldoPositivo ? 128 : 28, saldoPositivo ? 61 : 28)
  doc.text('LUCRO LÍQUIDO REAL', 14 + (cardW + gap) * 2 + 4, cardY + 5)
  doc.setFontSize(10)
  doc.text(formatarMoeda(saldoLiquido), 14 + (cardW + gap) * 2 + 4, cardY + 11)

  // 5. Tabela de Lançamentos
  autoTable(doc, {
    startY: 68,
    head: [['DATA', 'TIPO', 'CATEGORIA', 'DESCRIÇÃO', 'VALOR']],
    body: bodyData,
    theme: 'striped',
    margin: { left: 14, right: 14, bottom: 18 },
    styles: {
      fontSize: 8,
      cellPadding: 2.2,
      font: 'helvetica',
      textColor: [30, 41, 59],
    },
    headStyles: {
      fillColor: [22, 163, 74],
      textColor: [255, 255, 255],
      fontStyle: 'bold',
      halign: 'left',
    },
    columnStyles: {
      0: { cellWidth: 22, halign: 'center' },
      1: { cellWidth: 22, halign: 'center', fontStyle: 'bold' },
      2: { cellWidth: 38 },
      3: { cellWidth: 'auto' },
      4: { cellWidth: 30, halign: 'right', fontStyle: 'bold' },
    },
    didParseCell: (data: any) => {
      if (data.section === 'body') {
        const row = data.row.raw as string[]
        const tipoRow = row[1]
        if (data.column.index === 1) {
          data.cell.styles.textColor = tipoRow === 'GANHO' ? [22, 163, 74] : [220, 38, 38]
        }
        if (data.column.index === 4) {
          data.cell.styles.textColor = tipoRow === 'GANHO' ? [22, 163, 74] : [220, 38, 38]
        }
      }
    },
    didDrawPage: (data: any) => {
      // Rodapé em todas as páginas
      const str = `Página ${data.pageNumber}`
      doc.setFont('helvetica', 'normal')
      doc.setFontSize(7)
      doc.setTextColor(148, 163, 184)
      doc.text(
        'Documento emitido via Gestão Motoca • Aplicativo de Controle Operacional para Entregadores',
        14,
        290,
      )
      doc.text(str, 196, 290, { align: 'right' })
    },
  })

  // 6. Download do PDF
  const hojeStr = new Date().toISOString().split('T')[0]
  doc.save(`extrato_gestao_motoca_${hojeStr}.pdf`)
}
