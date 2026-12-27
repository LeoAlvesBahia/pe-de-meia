import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import type { MonthSummary, TransactionCreate, TransactionRead } from './api'
import App from './App'
import { TransactionForm } from './TransactionForm'

// A fake API that starts empty and keeps what the form sends.
let saved: TransactionRead[] = []

async function fakeApi(url: unknown, options?: RequestInit) {
  if (options?.method === 'POST') {
    const sent: TransactionCreate = JSON.parse(String(options.body))
    saved.push({ id: '1', ...sent })
    return new Response('{}', { status: 201 })
  }
  if (String(url).includes('/summary')) {
    const income = saved.length === 0 ? 0 : 1500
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
  expect(await screen.findByRole('row', { name: /1994-07-01 Market income .*15,00/ })).toBeTruthy()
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
