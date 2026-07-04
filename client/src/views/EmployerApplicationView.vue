<script setup>
    import { ref, onMounted } from 'vue'
    import { useRouter } from 'vue-router'
    import { useApi } from '../composables/useApi'
    import { useAuth } from '../composables/useAuth'

    const router = useRouter()
    const { get, post, patch } = useApi()
    const { logout } = useAuth()

    const applications = ref([])
    const filterStatus = ref('')
    const error = ref(null)

    async function loadApplications(status) {
        const url = status ? `/employer/applications?status=${status}` : '/employer/applications'
        const res = await get(url)
        if (res) applications.value = res
    }

    onMounted(() => loadApplications())

    async function updateStatus(appId, newStatus) {
        const res = await patch(`/employer/applications/${appId}/status`, { status: newStatus })
        if (res) await loadApplications(filterStatus.value)
    }

    function signOut() {
        logout()
        router.push({ name: 'welcome' })
    }
</script>

<template>
    <div class="dashboard-wrapper">
        <nav class="top-bar">
            <h2 class="brand">Employer — Applications</h2>
            <div class="top-actions">
                <button class="btn btn-nav" @click="router.push({name: 'employerDashboard'})">Dashboard</button>
                <button class="btn btn-logout" @click="signOut">Logout</button>
            </div>
        </nav>
        <div class="dashboard-body">
            <div class="header-row">
                <h2 class="section-title">Candidate Applications</h2>
                <div class="filter-group">
                    <select v-model="filterStatus" @change="loadApplications(filterStatus)" class="filter-select">
                        <option value="">All Status</option>
                        <option value="pending">Pending</option>
                        <option value="accepted">Accepted</option>
                        <option value="rejected">Rejected</option>
                    </select>
                </div>
            </div>

            <div class="table-container">
                <table class="data-table">
                    <thead>
                        <tr><th>Candidate</th><th>Job Title</th><th>Applied On</th><th>Status</th><th>Actions</th></tr>
                    </thead>
                    <tbody>
                        <tr v-for="a in applications" :key="a.id">
                            <td>{{ a.candidate_name || a.candidate_id }}</td>
                            <td>{{ a.job_title || a.job_id }}</td>
                            <td>{{ a.created_at ? new Date(a.created_at).toLocaleDateString() : '—' }}</td>
                            <td>
                                <span :class="'badge badge-' + (a.status || 'pending').toLowerCase()">
                                    {{ a.status || 'Pending' }}
                                </span>
                            </td>
                            <td class="actions-cell">
                                <button
                                    v-if="a.status !== 'accepted'"
                                    class="btn btn-sm btn-accept"
                                    @click="updateStatus(a.id, 'accepted')">Accept</button>
                                <button
                                    v-if="a.status !== 'rejected'"
                                    class="btn btn-sm btn-reject"
                                    @click="updateStatus(a.id, 'rejected')">Reject</button>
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
.header-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
.section-title { font-size: 1.8rem; font-weight: 700; color: #ffffff; }
.filter-select { background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 8px; padding: 10px 14px; color: #ffffff; font-size: 0.9rem; }
.filter-select:focus { outline: none; border-color: #38bdf8; }
.table-container { overflow-x: auto; border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { background: rgba(30, 41, 59, 0.4); padding: 12px 16px; text-align: left; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px; color: #94a3b8; font-weight: 600; }
.data-table td { padding: 12px 16px; border-top: 1px solid rgba(255, 255, 255, 0.04); font-size: 0.9rem; }
.data-table tr:hover td { background: rgba(255, 255, 255, 0.02); }
.actions-cell { display: flex; gap: 8px; }
.btn-sm { padding: 6px 12px; font-size: 0.75rem; border-radius: 6px; font-weight: 600; border: none; cursor: pointer; }
.btn-accept { background: rgba(52, 211, 153, 0.15); color: #6ee7b7; }
.btn-accept:hover { background: rgba(52, 211, 153, 0.25); }
.btn-reject { background: rgba(248, 113, 113, 0.15); color: #fca5a5; }
.btn-reject:hover { background: rgba(248, 113, 113, 0.25); }
.badge { font-size: 0.75rem; font-weight: 600; padding: 4px 10px; border-radius: 20px; }
.badge-pending { background: rgba(251, 191, 36, 0.15); color: #fcd34d; }
.badge-accepted { background: rgba(52, 211, 153, 0.15); color: #6ee7b7; }
.badge-rejected { background: rgba(248, 113, 113, 0.15); color: #fca5a5; }
.error-text { color: #f87171; font-size: 0.85rem; text-align: center; padding: 10px; margin-top: 20px; }
</style>
