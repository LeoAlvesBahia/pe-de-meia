const reais = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' })

// The API sends amounts in cents, so 1500 becomes "R$ 15,00".
export function formatAmount(cents: number): string {
  return reais.format(cents / 100)
}
