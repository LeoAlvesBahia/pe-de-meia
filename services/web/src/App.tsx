import { useState } from 'react'
import type { TransactionRead } from './api'
import { currentMonth } from './month'
import { MonthPicker } from './MonthPicker'
import { MonthSummary } from './MonthSummary'
import { TransactionForm } from './TransactionForm'
import { TransactionList } from './TransactionList'

function App() {
  // Starts at today's month. We pass the function itself, not currentMonth(),
  // because React only needs the starting value once, on the first render.
  const [month, setMonth] = useState(currentMonth)
  const [editing, setEditing] = useState<TransactionRead>()
  return (
    <main className="mx-auto max-w-3xl p-6">
      <h1 className="text-3xl font-bold">Pé de Meia</h1>
      <MonthPicker month={month} onChange={setMonth} />
      <MonthSummary month={month} />
      {/* A new key makes React start a new form, filled with that transaction. */}
      <TransactionForm key={editing?.id} editing={editing} onDone={() => setEditing(undefined)} />
      <TransactionList month={month} onEdit={setEditing} />
    </main>
  )
}

export default App
