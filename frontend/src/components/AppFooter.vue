<script setup>
defineProps({
  // 'sidebar' = two compact lines for the desktop sidebar; 'page' = centred line under page content
  variant: { type: String, default: 'page' },
})
const year = new Date().getFullYear()
</script>

<template>
  <footer
    class="text-xs text-ink-gray-4"
    :class="variant === 'sidebar' ? 'space-y-0.5 border-t px-4 py-3' : 'px-3 pb-24 pt-2 text-center'"
  >
    <p>© {{ year }} BTMHSS Thurayur</p>
    <p>
      <a
        href="https://www.zoul.one/"
        target="_blank"
        rel="noopener"
        class="underline decoration-outline-gray-2 underline-offset-2 transition hover:text-ink-gray-6"
      >Zoul Technologies Pvt Ltd</a>
    </p>
  </footer>
</template>
