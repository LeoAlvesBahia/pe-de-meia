import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import { TransactionList } from './TransactionList'

function renderTransactionList() {
  // No retries, so the error test doesn't wait for TanStack Query's 3 retries.
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <TransactionList month="1800-12" />
    </QueryClientProvider>,
  )
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

test('lists the month transactions', async () => {
  const transactions = [
    { id: '1', amount: 500000, kind: 'income', date: '1800-12-05', description: 'Salary' },
    { id: '2', amount: 123450, kind: 'expense', date: '1800-12-10', description: 'Rent' },
  ]
  const fetchSpy = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValue(new Response(JSON.stringify(transactions), { status: 200 }))

  renderTransactionList()

  expect(await screen.findByText('Salary')).toBeTruthy()
  expect(screen.getByText('R$ 5.000,00')).toBeTruthy()
  expect(screen.getByText('Rent')).toBeTruthy()
  expect(screen.getByText('R$ 1.234,50')).toBeTruthy()
  expect(fetchSpy.mock.calls[0][0]).toBe('/api/transactions?month=1800-12')
})

test('says when the month has no transactions', async () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response('[]', { status: 200 }))

  renderTransactionList()

  expect(await screen.findByText('No transactions this month.')).toBeTruthy()
})

test('shows an error when the API is down', async () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response('', { status: 502 }))

  renderTransactionList()

  expect(await screen.findByText("Could not load this month's transactions.")).toBeTruthy()
})
