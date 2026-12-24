import { addMonths } from './month'

const monthName = new Intl.DateTimeFormat('en-US', { month: 'long', year: 'numeric' })

// "2026-12" becomes "December 2026".
function formatMonth(month: string): string {
  const [year, monthNumber] = month.split('-').map(Number)
  // Built from numbers, so it stays in local time (same as addMonths).
  const firstDay = new Date(year, monthNumber - 1, 1)
  return monthName.format(firstDay)
}

type MonthPickerProps = {
  month: string
  onChange: (month: string) => void
}

export function MonthPicker({ month, onChange }: MonthPickerProps) {
  return (
    <div className="mt-6 flex items-center gap-4">
      <button
        type="button"
        aria-label="Previous month"
        className="rounded px-3 py-1 text-xl hover:bg-gray-100"
        onClick={() => onChange(addMonths(month, -1))}
      >
        ‹
      </button>
      <span className="text-xl font-semibold">{formatMonth(month)}</span>
      <button
        type="button"
        aria-label="Next month"
        className="rounded px-3 py-1 text-xl hover:bg-gray-100"
        onClick={() => onChange(addMonths(month, 1))}
      >
        ›
      </button>
    </div>
  )
}
