<script setup>
    import { ref, onMounted, watch } from 'vue'
    import { useRouter, useRoute } from 'vue-router'
    import { useApi } from '../composables/useApi'
    import { useAuth } from '../composables/useAuth'

    const router = useRouter()
    const route = useRoute()
    const { get, patch } = useApi()
    const { logout } = useAuth()

    const applications = ref([])
    const detail = ref(null)
    const error = ref(null)

    async function loadApplications() {
        const res = await get('/candidate/applications', d => d.enrollmentData || [])
        if (res) applications.value = res
    }

    async function loadDetail(id) {
        const res = await get(`/candidate/application/${id}`)
        if (res) detail.value = res
    }

    async function respondToOffer(decision) {
        const res = await patch(`/candidate/application/${detail.value.id}`, { status: decision })
        if (res) {
            detail.value.status = decision
        }
    }

    onMounted(async () => {
        if (route.name === 'seeker-request' && route.params.id) {
            await loadDetail(parseInt(route.params.id))
        } else {
            await loadApplications()
        }
    })

    watch(() => route.params.id, async (newId) => {
        if (newId) {
            detail.value = null
            await loadDetail(parseInt(newId))
        }
    })

    function signOut() {
        logout()
        router.push({ name: 'home' })
    }
</script>

<template>
    <div class="dashboard-wrapper">
        <nav class="top-bar">
            <h2 class="brand">Candidate — My Applications</h2>
            <div class="top-actions">
                <button class="btn btn-nav" @click="router.push({name: 'seeker-home'})">Dashboard</button>
                <button class="btn btn-logout" @click="signOut">Logout</button>
            </div>
        </nav>
        <div class="dashboard-body">
            <div v-if="detail">
                <h2 class="section-title">Application Detail</h2>
                <div class="detail-card">
                    <div class="detail-row"><span class="detail-label">Job Title:</span><span class="detail-value">{{ detail.job_title }}</span></div>
                    <div class="detail-row"><span class="detail-label">Employer:</span><span class="detail-value">{{ detail.employer_name }}</span></div>
                    <div class="detail-row"><span class="detail-label">Description:</span><span class="detail-value">{{ detail.description }}</span></div>
                    <div class="detail-row"><span class="detail-label">Status:</span><span class="detail-value">
                        <span :class="'badge badge-' + (detail.status || 'pending').toLowerCase()">{{ detail.status || 'Pending' }}</span>
                    </span></div>
                    <div class="detail-row"><span class="detail-label">Applied On:</span><span class="detail-value">{{ detail.submitted_at ? new Date(detail.submitted_at).toLocaleDateString() : '—' }}</span></div>
                    <div class="detail-row" v-if="detail.interview_date"><span class="detail-label">Interview:</span><span class="detail-value">{{ detail.interview_date }} {{ detail.interview_location ? 'at ' + detail.interview_location : '' }}</span></div>
                    <div class="detail-row" v-if="detail.salary"><span class="detail-label">Salary:</span><span class="detail-value">{{ detail.salary }}</span></div>
                    <div class="detail-row" v-if="detail.joining_date"><span class="detail-label">Joining:</span><span class="detail-value">{{ detail.joining_date }}</span></div>
                    <div class="detail-row" v-if="detail.feedback"><span class="detail-label">Feedback:</span><span class="detail-value">{{ detail.feedback }}</span></div>
                    <div class="detail-row" v-if="detail.status === 'offer_issued'">
                        <span class="detail-label">Action:</span>
                        <span class="detail-value">
                            <button @click="respondToOffer('offer_accepted')" class="btn btn-sm btn-success me-1">Accept Offer</button>
                            <button @click="respondToOffer('offer_declined')" class="btn btn-sm btn-decline">Decline Offer</button>
                        </span>
                    </div>
                </div>
            </div>
            <div v-else>
                <h2 class="section-title">My Applications</h2>

                <div v-if="applications.length === 0" class="empty-state">
                    <p>You have not applied to any jobs yet. <router-link :to="{name: 'seeker-home'}" class="link">Browse jobs</router-link></p>
                </div>

                <div class="table-container" v-else>
                    <table class="data-table">
                        <thead>
                            <tr><th>Job Title</th><th>Employer</th><th>Applied On</th><th>Status</th><th>Actions</th></tr>
                        </thead>
                        <tbody>
                            <tr v-for="a in applications" :key="a.id">
                                <td>{{ a.job_title || a.job_id }}</td>
                                <td>{{ a.employer_name || '—' }}</td>
                                <td>{{ a.submitted_at ? new Date(a.submitted_at).toLocaleDateString() : '—' }}</td>
                                <td>
                                    <span :class="'badge badge-' + (a.status || 'pending').toLowerCase()">
                                        {{ a.status || 'Pending' }}
                                    </span>
                                </td>
                                <td>
                                    <button class="btn btn-sm btn-accept" @click="router.push({name: 'seeker-request', params: {id: a.id}})">View</button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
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
.btn-nav { background: rgba(255, 255, 255, 0.05); color: #cbd5e1; border: 1px solid rgba(255, 255, 255, 0.1); padding: 8px 20px; border-radius: 8px; font-weight: 600; font-size: 0.85rem; cursor: pointer; }
.btn-nav:hover { background: rgba(255, 255, 255, 0.1); color: #ffffff; }
.btn-logout { background: rgba(248, 113, 113, 0.15); color: #fca5a5; border: 1px solid rgba(248, 113, 113, 0.2); padding: 8px 20px; border-radius: 8px; font-weight: 600; font-size: 0.85rem; cursor: pointer; }
.btn-logout:hover { background: rgba(248, 113, 113, 0.25); color: #f87171; }
.dashboard-body { max-width: 1200px; margin: 0 auto; padding: 32px; }
.header-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
.section-title { font-size: 1.8rem; font-weight: 700; margin-bottom: 24px; color: #ffffff; }
.empty-state { text-align: center; padding: 60px 20px; color: #64748b; border: 1px dashed rgba(255, 255, 255, 0.1); border-radius: 12px; }
.link { color: #38bdf8; text-decoration: none; }
.link:hover { text-decoration: underline; }
.table-container { overflow-x: auto; border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { background: rgba(30, 41, 59, 0.4); padding: 12px 16px; text-align: left; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px; color: #94a3b8; font-weight: 600; }
.data-table td { padding: 12px 16px; border-top: 1px solid rgba(255, 255, 255, 0.04); font-size: 0.9rem; }
.data-table tr:hover td { background: rgba(255, 255, 255, 0.02); }
.btn-sm { padding: 6px 12px; font-size: 0.75rem; border-radius: 6px; font-weight: 600; border: none; cursor: pointer; }
.btn-accept { background: rgba(52, 211, 153, 0.15); color: #6ee7b7; }
.btn-accept:hover { background: rgba(52, 211, 153, 0.25); }
.btn-success { background: rgba(52, 211, 153, 0.15); color: #6ee7b7; border: 1px solid rgba(52, 211, 153, 0.2); padding: 6px 12px; font-size: 0.75rem; border-radius: 6px; font-weight: 600; cursor: pointer; }
.btn-success:hover { background: rgba(52, 211, 153, 0.25); }
.btn-decline { background: rgba(248, 113, 113, 0.15); color: #fca5a5; border: 1px solid rgba(248, 113, 113, 0.2); padding: 6px 12px; font-size: 0.75rem; border-radius: 6px; font-weight: 600; cursor: pointer; }
.btn-decline:hover { background: rgba(248, 113, 113, 0.25); }
.me-1 { margin-right: 4px; }
.badge { font-size: 0.75rem; font-weight: 600; padding: 4px 10px; border-radius: 20px; }
.badge-pending { background: rgba(251, 191, 36, 0.15); color: #fcd34d; }
.badge-registered { background: rgba(56, 189, 248, 0.15); color: #7dd3fc; }
.badge-shortlisted { background: rgba(52, 211, 153, 0.15); color: #6ee7b7; }
.badge-refused { background: rgba(248, 113, 113, 0.15); color: #fca5a5; }
.badge-offer_issued { background: rgba(251, 191, 36, 0.15); color: #fcd34d; }
.badge-offer_accepted { background: rgba(52, 211, 153, 0.15); color: #6ee7b7; }
.badge-offer_declined { background: rgba(248, 113, 113, 0.15); color: #fca5a5; }
.error-text { color: #f87171; font-size: 0.85rem; text-align: center; padding: 10px; margin-top: 20px; }
.detail-card { background: rgba(30, 41, 59, 0.6); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; padding: 24px; }
.detail-row { display: flex; padding: 10px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.04); }
.detail-label { width: 140px; font-weight: 600; color: #94a3b8; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px; }
.detail-value { flex: 1; color: #e2e8f0; }
</style>