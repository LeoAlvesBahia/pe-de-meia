import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { deleteTransaction, listTransactions, type TransactionRead } from './api'
import { formatAmount } from './money'

async function fetchTransactions(month: string) {
  const response = await listTransactions({ month })
  // Same check as in MonthSummary: TanStack Query only shows the error
  // state when this function throws.
  if (response.status !== 200) {
    throw new Error(`The API answered ${response.status}`)
  }
  return response.data
}

async function removeTransaction(id: string) {
  const response = await deleteTransaction(id)
  if (response.status !== 204 && response.status !== 404) {
    throw new Error(`The API answered ${response.status}`)
  }
}

// undefined means the browser's own format, the same one the date field uses.
// new Date('2026-12-27') is midnight in UTC, so it is shown in UTC too.
// Without that, São Paulo would see the day before.
const dateFormat = new Intl.DateTimeFormat(undefined, {
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  timeZone: 'UTC',
})

type TransactionListProps = {
  month: string
  onEdit: (transaction: TransactionRead) => void
}

export function TransactionList({ month, onEdit }: TransactionListProps) {
  const query = useQuery({
    queryKey: ['transactions', month],
    queryFn: () => fetchTransactions(month),
  })

  const queryClient = useQueryClient()
  const mutation = useMutation({
    mutationFn: removeTransaction,
    onSuccess: () => {
      // Same as in TransactionForm: the stored lists and summaries are old now.
      queryClient.invalidateQueries({ queryKey: ['transactions'] })
      queryClient.invalidateQueries({ queryKey: ['month-summary'] })
    },
  })

  function confirmDelete(transaction: TransactionRead) {
    const amount = formatAmount(transaction.amount)
    const confirmed = window.confirm(`Delete this transaction of ${amount}?`)
    if (confirmed) {
      mutation.mutate(transaction.id)
    }
  }

  if (query.isPending) {
    return <p className="mt-6">Loading...</p>
  }
  if (query.isError) {
    return <p className="mt-6 text-red-700">Could not load this month's transactions.</p>
  }

  const transactions = query.data
  if (transactions.length === 0) {
    return <p className="mt-6 text-gray-500">No transactions this month.</p>
  }

  return (
    <>
      {mutation.isError && (
        <p className="mt-6 text-red-700">Could not delete the transaction.</p>
      )}
      <table className="mt-6 w-full text-left">
        <thead>
          <tr className="border-b border-gray-200 text-sm text-gray-500">
            <th className="py-2">Date</th>
            <th className="py-2">Description</th>
            <th className="py-2">Kind</th>
            <th className="py-2 text-right">Amount</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {transactions.map((transaction) => (
            <tr key={transaction.id} className="border-b border-gray-100">
              <td className="py-2">{dateFormat.format(new Date(transaction.date))}</td>
              <td className="py-2">{transaction.description}</td>
              <td className="py-2 capitalize">{transaction.kind}</td>
              <td className="py-2 text-right">{formatAmount(transaction.amount)}</td>
              <td className="py-2 text-right">
                <button type="button" onClick={() => onEdit(transaction)} className="mr-3 text-sm">
                  Edit
                </button>
                <button
                  type="button"
                  onClick={() => confirmDelete(transaction)}
                  className="text-sm text-red-700"
                >
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  )
}
