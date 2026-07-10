<script setup>
    // redirect — admin details are shown in the dashboard itself
    import { onMounted } from 'vue'
    import { useRouter } from 'vue-router'

    const router = useRouter()
    onMounted(() => router.replace({ name: 'admin-home' }))
</script>
<template><div class="redirect-msg">Redirecting to dashboard...</div></template>
<style scoped>
.redirect-msg { color: #64748b; text-align: center; padding: 40px; background: #0f172a; min-height: 100vh; }
</style>
