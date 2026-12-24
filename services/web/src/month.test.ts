import { expect, test } from 'vitest'
import { addMonths } from './month'

test('moves to the next month', () => {
  expect(addMonths('1800-11', 1)).toBe('1800-12')
})

test('crosses into the next year', () => {
  expect(addMonths('1800-12', 1)).toBe('1801-01')
})

test('crosses into the previous year', () => {
  expect(addMonths('1800-01', -1)).toBe('1799-12')
})
