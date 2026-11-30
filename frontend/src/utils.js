/** URL of a whitelisted method in btmhss_library/api.py, on Frappe's v2 API. */
export const method = (name) => `/api/v2/method/btmhss_library.api.${name}`

/** Frappe errors arrive as "ValidationError: message"; show only the message. */
export function errorText(error) {
  const text = error?.message || (typeof error === 'string' ? error : '') || 'Something went wrong'
  return text.replace(/^[A-Za-z]+(Error|Exception)?: /, '').replace(/<[^>]*>/g, '')
}

const DAY = 24 * 60 * 60 * 1000
const parse = (value) => (value ? new Date(`${String(value).slice(0, 10)}T00:00:00`) : null)
const todayDate = () => parse(new Date().toISOString().slice(0, 10))

export function formatDate(value, withYear = true) {
  const date = parse(value)
  if (!date) return ''
  return date.toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    ...(withYear ? { year: 'numeric' } : {}),
  })
}

export function money(value) {
  return `₹${Number(value || 0).toLocaleString('en-IN', { maximumFractionDigits: 2 })}`
}

/** Days from today to the due date: negative when overdue. */
export function daysUntil(value) {
  return Math.round((parse(value) - todayDate()) / DAY)
}

/** Label and badge theme for a due date. */
export function dueStatus(value) {
  const days = daysUntil(value)
  if (days < 0) return { label: `Overdue by ${-days} day${days === -1 ? '' : 's'}`, theme: 'red' }
  if (days === 0) return { label: 'Due today', theme: 'amber' }
  if (days === 1) return { label: 'Due tomorrow', theme: 'amber' }
  if (days <= 3) return { label: `Due in ${days} days`, theme: 'amber' }
  return { label: `Due in ${days} days`, theme: 'green' }
}

export const statusTheme = (status) =>
  ({
    Active: 'green',
    Issued: 'blue',
    Returned: 'gray',
    Lost: 'red',
    Expired: 'red',
    Suspended: 'amber',
    Unpaid: 'red',
    'Partly Paid': 'amber',
    Paid: 'green',
    Waived: 'gray',
    Open: 'blue',
    Pending: 'amber',
  })[status] ?? 'gray'
