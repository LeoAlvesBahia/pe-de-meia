import { useQuery } from '@tanstack/react-query'
import { listTransactions } from './api'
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

export function TransactionList({ month }: { month: string }) {
  const query = useQuery({
    queryKey: ['transactions', month],
    queryFn: () => fetchTransactions(month),
  })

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
    <table className="mt-6 w-full text-left">
      <thead>
        <tr className="border-b border-gray-200 text-sm text-gray-500">
          <th className="py-2">Date</th>
          <th className="py-2">Description</th>
          <th className="py-2">Kind</th>
          <th className="py-2 text-right">Amount</th>
        </tr>
      </thead>
      <tbody>
        {transactions.map((transaction) => (
          <tr key={transaction.id} className="border-b border-gray-100">
            <td className="py-2">{transaction.date}</td>
            <td className="py-2">{transaction.description}</td>
            <td className="py-2 capitalize">{transaction.kind}</td>
            <td className="py-2 text-right">{formatAmount(transaction.amount)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
