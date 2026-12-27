import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, render, screen, within } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import type { MonthSummary as MonthSummaryData } from './api'
import { MonthSummary } from './MonthSummary'

// The box with this label, so the test knows which value belongs to it.
function box(label: string) {
  return within(screen.getByText(label).parentElement!)
}

function renderMonthSummary() {
  // No retries, so the error test doesn't wait for TanStack Query's 3 retries.
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MonthSummary month="1994-07" />
    </QueryClientProvider>,
  )
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

test('shows the month totals', async () => {
  const summary: MonthSummaryData = { month: '1994-07', income: 500000, expenses: 123450, balance: 376550 }
  const fetchSpy = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValue(new Response(JSON.stringify(summary), { status: 200 }))

  renderMonthSummary()

  expect(await screen.findByText('Income')).toBeTruthy()
  expect(box('Income').getByText('R$ 5.000,00')).toBeTruthy()
  expect(box('Expenses').getByText('R$ 1.234,50')).toBeTruthy()
  expect(box('Balance').getByText('R$ 3.765,50')).toBeTruthy()
  expect(fetchSpy.mock.calls[0][0]).toBe('/api/transactions/summary?month=1994-07')
})

test('shows an error when the API is down', async () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response('', { status: 502 }))

  renderMonthSummary()

  expect(await screen.findByText("Could not load this month's summary.")).toBeTruthy()
})
