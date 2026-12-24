// Months are YYYY-MM, like 2026-12, the same format the API uses.
// addMonths('2026-12', 1) is '2027-01', addMonths('2026-01', -1) is '2025-12'.
export function addMonths(month: string, n: number): string {
  const [year, monthNumber] = month.split('-').map(Number)
  // Day 1 of the target month. Date counts months from 0 and carries over
  // the year by itself: month 12 of 2026 becomes January 2027.
  const target = new Date(year, monthNumber - 1 + n, 1)
  const newYear = target.getFullYear()
  const newMonth = String(target.getMonth() + 1).padStart(2, '0')
  return `${newYear}-${newMonth}`
}
