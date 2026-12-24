import { useState } from 'react'
import type { Kind } from './api'
import { formatAmount } from './money'
import { currentDate } from './month'

const fieldStyle = 'mt-1 w-full rounded border border-gray-300 px-2 py-1 text-base text-black'

export function TransactionForm() {
  // In cents, like the API: 1500 is R$ 15,00.
  const [amount, setAmount] = useState(0)
  const [kind, setKind] = useState<Kind>('expense')
  const [date, setDate] = useState(currentDate)
  const [description, setDescription] = useState('')

  // The digits fill from the right: typing 1, 5, 0, 0 gives R$ 15,00.
  function changeAmount(text: string) {
    const digits = text.replace(/\D/g, '')
    setAmount(Number(digits))
  }

  return (
    <form className="mt-6 grid grid-cols-4 gap-4 text-sm text-gray-500">
      <label>
        Amount
        <input
          inputMode="numeric"
          className={fieldStyle}
          value={formatAmount(amount)}
          onChange={(event) => changeAmount(event.target.value)}
        />
      </label>
      <label>
        Kind
        <select
          className={fieldStyle}
          value={kind}
          onChange={(event) => setKind(event.target.value as Kind)}
        >
          <option value="expense">Expense</option>
          <option value="income">Income</option>
        </select>
      </label>
      <label>
        Date
        <input
          type="date"
          className={fieldStyle}
          value={date}
          onChange={(event) => setDate(event.target.value)}
        />
      </label>
      <label>
        Description
        <input
          className={fieldStyle}
          value={description}
          onChange={(event) => setDescription(event.target.value)}
        />
      </label>
    </form>
  )
}
