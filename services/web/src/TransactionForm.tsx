import { useMutation, useQueryClient } from '@tanstack/react-query'
import { type SubmitEvent, useState } from 'react'
import {
  createTransaction,
  editTransaction,
  type Kind,
  type TransactionCreate,
  type TransactionRead,
} from './api'
import { formatAmount } from './money'
import { currentDate } from './month'

const fieldStyle = 'mt-1 w-full rounded border border-gray-300 px-2 py-1 text-base text-black'

// Without an id it creates a new transaction, with an id it edits that one.
async function saveTransaction(transaction: TransactionCreate, id?: string) {
  const response = id
    ? await editTransaction(id, transaction)
    : await createTransaction(transaction)
  // Same check as in TransactionList, but creating answers 201.
  if (response.status !== 200 && response.status !== 201) {
    throw new Error(`The API answered ${response.status}`)
  }
}

type TransactionFormProps = {
  // The transaction to edit. Without it, the form creates a new one.
  editing?: TransactionRead
  // Called when the edit is saved or cancelled.
  onDone?: () => void
}

export function TransactionForm({ editing, onDone }: TransactionFormProps) {
  // In cents, like the API: 1500 is R$ 15,00.
  const [amount, setAmount] = useState(editing?.amount ?? 0)
  const [kind, setKind] = useState<Kind>(editing?.kind ?? 'expense')
  const [date, setDate] = useState(editing?.date ?? currentDate)
  const [description, setDescription] = useState(editing?.description ?? '')

  const queryClient = useQueryClient()
  const mutation = useMutation({
    mutationFn: (transaction: TransactionCreate) => saveTransaction(transaction, editing?.id),
    onSuccess: () => {
      setAmount(0)
      setDescription('')
      // The stored lists and summaries are old now, for every month.
      queryClient.invalidateQueries({ queryKey: ['transactions'] })
      queryClient.invalidateQueries({ queryKey: ['month-summary'] })
      onDone?.()
    },
  })

  // The digits fill from the right: typing 1, 5, 0, 0 gives R$ 15,00.
  function changeAmount(text: string) {
    const digits = text.replace(/\D/g, '')
    setAmount(Number(digits))
  }

  function save(event: SubmitEvent) {
    // Without this, the browser reloads the page when a form is submitted.
    event.preventDefault()
    mutation.mutate({ amount, kind, date, description: description || null })
  }

  const canSave = amount > 0 && date !== '' && !mutation.isPending

  return (
    <form onSubmit={save} className="mt-6 grid grid-cols-4 gap-4 text-sm text-gray-500">
      <label>
        Amount
        <input
          inputMode="numeric"
          autoFocus={editing !== undefined}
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
      <button
        type="submit"
        disabled={!canSave}
        className="rounded bg-black px-3 py-2 text-base text-white disabled:opacity-40"
      >
        Save
      </button>
      {editing && (
        <button type="button" onClick={onDone} className="rounded border border-gray-300 px-3 py-2 text-base">
          Cancel
        </button>
      )}
      {mutation.isError && (
        <p className="col-span-2 self-center text-base text-red-700">Could not save the transaction.</p>
      )}
    </form>
  )
}
