<script setup>
import { computed, nextTick, onMounted, ref } from 'vue'
import { Alert, Avatar, Badge, Button, ErrorMessage, Progress, TextInput, toast, useCall } from 'frappe-ui'
import { NumberCard } from 'frappe-ui/charts'
import AppHeader from '@/components/AppHeader.vue'
import BookCover from '@/components/BookCover.vue'
import EmptyState from '@/components/EmptyState.vue'
import { session } from '@/session'
import { dueStatus, errorText, formatDate, method, money, statusTheme } from '@/utils'

// ---------------------------------------------------------------- counters
const stats = useCall({ url: method('get_dashboard_stats') })
const kpis = computed(() => {
  const s = stats.data || {}
  return [
    { title: 'On the shelf', value: s.available_copies ?? null },
    { title: 'On loan', value: s.issued_copies ?? null },
    { title: 'Due today', value: s.due_today ?? null },
    { title: 'Overdue', value: s.overdue_loans ?? null },
    { title: 'Unpaid fines', value: s.outstanding_fines ?? null, prefix: '₹' },
  ]
})

// ---------------------------------------------------------------- issue
const memberId = ref('')
const accession = ref('')
const memberBox = ref(null)
const bookBox = ref(null)
const focus = (box) => nextTick(() => box.value?.querySelector('input')?.focus())

const member = useCall({ url: method('get_member_status'), params: () => ({ member: memberId.value.trim() }), immediate: false })
const m = computed(() => member.data)
const canIssue = computed(() => m.value && !m.value.block_reason && m.value.loans.length < m.value.limit)

async function lookUpMember() {
  if (!memberId.value.trim()) return
  await member.fetch()
  if (member.error) return toast.error(errorText(member.error))
  if (canIssue.value) focus(bookBox)
}

const issue = useCall({ url: method('issue_book'), method: 'POST', immediate: false })
async function issueBook() {
  if (!m.value || !accession.value.trim()) return
  await issue.submit({ member: m.value.name, accession_number: accession.value.trim() })
  if (issue.error) return toast.error(errorText(issue.error))
  toast.success(`${issue.data.book_title} issued`, { description: `Due on ${formatDate(issue.data.due_date)}` })
  accession.value = ''
  await member.fetch()
  stats.reload()
  canIssue.value ? focus(bookBox) : focus(memberBox)
}

function nextMember() {
  memberId.value = ''
  accession.value = ''
  member.reset()
  focus(memberBox)
}

// ---------------------------------------------------------------- return
const returnAccession = ref('')
const returnBox = ref(null)
const returns = ref([])
const giveBack = useCall({ url: method('return_book'), method: 'POST', immediate: false })

async function returnBook(code = returnAccession.value) {
  if (!code?.trim()) return
  await giveBack.submit({ accession_number: code.trim() })
  if (giveBack.error) return toast.error(errorText(giveBack.error))
  const r = giveBack.data
  returns.value.unshift({ ...r, accession: code.trim(), at: new Date() })
  r.fine ? toast.warning(`Returned late: fine ${money(r.fine)}`) : toast.success(`${r.book_title} returned on time`)
  returnAccession.value = ''
  stats.reload()
  if (m.value && m.value.name === r.member) member.fetch()
  focus(returnBox)
}

onMounted(() => focus(memberBox))
</script>

<template>
  <AppHeader title="Library desk">
    <Button v-if="session.has_desk_access" variant="ghost" icon-left="lucide-table-2" label="Records" href="/desk/btmhss-library" />
  </AppHeader>

  <div class="mx-auto w-full max-w-6xl space-y-6 px-3 pb-24 pt-5 sm:px-5">
    <div class="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
      <NumberCard v-for="k in kpis" :key="k.title" v-bind="k" :loading="stats.loading && !stats.data" />
    </div>

    <div class="grid gap-5 lg:grid-cols-2">
      <!-- Issue -->
      <section class="flex flex-col rounded-6 border bg-surface-base">
        <header class="flex items-center gap-2 border-b px-4 py-3">
          <span class="flex size-7 items-center justify-center rounded-full bg-surface-blue-2 text-ink-blue-6">
            <span class="lucide-arrow-up-right size-4" aria-hidden="true" />
          </span>
          <h2 class="text-lg-semibold">Issue a book</h2>
          <Button v-if="m" class="ml-auto" variant="ghost" size="sm" label="Next member" icon-left="lucide-user-plus" @click="nextMember" />
        </header>

        <div class="space-y-4 p-4">
          <div ref="memberBox">
            <TextInput v-model="memberId" size="lg" placeholder="Scan membership card or type ID, e.g. 125/2026" @keydown.enter.prevent="lookUpMember">
              <template #prefix><span class="lucide-id-card size-4 text-ink-gray-5" aria-hidden="true" /></template>
            </TextInput>
          </div>

          <div v-if="member.loading && !m" class="py-6 text-center text-sm text-ink-gray-5">Looking up member…</div>

          <template v-if="m">
            <div class="flex items-center gap-3 rounded-6 bg-surface-gray-1 p-3">
              <Avatar :label="m.full_name" size="xl" theme="blue" />
              <div class="min-w-0 flex-1">
                <p class="truncate text-lg-semibold text-ink-gray-9">{{ m.full_name }}</p>
                <p class="mt-0.5 text-sm text-ink-gray-5">
                  <span class="font-mono">{{ m.name }}</span> · {{ m.category }}
                  <template v-if="m.valid_until"> · valid till {{ formatDate(m.valid_until) }}</template>
                </p>
              </div>
              <Badge :label="m.status" :theme="statusTheme(m.status)" />
            </div>

            <div class="grid grid-cols-2 gap-3">
              <div class="rounded-6 border p-3">
                <Progress :value="(m.loans.length / m.limit) * 100" size="sm" :label="`Books: ${m.loans.length} of ${m.limit}`" />
              </div>
              <div class="rounded-6 border p-3">
                <p class="text-sm text-ink-gray-5">Unpaid fines</p>
                <p class="mt-1 text-lg-semibold tabular-nums" :class="m.outstanding_fines ? 'text-ink-red-6' : 'text-ink-gray-8'">{{ money(m.outstanding_fines) }}</p>
              </div>
            </div>

            <Alert v-if="m.block_reason" theme="red" title="Cannot issue" :description="m.block_reason" />
            <Alert v-else-if="m.loans.length >= m.limit" theme="amber" title="Borrowing limit reached" description="A book must be returned before another can be issued." />

            <div v-if="canIssue" ref="bookBox" class="flex gap-2">
              <TextInput v-model="accession" size="lg" class="flex-1" placeholder="Scan the book's barcode" @keydown.enter.prevent="issueBook">
                <template #prefix><span class="lucide-scan-barcode size-4 text-ink-gray-5" aria-hidden="true" /></template>
              </TextInput>
              <Button variant="solid" size="lg" label="Issue" :loading="issue.loading" @click="issueBook" />
            </div>

            <div v-if="m.loans.length">
              <p class="text-sm text-ink-gray-5">On loan</p>
              <div class="mt-1 divide-y divide-outline-gray-1">
                <div v-for="loan in m.loans" :key="loan.name" class="flex items-center gap-3 py-2.5">
                  <BookCover :title="loan.book_title" size="sm" class="!h-10 !w-7" />
                  <div class="min-w-0 flex-1">
                    <p class="truncate text-base text-ink-gray-8">{{ loan.book_title }}</p>
                    <p class="text-sm text-ink-gray-5">{{ loan.book_copy }} · due {{ formatDate(loan.due_date) }}</p>
                  </div>
                  <Badge :label="dueStatus(loan.due_date).label" :theme="dueStatus(loan.due_date).theme" class="hidden sm:inline-flex" />
                  <Button size="sm" label="Return" :loading="giveBack.loading" @click="returnBook(loan.book_copy)" />
                </div>
              </div>
            </div>
          </template>

          <EmptyState v-else-if="!member.loading" icon="lucide-scan-line" title="Scan a membership card to begin" description="A USB barcode scanner types the ID and presses Enter for you." />
          <ErrorMessage v-if="member.error" :message="errorText(member.error)" />
        </div>
      </section>

      <!-- Return -->
      <section class="flex flex-col rounded-6 border bg-surface-base">
        <header class="flex items-center gap-2 border-b px-4 py-3">
          <span class="flex size-7 items-center justify-center rounded-full bg-surface-green-2 text-ink-green-6">
            <span class="lucide-arrow-down-left size-4" aria-hidden="true" />
          </span>
          <h2 class="text-lg-semibold">Return a book</h2>
        </header>
        <div class="space-y-4 p-4">
          <div ref="returnBox" class="flex gap-2">
            <TextInput v-model="returnAccession" size="lg" class="flex-1" placeholder="Scan the returned book" @keydown.enter.prevent="returnBook()">
              <template #prefix><span class="lucide-scan-barcode size-4 text-ink-gray-5" aria-hidden="true" /></template>
            </TextInput>
            <Button size="lg" label="Return" :loading="giveBack.loading" @click="returnBook()" />
          </div>

          <div v-if="returns.length" class="divide-y divide-outline-gray-1">
            <div v-for="r in returns" :key="r.loan" class="flex items-center gap-3 py-3">
              <span
                class="flex size-8 shrink-0 items-center justify-center rounded-full"
                :class="r.fine ? 'bg-surface-red-2 text-ink-red-6' : 'bg-surface-green-2 text-ink-green-6'"
              >
                <span :class="r.fine ? 'lucide-clock-alert' : 'lucide-check'" class="size-4" aria-hidden="true" />
              </span>
              <div class="min-w-0 flex-1">
                <p class="truncate text-base text-ink-gray-8">{{ r.book_title }}</p>
                <p class="truncate text-sm text-ink-gray-5">{{ r.member_name }} · {{ r.member }}</p>
              </div>
              <div class="text-right">
                <p class="text-base-medium tabular-nums" :class="r.fine ? 'text-ink-red-6' : 'text-ink-green-6'">
                  {{ r.fine ? money(r.fine) : 'On time' }}
                </p>
                <a v-if="r.fine_name && session.has_desk_access" :href="`/app/library-fine/${r.fine_name}`" class="text-xs text-ink-blue-link">
                  Collect fine
                </a>
              </div>
            </div>
          </div>
          <EmptyState v-else icon="lucide-book-down" title="Returns show up here" description="Late returns are fined automatically." />
        </div>
      </section>
    </div>

    <section v-if="stats.data?.recent_transactions?.length">
      <h2 class="text-lg-semibold">Recent activity</h2>
      <div class="mt-2 divide-y divide-outline-gray-1">
        <div v-for="t in stats.data.recent_transactions" :key="t.name" class="flex items-center gap-3 py-2.5">
          <Badge :label="t.status" :theme="statusTheme(t.status)" class="w-20 justify-center" />
          <p class="min-w-0 flex-1 truncate text-base text-ink-gray-8">{{ t.book_title }}</p>
          <p class="hidden truncate text-sm text-ink-gray-5 sm:block">{{ t.member_name }}</p>
          <p class="w-24 text-right text-sm text-ink-gray-4 tabular-nums">{{ formatDate(t.modified, false) }}</p>
        </div>
      </div>
    </section>
  </div>
</template>
