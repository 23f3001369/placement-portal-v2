<script setup>
    import { ref, onMounted } from 'vue'
    import { useRouter } from 'vue-router'
    import { useApi } from '../composables/useApi'
    import { useAuth } from '../composables/useAuth'

    const router = useRouter()
    const { get, post } = useApi()
    const { logout } = useAuth()

    const jobs = ref([])
    const myApplications = ref([])
    const error = ref(null)
    const success = ref(null)

    onMounted(async () => {
        const j = await get('/candidate/jobs')
        if (j) jobs.value = j
        const a = await get('/candidate/applications')
        if (a) myApplications.value = a
    })

    function hasApplied(jobId) {
        return myApplications.value.some(a => a.job_id === jobId)
    }

    async function applyForJob(jobId) {
        error.value = null
        success.value = null
        const res = await post(`/candidate/jobs/${jobId}/apply`, {})
        if (res) {
            success.value = 'Application submitted successfully!'
            const a = await get('/candidate/applications')
            if (a) myApplications.value = a
        } else {
            error.value = 'Failed to apply'
        }
    }

    function signOut() {
        logout()
        router.push({ name: 'home' })
    }
</script>

<template>
    <div class="dashboard-wrapper">
        <nav class="top-bar">
            <h2 class="brand">Candidate — Jobs</h2>
            <div class="top-actions">
                <button class="btn btn-nav" @click="router.push({name: 'seeker-home'})">Dashboard</button>
                <button class="btn btn-logout" @click="signOut">Logout</button>
            </div>
        </nav>
        <div class="dashboard-body">
            <h2 class="section-title">Available Positions</h2>

            <div v-if="success" class="success-text">{{ success }}</div>

            <div v-if="jobs.length === 0" class="empty-state">
                <p>No jobs available at the moment. Check back later.</p>
            </div>

            <div class="job-grid" v-else>
                <div v-for="j in jobs" :key="j.id" class="job-card">
                    <div class="job-header">
                        <h3 class="job-title">{{ j.title }}</h3>
                        <span class="job-type">{{ j.job_type || 'full-time' }}</span>
                    </div>
                    <p class="job-employer">{{ j.employer_name || 'Employer' }}</p>
                    <p class="job-desc">{{ j.description ? j.description.substring(0, 150) + '...' : 'No description provided.' }}</p>
                    <div class="job-meta">
                        <span v-if="j.location">📍 {{ j.location }}</span>
                        <span v-if="j.salary_range">💰 {{ j.salary_range }}</span>
                        <span>👥 {{ j.vacancies || 1 }} vacancy(ies)</span>
                    </div>
                    <button
                        class="btn btn-apply"
                        :disabled="hasApplied(j.id)"
                        @click="applyForJob(j.id)">
                        {{ hasApplied(j.id) ? 'Applied ✓' : 'Apply Now' }}
                    </button>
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
.btn-nav { background: rgba(255, 255, 255, 0.05); color: #cbd5e1; border: 1px solid rgba(255, 255, 255, 0.1); padding: 8px 20px; border-radius: 8px; font-weight: 600; font-size: 0.85rem; }
.btn-nav:hover { background: rgba(255, 255, 255, 0.1); color: #ffffff; }
.btn-logout { background: rgba(248, 113, 113, 0.15); color: #fca5a5; border: 1px solid rgba(248, 113, 113, 0.2); padding: 8px 20px; border-radius: 8px; font-weight: 600; font-size: 0.85rem; }
.btn-logout:hover { background: rgba(248, 113, 113, 0.25); color: #f87171; }
.dashboard-body { max-width: 1200px; margin: 0 auto; padding: 32px; }
.section-title { font-size: 1.8rem; font-weight: 700; margin-bottom: 24px; color: #ffffff; }
.success-text { color: #34d399; font-size: 0.9rem; padding: 12px 16px; background: rgba(52, 211, 153, 0.1); border: 1px solid rgba(52, 211, 153, 0.2); border-radius: 8px; margin-bottom: 20px; }
.empty-state { text-align: center; padding: 60px 20px; color: #64748b; border: 1px dashed rgba(255, 255, 255, 0.1); border-radius: 12px; }
.job-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 20px; }
.job-card { background: rgba(30, 41, 59, 0.6); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; padding: 20px; display: flex; flex-direction: column; gap: 10px; transition: border-color 0.3s; }
.job-card:hover { border-color: rgba(56, 189, 248, 0.3); }
.job-header { display: flex; justify-content: space-between; align-items: flex-start; }
.job-title { font-size: 1.15rem; font-weight: 600; color: #ffffff; margin: 0; }
.job-type { font-size: 0.7rem; font-weight: 600; text-transform: uppercase; color: #38bdf8; background: rgba(56, 189, 248, 0.1); padding: 4px 10px; border-radius: 20px; white-space: nowrap; }
.job-employer { font-size: 0.85rem; color: #94a3b8; margin: 0; }
.job-desc { font-size: 0.85rem; color: #64748b; line-height: 1.5; margin: 0; }
.job-meta { display: flex; flex-wrap: wrap; gap: 12px; font-size: 0.8rem; color: #94a3b8; }
.btn-apply { margin-top: auto; background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%); color: #ffffff; padding: 10px 16px; border-radius: 8px; font-weight: 600; font-size: 0.85rem; border: none; cursor: pointer; transition: all 0.2s; }
.btn-apply:hover:not(:disabled) { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(14, 165, 233, 0.3); }
.btn-apply:disabled { background: rgba(255, 255, 255, 0.1); color: #64748b; cursor: not-allowed; }
.error-text { color: #f87171; font-size: 0.85rem; text-align: center; padding: 10px; margin-top: 20px; }
</style>
