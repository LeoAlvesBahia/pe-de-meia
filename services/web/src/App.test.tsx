import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import App from './App'

// What the fake API answers for each URL.
const answers: Record<string, unknown> = {
  '/api/transactions/summary?month=1800-12': { month: '1800-12', income: 500000, expenses: 123450, balance: 376550 },
  '/api/transactions?month=1800-12': [
    { id: '1', amount: 500000, kind: 'income', date: '1800-12-05', description: 'Salary' },
    { id: '2', amount: 123450, kind: 'expense', date: '1800-12-10', description: 'Rent' },
  ],
  '/api/transactions/summary?month=1800-11': { month: '1800-11', income: 90000, expenses: 20000, balance: 70000 },
  '/api/transactions?month=1800-11': [
    { id: '3', amount: 90000, kind: 'income', date: '1800-11-08', description: 'Freelance' },
    { id: '4', amount: 20000, kind: 'expense', date: '1800-11-20', description: 'Groceries' },
  ],
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  vi.useRealTimers()
})

test('the previous and next buttons change the month', async () => {
  // The app opens on today's month, so the test decides what today is.
  vi.setSystemTime(new Date(1800, 11, 15))
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (url) => {
    const answer = answers[String(url)]
    return new Response(JSON.stringify(answer), { status: 200 })
  })
  render(
    <QueryClientProvider client={new QueryClient()}>
      <App />
    </QueryClientProvider>,
  )
  expect(await screen.findByText('Salary')).toBeTruthy()

  fireEvent.click(screen.getByRole('button', { name: 'Previous month' }))

  expect(screen.getByText('November 1800')).toBeTruthy()
  // The balance comes from the summary, Groceries from the list.
  expect(await screen.findByText('R$ 700,00')).toBeTruthy()
  expect(await screen.findByText('Groceries')).toBeTruthy()
  expect(screen.queryByText('Salary')).toBeNull()

  fireEvent.click(screen.getByRole('button', { name: 'Next month' }))

  expect(screen.getByText('December 1800')).toBeTruthy()
  expect(await screen.findByText('Salary')).toBeTruthy()
})
