/**
 * Utilitário para controle de snooze/dispensa temporária de alertas e banners.
 * Padrão: 7 dias de dispensa para não poluir a tela do usuário.
 */

export function estaDispensado(chave: string): boolean {
  if (typeof window === 'undefined') return false
  try {
    const expiraEm = localStorage.getItem(chave)
    if (!expiraEm) return false
    const expiraTimestamp = Number(expiraEm)
    if (isNaN(expiraTimestamp)) return false
    return expiraTimestamp > Date.now()
  } catch {
    return false
  }
}

export function dispensarPorDias(chave: string, dias = 7): void {
  if (typeof window === 'undefined') return
  try {
    const expiraTimestamp = Date.now() + dias * 24 * 60 * 60 * 1000
    localStorage.setItem(chave, String(expiraTimestamp))
  } catch {
    // Ignora erro silenciosamente
  }
}

export function limparSnooze(chave: string): void {
  if (typeof window === 'undefined') return
  try {
    localStorage.removeItem(chave)
  } catch {}
}
