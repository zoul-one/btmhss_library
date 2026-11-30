<script setup>
import { computed, reactive, ref } from 'vue'
import { Button, Checkbox, ErrorMessage, FormControl, MultiSelect, useCall } from 'frappe-ui'
import LibraryBanner from '@/components/LibraryBanner.vue'
import { session } from '@/session'
import { errorText, method } from '@/utils'

const CATEGORIES = [
  { value: 'Alumni', icon: 'lucide-graduation-cap', title: 'Alumni', text: 'Former students of BTMHSS' },
  { value: 'Parent', icon: 'lucide-users', title: 'Parent', text: 'Parent of a current student' },
  { value: 'Teacher', icon: 'lucide-presentation', title: 'Teacher', text: 'Teaching and school staff' },
  { value: 'General Public', icon: 'lucide-house', title: 'General public', text: 'Anyone from the community' },
]

const form = reactive({
  applicant_category: '',
  full_name: '',
  date_of_birth: '',
  mobile: '',
  email: '',
  address: '',
  admission_number: '',
  admission_year: '',
  child_name: '',
  child_admission_number: '',
  child_admission_year: '',
  designation: '',
  department: '',
  teacher_joining_date: '',
  occupation: '',
  educational_qualification: '',
  academic_interests: '',
  favourite_authors: '',
  reading_habits: '',
  preferred_categories: [],
  declaration: false,
})

const categories = useCall({ url: method('get_categories'), cacheKey: 'library-categories' })
const categoryOptions = computed(() => (categories.data || []).map((c) => ({ label: c.name, value: c.name })))

const errors = ref({})
function validate() {
  const e = {}
  const need = (field, message) => { if (!String(form[field] || '').trim()) e[field] = message }
  need('full_name', 'Please enter your name')
  need('address', 'Please enter your address')
  if (!/^(\+?91)?\s*\d{10}$/.test(form.mobile.replace(/[\s-]/g, ''))) e.mobile = 'Enter a 10-digit mobile number'
  if (!/^\S+@\S+\.\S+$/.test(form.email)) e.email = 'Enter a valid email; your login details are sent here'
  if (form.applicant_category === 'Alumni') {
    need('admission_number', 'Required')
    if (!/^\d{4}$/.test(form.admission_year)) e.admission_year = 'Four-digit year'
  }
  if (form.applicant_category === 'Parent') {
    need('child_admission_number', 'Required')
    if (!/^\d{4}$/.test(form.child_admission_year)) e.child_admission_year = 'Four-digit year'
  }
  if (form.applicant_category === 'Teacher') need('designation', 'Required')
  if (!form.declaration) e.declaration = 'Please accept the library rules'
  errors.value = e
  return !Object.keys(e).length
}

const submit = useCall({ url: method('submit_membership_application'), method: 'POST', immediate: false })
const done = ref(null)
async function apply() {
  if (!validate()) return
  await submit.submit({ application: { ...form, declaration: form.declaration ? 1 : 0 } })
  if (!submit.error) done.value = submit.data
}
</script>

<template>
  <div class="mx-auto w-full max-w-2xl px-3 pb-24 pt-6 sm:px-5 sm:pt-10">
    <LibraryBanner />

    <!-- Submitted -->
    <div v-if="done" class="mt-6 rounded-7 border bg-surface-base p-6 text-center shadow-sm sm:p-10">
      <div class="mx-auto flex size-14 items-center justify-center rounded-full bg-surface-green-2 text-ink-green-6">
        <span class="lucide-circle-check size-7" aria-hidden="true" />
      </div>
      <h1 class="mt-4 text-2xl-semibold text-ink-gray-9">Application received</h1>
      <p class="mx-auto mt-2 max-w-md text-p-base text-ink-gray-6">
        Your reference number is <b class="font-mono text-ink-gray-8">{{ done.name }}</b>. When the librarian approves it,
        we'll email your membership ID, digital card and login details to <b>{{ done.email }}</b>.
      </p>
      <Button class="mt-6" label="Back to the library" href="/" />
    </div>

    <form v-else class="mt-6 space-y-6 rounded-7 border bg-surface-base p-5 shadow-sm sm:p-8" @submit.prevent="apply">
      <div>
        <h1 class="text-2xl-semibold text-ink-gray-9">Apply for library membership</h1>
        <p class="mt-1.5 text-p-base text-ink-gray-6">
          Students get membership automatically on admission. Everyone else can apply here.
          <a v-if="session.is_guest" href="/login?redirect-to=/library" class="text-ink-blue-link">Already a member? Sign in</a>
        </p>
      </div>

      <!-- Category -->
      <fieldset>
        <legend class="text-base-medium text-ink-gray-8">I am applying as</legend>
        <div class="mt-3 grid grid-cols-2 gap-3">
          <button
            v-for="c in CATEGORIES"
            :key="c.value"
            type="button"
            class="flex items-start gap-3 rounded-6 border p-3 text-left transition hover:bg-surface-gray-1"
            :class="form.applicant_category === c.value ? 'border-outline-gray-4 bg-surface-gray-1 ring-1 ring-outline-gray-4' : 'border-outline-gray-2'"
            :aria-pressed="form.applicant_category === c.value"
            @click="form.applicant_category = c.value"
          >
            <span :class="c.icon" class="mt-0.5 size-5 shrink-0 text-ink-gray-6" aria-hidden="true" />
            <span>
              <span class="block text-base-medium text-ink-gray-8">{{ c.title }}</span>
              <span class="mt-0.5 block text-sm text-ink-gray-5">{{ c.text }}</span>
            </span>
          </button>
        </div>
      </fieldset>

      <template v-if="form.applicant_category">
        <section class="space-y-4 border-t pt-6">
          <h2 class="text-lg-semibold">Your details</h2>
          <FormControl v-model="form.full_name" label="Full name" required :error="errors.full_name" />
          <div class="grid gap-4 sm:grid-cols-2">
            <FormControl v-model="form.mobile" type="tel" label="Mobile number" required :error="errors.mobile" />
            <FormControl v-model="form.email" type="email" label="Email" required :error="errors.email" description="Login details are sent here" />
          </div>
          <FormControl v-model="form.address" type="textarea" label="Residential address" required :rows="3" :error="errors.address" />
          <div class="grid gap-4 sm:grid-cols-2">
            <FormControl v-model="form.date_of_birth" type="date" label="Date of birth" />
            <FormControl v-model="form.occupation" label="Occupation" />
          </div>
        </section>

        <section v-if="form.applicant_category === 'Alumni'" class="space-y-4 border-t pt-6">
          <h2 class="text-lg-semibold">Your time at BTMHSS</h2>
          <p class="-mt-2 text-p-sm text-ink-gray-5">Your membership ID will be A + your admission number, e.g. A125/2019, and your old borrowing history is kept.</p>
          <div class="grid gap-4 sm:grid-cols-2">
            <FormControl v-model="form.admission_number" label="Admission number" required :error="errors.admission_number" />
            <FormControl v-model="form.admission_year" label="Admission year" placeholder="e.g. 2019" required :error="errors.admission_year" />
          </div>
        </section>

        <section v-if="form.applicant_category === 'Parent'" class="space-y-4 border-t pt-6">
          <h2 class="text-lg-semibold">Your child at BTMHSS</h2>
          <p class="-mt-2 text-p-sm text-ink-gray-5">Use your first child's details; your ID will be P + their admission number.</p>
          <FormControl v-model="form.child_name" label="Child's name" />
          <div class="grid gap-4 sm:grid-cols-2">
            <FormControl v-model="form.child_admission_number" label="Admission number" required :error="errors.child_admission_number" />
            <FormControl v-model="form.child_admission_year" label="Admission year" placeholder="e.g. 2026" required :error="errors.child_admission_year" />
          </div>
        </section>

        <section v-if="form.applicant_category === 'Teacher'" class="space-y-4 border-t pt-6">
          <h2 class="text-lg-semibold">At the school</h2>
          <div class="grid gap-4 sm:grid-cols-2">
            <FormControl v-model="form.designation" label="Designation" required :error="errors.designation" />
            <FormControl v-model="form.department" label="Department" />
          </div>
          <FormControl v-model="form.teacher_joining_date" type="date" label="Date of joining the school" />
        </section>

        <section class="space-y-4 border-t pt-6">
          <div>
            <h2 class="text-lg-semibold">Reading interests</h2>
            <p class="mt-1 text-p-sm text-ink-gray-5">Optional. Helps us recommend books and plan purchases.</p>
          </div>
          <MultiSelect v-model="form.preferred_categories" :options="categoryOptions" label="Favourite categories" placeholder="Pick a few" />
          <FormControl v-model="form.favourite_authors" label="Favourite authors" />
          <div class="grid gap-4 sm:grid-cols-2">
            <FormControl v-model="form.educational_qualification" label="Educational qualification" />
            <FormControl v-model="form.academic_interests" label="Academic interests" />
          </div>
        </section>

        <section class="space-y-3 border-t pt-6">
          <div class="rounded-6 bg-surface-gray-1 p-4 text-p-sm text-ink-gray-7">
            Library rules: up to <b>2 books</b> at a time, for <b>14 days</b> each. A fine of <b>₹5 per book per day</b> is charged after the
            due date. Non-student membership is valid for one year and can be renewed.
          </div>
          <Checkbox v-model="form.declaration" label="I have read and agree to the library rules" :error="errors.declaration" />
        </section>

        <ErrorMessage v-if="submit.error" :message="errorText(submit.error)" />
        <div class="flex justify-end">
          <Button type="submit" variant="solid" size="lg" label="Submit application" :loading="submit.loading" />
        </div>
      </template>
    </form>
  </div>
</template>
