import { MonthSummary } from './MonthSummary'
import { TransactionList } from './TransactionList'

// The API expects months as YYYY-MM, like 2026-12.
function currentMonth(): string {
  const today = new Date()
  const year = today.getFullYear()
  // getMonth() counts from 0 (January), so add 1.
  const month = String(today.getMonth() + 1).padStart(2, '0')
  return `${year}-${month}`
}

function App() {
  const month = currentMonth()
  return (
    <main className="mx-auto max-w-3xl p-6">
      <h1 className="text-3xl font-bold">Pé de Meia</h1>
      <MonthSummary month={month} />
      <TransactionList month={month} />
    </main>
  )
}

export default App
