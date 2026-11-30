import { reactive } from 'vue'

/**
 * Session details rendered into the page by www/library.py (window.library_session).
 * In `yarn dev` there is no server render, so loadSession() fetches the same data.
 */
export const session = reactive({ loaded: false, ...(window.library_session || {}) })
if (window.library_session) session.loaded = true

export async function loadSession() {
  if (session.loaded) return session
  const response = await fetch('/api/v2/method/btmhss_library.api.get_session_info')
  if (response.status === 403 || response.status === 401) {
    window.location.href = `/login?redirect-to=${encodeURIComponent(window.location.pathname)}`
    return session
  }
  const { data } = await response.json()
  Object.assign(session, data, { loaded: true })
  return session
}

export function homeRoute() {
  if (session.member) return { name: 'Home' }
  if (session.can_issue) return { name: 'Desk' }
  if (session.can_view_dashboard) return { name: 'Dashboard' }
  return { name: 'NoMembership' }
}

export async function logout() {
  await fetch('/api/method/logout', {
    method: 'POST',
    headers: { 'X-Frappe-CSRF-Token': window.csrf_token || '' },
  })
  window.location.href = '/login'
}
