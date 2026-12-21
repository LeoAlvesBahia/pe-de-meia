import { useQuery } from '@tanstack/react-query'
import { monthSummary } from './api'
import { formatAmount } from './money'

async function fetchMonthSummary(month: string) {
  const response = await monthSummary({ month })
  // The generated client doesn't throw on errors, and TanStack Query only
  // shows the error state when this function throws.
  if (response.status !== 200) {
    throw new Error(`The API answered ${response.status}`)
  }
  return response.data
}

export function MonthSummary({ month }: { month: string }) {
  const query = useQuery({
    queryKey: ['month-summary', month],
    queryFn: () => fetchMonthSummary(month),
  })

  if (query.isPending) {
    return <p className="mt-6">Loading...</p>
  }
  if (query.isError) {
    return <p className="mt-6 text-red-700">Could not load this month's summary.</p>
  }

  const summary = query.data
  return (
    <dl className="mt-6 grid grid-cols-3 gap-4">
      <div className="rounded-lg border border-gray-200 p-4">
        <dt className="text-sm text-gray-500">Income</dt>
        <dd className="text-xl font-semibold">{formatAmount(summary.income)}</dd>
      </div>
      <div className="rounded-lg border border-gray-200 p-4">
        <dt className="text-sm text-gray-500">Expenses</dt>
        <dd className="text-xl font-semibold">{formatAmount(summary.expenses)}</dd>
      </div>
      <div className="rounded-lg border border-gray-200 p-4">
        <dt className="text-sm text-gray-500">Balance</dt>
        <dd className="text-xl font-semibold">{formatAmount(summary.balance)}</dd>
      </div>
    </dl>
  )
}
