import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import type { MonthSummary, TransactionCreate, TransactionRead } from './api'
import App from './App'
import { TransactionForm } from './TransactionForm'

// A fake API that keeps what the form sends. It starts empty, unless the test
// fills it. Every transaction here is an income.
let saved: TransactionRead[] = []

async function fakeApi(url: unknown, options?: RequestInit) {
  if (options?.method === 'POST') {
    const sent: TransactionCreate = JSON.parse(String(options.body))
    saved.push({ id: '1', ...sent })
    return new Response('{}', { status: 201 })
  }
  if (options?.method === 'PUT') {
    const sent: TransactionCreate = JSON.parse(String(options.body))
    saved = saved.map((old) => (url === `/api/transactions/${old.id}` ? { id: old.id, ...sent } : old))
    return new Response('{}', { status: 200 })
  }
  if (String(url).includes('/summary')) {
    const income = saved.reduce((total, { amount }) => total + amount, 0)
    const summary: MonthSummary = { month: '1994-07', income, expenses: 0, balance: income }
    return new Response(JSON.stringify(summary), { status: 200 })
  }
  return new Response(JSON.stringify(saved), { status: 200 })
}

function fillAndSave() {
  fireEvent.change(screen.getByLabelText('Amount'), { target: { value: '1500' } })
  fireEvent.change(screen.getByLabelText('Description'), { target: { value: 'Market' } })
  fireEvent.click(screen.getByRole('button', { name: 'Save' }))
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  vi.useRealTimers()
  saved = []
})

test('saves the transaction and updates the list and the summary', async () => {
  // The test decides what today is: 1994-07-17, when Brazil wins the World Cup.
  vi.setSystemTime(new Date(1994, 6, 17))
  vi.spyOn(globalThis, 'fetch').mockImplementation(fakeApi)
  render(
    <QueryClientProvider client={new QueryClient()}>
      <App />
    </QueryClientProvider>,
  )
  expect(await screen.findByText('No transactions this month.')).toBeTruthy()

  // The form starts on today's date, then the test picks another one:
  // 1994-07-01, the first day of the real.
  expect(screen.getByDisplayValue('1994-07-17')).toBeTruthy()
  fireEvent.change(screen.getByLabelText('Date'), { target: { value: '1994-07-01' } })
  fireEvent.change(screen.getByLabelText('Kind'), { target: { value: 'income' } })
  fillAndSave()

  // The new row in the list, then the new balance in the summary.
  // Bun formats dates as in the US, so the month comes first.
  expect(await screen.findByRole('row', { name: /07\/01\/1994 Market income .*15,00/ })).toBeTruthy()
  const balance = within(screen.getByText('Balance').parentElement!)
  expect(await balance.findByText('R$ 15,00')).toBeTruthy()
  // The form is ready for the next one.
  expect(screen.getByDisplayValue('R$ 0,00')).toBeTruthy()
  expect(screen.queryByDisplayValue('Market')).toBeNull()
})

test('keeps what was typed when saving fails', async () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response('', { status: 502 }))
  render(
    <QueryClientProvider client={new QueryClient()}>
      <TransactionForm />
    </QueryClientProvider>,
  )

  fillAndSave()

  expect(await screen.findByText('Could not save the transaction.')).toBeTruthy()
  expect(screen.getByDisplayValue('R$ 15,00')).toBeTruthy()
  expect(screen.getByDisplayValue('Market')).toBeTruthy()
})

async function clickEditOn(description: RegExp) {
  const row = await screen.findByRole('row', { name: description })
  fireEvent.click(within(row).getByRole('button', { name: 'Edit' }))
}

test('edits a transaction and updates the list and the summary', async () => {
  // 1988-10-05: Brazil's new Constitution replaces the old one.
  saved = [
    { id: '1', amount: 500000, kind: 'income', date: '1988-10-05', description: 'Salary' },
    { id: '2', amount: 90000, kind: 'income', date: '1988-10-20', description: 'Freelance' },
  ]
  vi.spyOn(globalThis, 'fetch').mockImplementation(fakeApi)
  render(
    <QueryClientProvider client={new QueryClient()}>
      <App />
    </QueryClientProvider>,
  )

  // Opens one, then changes to the other, which is the one that must be saved.
  await clickEditOn(/Freelance/)
  expect(screen.getByDisplayValue('R$ 900,00')).toBeTruthy()
  await clickEditOn(/Salary/)
  expect(screen.getByDisplayValue('R$ 5.000,00')).toBeTruthy()
  fireEvent.change(screen.getByLabelText('Amount'), { target: { value: '600000' } })
  fireEvent.click(screen.getByRole('button', { name: 'Save' }))

  // Only the amount of that row changes, then the balance in the summary.
  expect(await screen.findByRole('row', { name: /10\/05\/1988 Salary income .*6\.000,00/ })).toBeTruthy()
  expect(screen.getByRole('row', { name: /10\/20\/1988 Freelance income .*900,00/ })).toBeTruthy()
  const balance = within(screen.getByText('Balance').parentElement!)
  expect(await balance.findByText('R$ 6.900,00')).toBeTruthy()
  // The form is ready to create again.
  expect(screen.getByDisplayValue('R$ 0,00')).toBeTruthy()
  expect(screen.queryByRole('button', { name: 'Cancel' })).toBeNull()
})

test('saves nothing when the person cancels the edit', async () => {
  saved = [{ id: '1', amount: 500000, kind: 'income', date: '1988-10-05', description: 'Salary' }]
  vi.spyOn(globalThis, 'fetch').mockImplementation(fakeApi)
  render(
    <QueryClientProvider client={new QueryClient()}>
      <App />
    </QueryClientProvider>,
  )

  await clickEditOn(/Salary/)
  fireEvent.change(screen.getByLabelText('Amount'), { target: { value: '600000' } })
  fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))

  expect(screen.getByDisplayValue('R$ 0,00')).toBeTruthy()
  const methods = vi.mocked(fetch).mock.calls.map(([, options]) => options?.method)
  expect(methods).not.toContain('PUT')
})
