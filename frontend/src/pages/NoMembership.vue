<script setup>
import { Button } from 'frappe-ui'
import AppHeader from '@/components/AppHeader.vue'
import EmptyState from '@/components/EmptyState.vue'
import { logout, session } from '@/session'
</script>

<template>
  <AppHeader title="BTMHSS Library" />
  <div class="mx-auto max-w-lg px-3 pt-10">
    <EmptyState
      icon="lucide-id-card"
      :title="`Hello ${session.full_name || ''}`"
      description="Your login isn't linked to a library membership yet. Please ask the librarian to link it, or register at the library desk."
    >
      <div class="mt-2 flex gap-2">
        <Button label="Browse catalogue" :route="{ name: 'Catalogue' }" />
        <Button variant="ghost" label="Log out" @click="logout" />
      </div>
    </EmptyState>
  </div>
</template>
