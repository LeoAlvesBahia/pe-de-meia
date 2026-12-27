import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import type { MonthSummary, TransactionRead } from './api'
import App from './App'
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

// A fake API with two transactions. A DELETE gets the status the test chose,
// and unless that is a 502, the transaction is gone from then on.
function renderAppWithFakeApi(deleteStatus: number) {
  let transactions: TransactionRead[] = [
    { id: '1', amount: 1500, kind: 'expense', date: '1800-12-05', description: 'Lunch' },
    { id: '2', amount: 100000, kind: 'expense', date: '1800-12-10', description: 'Rent' },
  ]
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, options) => {
    if (options?.method === 'DELETE') {
      if (deleteStatus !== 502) {
        transactions = transactions.filter(({ id }) => url !== `/api/transactions/${id}`)
      }
      return new Response(null, { status: deleteStatus })
    }
    if (String(url).includes('/summary')) {
      const expenses = transactions.length === 2 ? 101500 : 100000
      const summary: MonthSummary = { month: '1800-12', income: 0, expenses, balance: -expenses }
      return new Response(JSON.stringify(summary), { status: 200 })
    }
    return new Response(JSON.stringify(transactions), { status: 200 })
  })
  render(
    <QueryClientProvider client={new QueryClient()}>
      <App />
    </QueryClientProvider>,
  )
}

async function clickDeleteOnLunch() {
  const row = await screen.findByRole('row', { name: /Lunch/ })
  fireEvent.click(within(row).getByRole('button', { name: 'Delete' }))
}

// On a 404 the transaction was already gone, so the screen does the same.
test.each([204, 404])('removes the transaction when the API answers %i', async (status) => {
  vi.spyOn(window, 'confirm').mockReturnValue(true)
  renderAppWithFakeApi(status)

  await clickDeleteOnLunch()

  await waitFor(() => expect(screen.queryByText('Lunch')).toBeNull())
  expect(screen.getByText('Rent')).toBeTruthy()
  // The new balance in the summary.
  expect(await screen.findByText('-R$ 1.000,00')).toBeTruthy()
})

test('keeps the transaction when deleting fails', async () => {
  vi.spyOn(window, 'confirm').mockReturnValue(true)
  renderAppWithFakeApi(502)

  await clickDeleteOnLunch()

  expect(await screen.findByText('Could not delete the transaction.')).toBeTruthy()
  expect(screen.getByText('Lunch')).toBeTruthy()
})

test('sends nothing when the person cancels', async () => {
  vi.spyOn(window, 'confirm').mockReturnValue(false)
  renderAppWithFakeApi(204)

  await clickDeleteOnLunch()

  const methods = vi.mocked(fetch).mock.calls.map(([, options]) => options?.method)
  expect(methods).not.toContain('DELETE')
})
