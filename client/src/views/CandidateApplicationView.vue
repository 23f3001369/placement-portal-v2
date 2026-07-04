<script setup>
    import { ref, onMounted } from 'vue'
    import { useRouter } from 'vue-router'
    import { useApi } from '../composables/useApi'
    import { useAuth } from '../composables/useAuth'

    const router = useRouter()
    const { get } = useApi()
    const { logout } = useAuth()

    const applications = ref([])
    const error = ref(null)

    onMounted(async () => {
        const res = await get('/candidate/applications')
        if (res) applications.value = res
    })

    function signOut() {
        logout()
        router.push({ name: 'welcome' })
    }
</script>

<template>
    <div class="dashboard-wrapper">
        <nav class="top-bar">
            <h2 class="brand">Candidate — My Applications</h2>
            <div class="top-actions">
                <button class="btn btn-nav" @click="router.push({name: 'candidateDashboard'})">Dashboard</button>
                <button class="btn btn-logout" @click="signOut">Logout</button>
            </div>
        </nav>
        <div class="dashboard-body">
            <h2 class="section-title">My Applications</h2>

            <div v-if="applications.length === 0" class="empty-state">
                <p>You have not applied to any jobs yet. <router-link :to="{name: 'candidateJobs'}" class="link">Browse jobs</router-link></p>
            </div>

            <div class="table-container" v-else>
                <table class="data-table">
                    <thead>
                        <tr><th>Job Title</th><th>Employer</th><th>Applied On</th><th>Status</th></tr>
                    </thead>
                    <tbody>
                        <tr v-for="a in applications" :key="a.id">
                            <td>{{ a.job_title || a.job_id }}</td>
                            <td>{{ a.employer_name || '—' }}</td>
                            <td>{{ a.created_at ? new Date(a.created_at).toLocaleDateString() : '—' }}</td>
                            <td>
                                <span :class="'badge badge-' + (a.status || 'pending').toLowerCase()">
                                    {{ a.status || 'Pending' }}
                                </span>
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
.empty-state { text-align: center; padding: 60px 20px; color: #64748b; border: 1px dashed rgba(255, 255, 255, 0.1); border-radius: 12px; }
.link { color: #38bdf8; text-decoration: none; }
.link:hover { text-decoration: underline; }
.table-container { overflow-x: auto; border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { background: rgba(30, 41, 59, 0.4); padding: 12px 16px; text-align: left; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px; color: #94a3b8; font-weight: 600; }
.data-table td { padding: 12px 16px; border-top: 1px solid rgba(255, 255, 255, 0.04); font-size: 0.9rem; }
.data-table tr:hover td { background: rgba(255, 255, 255, 0.02); }
.badge { font-size: 0.75rem; font-weight: 600; padding: 4px 10px; border-radius: 20px; }
.badge-pending { background: rgba(251, 191, 36, 0.15); color: #fcd34d; }
.badge-accepted { background: rgba(52, 211, 153, 0.15); color: #6ee7b7; }
.badge-rejected { background: rgba(248, 113, 113, 0.15); color: #fca5a5; }
.error-text { color: #f87171; font-size: 0.85rem; text-align: center; padding: 10px; margin-top: 20px; }
</style>
