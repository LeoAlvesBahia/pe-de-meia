import { useState } from 'react'
import { currentMonth } from './month'
import { MonthPicker } from './MonthPicker'
import { MonthSummary } from './MonthSummary'
import { TransactionForm } from './TransactionForm'
import { TransactionList } from './TransactionList'

function App() {
  // Starts at today's month. We pass the function itself, not currentMonth(),
  // because React only needs the starting value once, on the first render.
  const [month, setMonth] = useState(currentMonth)
  return (
    <main className="mx-auto max-w-3xl p-6">
      <h1 className="text-3xl font-bold">Pé de Meia</h1>
      <MonthPicker month={month} onChange={setMonth} />
      <MonthSummary month={month} />
      <TransactionForm />
      <TransactionList month={month} />
    </main>
  )
}

export default App
