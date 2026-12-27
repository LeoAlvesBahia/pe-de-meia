import { expect, test } from 'vitest'
import { addMonths } from './month'

test('crosses into the next year', () => {
  // January 2001: the 21st century begins.
  expect(addMonths('2000-12', 1)).toBe('2001-01')
})

test('crosses into the previous year', () => {
  // January 1901: the 20th century begins.
  expect(addMonths('1901-01', -1)).toBe('1900-12')
})
