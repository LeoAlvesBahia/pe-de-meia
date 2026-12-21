import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import { MonthSummary } from './MonthSummary'

function renderMonthSummary() {
  // No retries, so the error test doesn't wait for TanStack Query's 3 retries.
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MonthSummary month="2026-12" />
    </QueryClientProvider>,
  )
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

test('shows the month totals', async () => {
  const summary = { month: '2026-12', income: 500000, expenses: 123450, balance: 376550 }
  const fetchSpy = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValue(new Response(JSON.stringify(summary), { status: 200 }))

  renderMonthSummary()

  expect(await screen.findByText('R$ 5.000,00')).toBeTruthy()
  expect(screen.getByText('R$ 1.234,50')).toBeTruthy()
  expect(screen.getByText('R$ 3.765,50')).toBeTruthy()
  expect(fetchSpy.mock.calls[0][0]).toBe('/api/transactions/summary?month=2026-12')
})

test('shows an error when the API is down', async () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response('', { status: 502 }))

  renderMonthSummary()

  expect(await screen.findByText("Could not load this month's summary.")).toBeTruthy()
})
