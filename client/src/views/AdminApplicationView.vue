<script setup>
    import { ref, onMounted } from 'vue'
    import { useRouter } from 'vue-router'
    import { useApi } from '../composables/useApi'
    import { useAuth } from '../composables/useAuth'

    const router = useRouter()
    const { get, post } = useApi()
    const { logout } = useAuth()

    const applications = ref([])
    const error = ref(null)

    onMounted(async () => {
        const res = await get('/admin/applications')
        if (res) applications.value = res
    })

    async function deleteApplication(appId) {
        if (!confirm('Delete this application?')) return
        const res = await post(`/admin/applications/${appId}/delete`, {})
        if (res) {
            const a = await get('/admin/applications')
            if (a) applications.value = a
        }
    }

    function signOut() {
        logout()
        router.push({ name: 'welcome' })
    }
</script>

<template>
    <div class="dashboard-wrapper">
        <nav class="top-bar">
            <h2 class="brand">Admin — Applications</h2>
            <div class="top-actions">
                <button class="btn btn-nav" @click="router.push({name: 'adminDashboard'})">Dashboard</button>
                <button class="btn btn-logout" @click="signOut">Logout</button>
            </div>
        </nav>
        <div class="dashboard-body">
            <h2 class="section-title">Application Management</h2>

            <div class="table-container">
                <table class="data-table">
                    <thead>
                        <tr><th>Candidate</th><th>Job Title</th><th>Employer</th><th>Status</th><th>Applied</th><th>Actions</th></tr>
                    </thead>
                    <tbody>
                        <tr v-for="a in applications" :key="a.id">
                            <td>{{ a.candidate_name || a.candidate_id }}</td>
                            <td>{{ a.job_title || a.job_id }}</td>
                            <td>{{ a.employer_name || '—' }}</td>
                            <td>
                                <span :class="'badge badge-status badge-' + (a.status || 'pending').toLowerCase()">
                                    {{ a.status || 'Pending' }}
                                </span>
                            </td>
                            <td>{{ a.created_at ? new Date(a.created_at).toLocaleDateString() : '—' }}</td>
                            <td>
                                <button class="btn btn-sm btn-danger" @click="deleteApplication(a.id)">Delete</button>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <p v-if="error" class="error-text">{{ error }}</p>
        </div>
    </div>
</template>

<style scoped>
.dashboard-wrapper { min-height: 100vh; background: #0f172a; color: #e2e8f0; }
.top-bar { display: flex; justify-content: space-between; align-items: center; padding: 16px 32px; background: rgba(30, 41, 59, 0.8); backdrop-filter: blur(8px); border-bottom: 1px solid rgba(255, 255, 255, 0.06); }
.brand { font-size: 1.3rem; font-weight: 700; color: #ffffff; }
.top-actions { display: flex; gap: 12px; }
.btn-nav { background: rgba(255, 255, 255, 0.05); color: #cbd5e1; border: 1px solid rgba(255, 255, 255, 0.1); padding: 8px 20px; border-radius: 8px; font-weight: 600; font-size: 0.85rem; }
.btn-nav:hover { background: rgba(255, 255, 255, 0.1); color: #ffffff; }
.btn-logout { background: rgba(248, 113, 113, 0.15); color: #fca5a5; border: 1px solid rgba(248, 113, 113, 0.2); padding: 8px 20px; border-radius: 8px; font-weight: 600; font-size: 0.85rem; }
.btn-logout:hover { background: rgba(248, 113, 113, 0.25); color: #f87171; }
.dashboard-body { max-width: 1200px; margin: 0 auto; padding: 32px; }
.section-title { font-size: 1.8rem; font-weight: 700; margin-bottom: 24px; color: #ffffff; }
.table-container { overflow-x: auto; border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { background: rgba(30, 41, 59, 0.4); padding: 12px 16px; text-align: left; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px; color: #94a3b8; font-weight: 600; }
.data-table td { padding: 12px 16px; border-top: 1px solid rgba(255, 255, 255, 0.04); font-size: 0.9rem; }
.data-table tr:hover td { background: rgba(255, 255, 255, 0.02); }
.btn-sm { padding: 6px 12px; font-size: 0.75rem; border-radius: 6px; font-weight: 600; border: none; cursor: pointer; }
.btn-danger { background: rgba(248, 113, 113, 0.15); color: #fca5a5; }
.btn-danger:hover { background: rgba(248, 113, 113, 0.25); }
.badge-status { font-size: 0.75rem; font-weight: 600; padding: 4px 10px; border-radius: 20px; }
.badge-pending { background: rgba(251, 191, 36, 0.15); color: #fcd34d; }
.badge-accepted { background: rgba(52, 211, 153, 0.15); color: #6ee7b7; }
.badge-rejected { background: rgba(248, 113, 113, 0.15); color: #fca5a5; }
.error-text { color: #f87171; font-size: 0.85rem; text-align: center; padding: 10px; margin-top: 20px; }
</style>
