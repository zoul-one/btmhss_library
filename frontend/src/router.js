import { createRouter, createWebHistory } from 'vue-router'
import { homeRoute, loadSession, session } from './session'

const routes = [
  { path: '/', name: 'Home', component: () => import('./pages/Home.vue'), meta: { member: true } },
  { path: '/catalogue', name: 'Catalogue', component: () => import('./pages/Catalogue.vue') },
  { path: '/books/:name', name: 'Book', component: () => import('./pages/Book.vue'), props: true },
  { path: '/history', name: 'History', component: () => import('./pages/History.vue'), meta: { member: true } },
  { path: '/fines', name: 'Fines', component: () => import('./pages/Fines.vue'), meta: { member: true } },
  { path: '/profile', name: 'Profile', component: () => import('./pages/Profile.vue'), meta: { member: true } },
  { path: '/desk', name: 'Desk', component: () => import('./pages/Desk.vue'), meta: { issue: true } },
  { path: '/dashboard', name: 'Dashboard', component: () => import('./pages/Dashboard.vue'), meta: { dashboard: true } },
  { path: '/apply', name: 'Apply', component: () => import('./pages/Apply.vue'), meta: { public: true, bare: true } },
  { path: '/card', name: 'Card', component: () => import('./pages/Card.vue'), meta: { member: true } },
  { path: '/no-membership', name: 'NoMembership', component: () => import('./pages/NoMembership.vue') },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

export const router = createRouter({ history: createWebHistory('/library'), routes })

router.beforeEach(async (to) => {
  await loadSession()
  if (session.is_guest) {
    if (to.meta.public) return
    window.location.href = `/login?redirect-to=${encodeURIComponent('/library' + to.fullPath)}`
    return false
  }
  if (to.meta.member && !session.member) return to.name === 'Home' ? homeRoute() : { name: 'NoMembership' }
  if (to.meta.issue && !session.can_issue) return homeRoute()
  if (to.meta.dashboard && !session.can_view_dashboard) return homeRoute()
  if (to.name === 'NoMembership' && session.member) return { name: 'Home' }
})
