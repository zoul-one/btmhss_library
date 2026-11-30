<script setup>
import { computed, reactive, watch } from 'vue'
import { Button, ErrorMessage, FormControl, MultiSelect, Skeleton, toast, useCall } from 'frappe-ui'
import AppHeader from '@/components/AppHeader.vue'
import MembershipCard from '@/components/MembershipCard.vue'
import { errorText, formatDate, method } from '@/utils'

const profile = useCall({ url: method('get_my_profile') })
const categories = useCall({ url: method('get_categories'), cacheKey: 'library-categories' })
const categoryOptions = computed(() => (categories.data || []).map((c) => ({ label: c.name, value: c.name })))

const form = reactive({})
watch(
  () => profile.data,
  (data) => data && Object.assign(form, JSON.parse(JSON.stringify(data))),
  { immediate: true },
)
const dirty = computed(() => profile.data && JSON.stringify(form) !== JSON.stringify(profile.data))

const save = useCall({ url: method('save_my_profile'), method: 'POST', immediate: false })
async function saveProfile() {
  await save.submit({ profile: form })
  if (save.error) return toast.error(errorText(save.error))
  await profile.reload()
  toast.success('Profile saved', { id: 'profile-saved' })
}
const card = computed(() => profile.data && { ...profile.data, category: profile.data.member_category })
</script>

<template>
  <AppHeader title="Profile">
    <Button variant="solid" label="Save" :disabled="!dirty" :loading="save.loading" @click="saveProfile" />
  </AppHeader>

  <div class="mx-auto w-full max-w-3xl space-y-10 px-3 pb-28 pt-5 sm:px-5">
    <ErrorMessage v-if="profile.error" :message="errorText(profile.error)" />
    <template v-if="!profile.data && !profile.error">
      <Skeleton class="h-52 w-full rounded-7" />
      <Skeleton class="h-64 w-full" />
    </template>

    <template v-if="profile.data">
      <RouterLink :to="{ name: 'Card' }" class="block" aria-label="Open my membership card">
        <MembershipCard :member="card" />
      </RouterLink>
      <p class="-mt-6 text-sm text-ink-gray-5">
        Member since {{ formatDate(profile.data.joining_date) }}. Your name and ID can only be changed by the librarian.
      </p>

      <form class="space-y-11" @submit.prevent="saveProfile">
        <section class="space-y-4">
          <div>
            <h2 class="text-lg-semibold">Contact</h2>
            <p class="mt-1 text-p-sm text-ink-gray-5">Reminders and receipts go to this email and number.</p>
          </div>
          <div class="grid gap-4 sm:grid-cols-2">
            <FormControl v-model="form.mobile" type="tel" label="Mobile number" />
            <FormControl v-model="form.email" type="email" label="Email" />
          </div>
          <FormControl v-model="form.address" type="textarea" label="Address" :rows="3" />
        </section>

        <section class="space-y-4">
          <div>
            <h2 class="text-lg-semibold">Reading interests</h2>
            <p class="mt-1 text-p-sm text-ink-gray-5">Used for your recommendations on the home page.</p>
          </div>
          <MultiSelect
            v-model="form.preferred_categories"
            :options="categoryOptions"
            label="Favourite categories"
            placeholder="Pick a few categories"
          />
          <FormControl v-model="form.favourite_authors" label="Favourite authors" description="Separate names with commas" />
          <div class="grid gap-4 sm:grid-cols-2">
            <FormControl v-model="form.occupation" label="Occupation" />
            <FormControl v-model="form.educational_qualification" label="Educational qualification" />
          </div>
          <FormControl v-model="form.academic_interests" type="textarea" label="Academic interests" :rows="2" />
          <FormControl v-model="form.reading_habits" type="textarea" label="Reading habits" :rows="2" />
        </section>
        <div class="flex justify-end">
          <Button type="submit" variant="solid" label="Save changes" :disabled="!dirty" :loading="save.loading" />
        </div>
      </form>
    </template>
  </div>
</template>
