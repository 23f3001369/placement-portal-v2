<script setup>
    import { ref, onMounted, computed } from 'vue'
    import { useRoute, useRouter } from 'vue-router'
    import { useApi } from '../composables/useApi'
    import { useAuth } from '../composables/useAuth'

    const route = useRoute()
    const router = useRouter()
    const { get, post, patch } = useApi()
    const { logout } = useAuth()

    const jobId = computed(() => route.params.id ? parseInt(route.params.id) : null)

    const job = ref(null)
    const allJobs = ref([])
    const showForm = ref(false)
    const editingId = ref(null)
    const form = ref({ title: '', description: '', deadline: '', vacancies: 1, required_skills: '', min_gpa: 0, eligible_branches: '', eligible_graduation_years: '' })
    const error = ref(null)

    function formatDate(d) {
        if (!d) return '—'
        return new Date(d).toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
    }

    onMounted(async () => {
        if (jobId.value) {
            const res = await get(`/employer/jobs/${jobId.value}`)
            if (res) job.value = res
        } else {
            const res = await get('/employer/jobs', d => d.jobs || [])
            if (res) allJobs.value = res
        }
    })

    function openEdit() {
        if (!job.value) return
        editingId.value = job.value.id
        form.value = {
            title: job.value.title,
            description: job.value.description || '',
            deadline: job.value.deadline || '',
            vacancies: job.value.vacancies || 1,
            required_skills: job.value.required_skills || '',
            min_gpa: job.value.min_gpa || 0,
            eligible_branches: job.value.eligible_branches || '',
            eligible_graduation_years: job.value.eligible_graduation_years || ''
        }
        showForm.value = true
        error.value = null
    }

    function openCreate() {
        editingId.value = null
        form.value = { title: '', description: '', deadline: '', vacancies: 1, required_skills: '', min_gpa: 0, eligible_branches: '', eligible_graduation_years: '' }
        showForm.value = true
        error.value = null
    }

    function openEditJob(j) {
        editingId.value = j.id
        form.value = {
            title: j.title,
            description: j.description || '',
            deadline: j.deadline || '',
            vacancies: j.vacancies || 1,
            required_skills: j.required_skills || '',
            min_gpa: j.min_gpa || 0,
            eligible_branches: j.eligible_branches || '',
            eligible_graduation_years: j.eligible_graduation_years || ''
        }
        showForm.value = true
        error.value = null
    }

    async function saveJob() {
        error.value = null
        const payload = { ...form.value, vacancies: parseInt(form.value.vacancies) }
        let res
        if (editingId.value) {
            res = await patch(`/employer/jobs/${editingId.value}`, payload)
        } else {
            res = await post('/employer/jobs', payload)
        }
        if (res) {
            showForm.value = false
            if (jobId.value && editingId.value === jobId.value) {
                const j = await get(`/employer/jobs/${jobId.value}`)
                if (j) job.value = j
            } else if (!jobId.value) {
                const j = await get('/employer/jobs', d => d.jobs || [])
                if (j) allJobs.value = j
            }
        }
    }

    async function deleteJob(jobIdToDelete) {
        if (!confirm('Delete this job listing?')) return
        const res = await post(`/employer/jobs/${jobIdToDelete}/delete`, {})
        if (res) {
            if (jobId.value) {
                router.push({ name: 'sponsor-home' })
            } else {
                const j = await get('/employer/jobs', d => d.jobs || [])
                if (j) allJobs.value = j
            }
        }
    }

    function signOut() {
        logout()
        router.push({ name: 'home' })
    }

    function goBack() {
        router.push({ name: 'sponsor-home' })
    }
</script>

<template>
    <div class="dashboard-wrapper">
        <nav class="top-bar">
            <h2 class="brand">Employer — {{ jobId ? 'Job Details' : 'Job Listings' }}</h2>
            <div class="top-actions">
                <button class="btn btn-nav" @click="goBack">Dashboard</button>
                <button class="btn btn-logout" @click="signOut">Logout</button>
            </div>
        </nav>
        <div class="dashboard-body">

            <template v-if="jobId && job">
                <div class="header-row">
                    <h2 class="section-title">{{ job.title }}</h2>
                    <div class="actions-row">
                        <button class="btn btn-edit" @click="openEdit">Edit</button>
                        <button class="btn btn-danger" @click="deleteJob(job.id)">Delete</button>
                    </div>
                </div>

                <div class="detail-grid">
                    <div class="detail-card">
                        <span class="detail-label">Status</span>
                        <span class="detail-value">{{ job.status || '—' }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Deadline</span>
                        <span class="detail-value">{{ formatDate(job.deadline) }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Vacancies</span>
                        <span class="detail-value">{{ job.vacancies }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Min GPA</span>
                        <span class="detail-value">{{ job.min_gpa }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Eligible Departments</span>
                        <span class="detail-value">{{ job.eligible_branches || '—' }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Skills Required</span>
                        <span class="detail-value">{{ job.required_skills || '—' }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Eligible Graduation Years</span>
                        <span class="detail-value">{{ job.eligible_graduation_years || '—' }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Created At</span>
                        <span class="detail-value">{{ formatDate(job.created_at) }}</span>
                    </div>
                    <div class="detail-card full-width-card">
                        <span class="detail-label">Description</span>
                        <p class="detail-text">{{ job.description || 'No description' }}</p>
                    </div>
                </div>

                <div v-if="job.enrollments && job.enrollments.length" class="table-container">
                    <h3 class="subsection-title">Applications ({{ job.enrollments.length }})</h3>
                    <table class="data-table">
                        <thead>
                            <tr><th>Candidate</th><th>GPA</th><th>Submitted</th><th>Status</th></tr>
                        </thead>
                        <tbody>
                            <tr v-for="app in job.enrollments" :key="app.id">
                                <td>{{ app.candidate_name }}</td>
                                <td>{{ app.gpa }}</td>
                                <td>{{ formatDate(app.submitted_at) }}</td>
                                <td>{{ app.status }}</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </template>

            <template v-else-if="!jobId">
                <div class="header-row">
                    <h2 class="section-title">All Job Listings</h2>
                    <button class="btn btn-primary" @click="openCreate">+ Create Job</button>
                </div>

                <div class="table-container">
                    <table class="data-table">
                        <thead>
                            <tr><th>Title</th><th>Deadline</th><th>Vacancies</th><th>Status</th><th>Actions</th></tr>
                        </thead>
                        <tbody>
                            <tr v-for="j in allJobs" :key="j.id">
                                <td>{{ j.title }}</td>
                                <td>{{ formatDate(j.deadline) }}</td>
                                <td>{{ j.vacancies || '—' }}</td>
                                <td>{{ j.status || '—' }}</td>
                                <td class="actions-cell">
                                    <button class="btn btn-sm btn-edit" @click="openEditJob(j)">Edit</button>
                                    <button class="btn btn-sm btn-danger" @click="deleteJob(j.id)">Delete</button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </template>

            <div v-if="jobId && !job && !error" class="loading-state">Loading job details...</div>
            <div v-if="jobId && error" class="error-text">{{ error }}</div>

            <div v-if="showForm" class="form-card">
                <h3>{{ editingId ? 'Edit Job' : 'Create Job' }}</h3>
                <form @submit.prevent="saveJob" class="grid-form">
                    <div class="form-field">
                        <label class="form-label">Job Title</label>
                        <input v-model="form.title" type="text" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Deadline</label>
                        <input v-model="form.deadline" type="datetime-local" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Vacancies</label>
                        <input v-model.number="form.vacancies" type="number" min="1" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Min GPA</label>
                        <input v-model.number="form.min_gpa" type="number" step="0.1" min="0" max="10" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Eligible Departments</label>
                        <input v-model="form.eligible_branches" type="text" class="form-input" placeholder="CSE,IT,AIML" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Skills Required</label>
                        <input v-model="form.required_skills" type="text" class="form-input" placeholder="Python,JavaScript,SQL" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Eligible Graduation Years</label>
                        <input v-model="form.eligible_graduation_years" type="text" class="form-input" placeholder="2025,2026" required/>
                    </div>
                    <div class="form-field full-width">
                        <label class="form-label">Description</label>
                        <textarea v-model="form.description" class="form-input" rows="4" required></textarea>
                    </div>
                    <div class="form-actions full-width">
                        <button type="submit" class="btn btn-save">{{ editingId ? 'Update' : 'Create' }}</button>
                        <button type="button" class="btn btn-cancel" @click="showForm = false">Cancel</button>
                    </div>
                </form>
                <p v-if="error" class="error-text">{{ error }}</p>
            </div>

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
.section-title { font-size: 1.8rem; font-weight: 700; color: #ffffff; }
.subsection-title { font-size: 1.2rem; font-weight: 600; color: #e2e8f0; margin-bottom: 12px; }
.actions-row { display: flex; gap: 10px; }
.btn-primary { background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%); color: #ffffff; padding: 10px 24px; border-radius: 10px; font-weight: 600; font-size: 0.9rem; border: none; cursor: pointer; }
.btn-primary:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(14, 165, 233, 0.3); }
.btn-edit { background: rgba(56, 189, 248, 0.15); color: #7dd3fc; padding: 8px 20px; border-radius: 8px; font-weight: 600; font-size: 0.85rem; border: none; cursor: pointer; }
.btn-edit:hover { background: rgba(56, 189, 248, 0.25); }
.btn-danger { background: rgba(248, 113, 113, 0.15); color: #fca5a5; padding: 8px 20px; border-radius: 8px; font-weight: 600; font-size: 0.85rem; border: none; cursor: pointer; }
.btn-danger:hover { background: rgba(248, 113, 113, 0.25); }
.form-card { background: rgba(30, 41, 59, 0.6); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; padding: 24px; margin-bottom: 24px; margin-top: 24px; }
.form-card h3 { font-size: 1.1rem; font-weight: 600; margin-bottom: 16px; color: #e2e8f0; }
.grid-form { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.full-width { grid-column: 1 / -1; }
.form-field { display: flex; flex-direction: column; gap: 6px; }
.form-label { color: #94a3b8; font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }
.form-input { background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 8px; padding: 10px 14px; color: #ffffff; font-size: 0.9rem; transition: all 0.3s; }
.form-input:focus { outline: none; border-color: #38bdf8; box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.15); }
.form-actions { display: flex; gap: 12px; }
.btn-save { background: linear-gradient(135deg, #10b981 0%, #059669 100%); color: #ffffff; padding: 10px 24px; border-radius: 8px; font-weight: 600; border: none; cursor: pointer; }
.btn-save:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3); }
.btn-cancel { background: rgba(255, 255, 255, 0.05); color: #cbd5e1; border: 1px solid rgba(255, 255, 255, 0.1); padding: 10px 24px; border-radius: 8px; font-weight: 600; cursor: pointer; }
.btn-cancel:hover { background: rgba(255, 255, 255, 0.1); }
.table-container { overflow-x: auto; border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; margin-top: 20px; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { background: rgba(30, 41, 59, 0.4); padding: 12px 16px; text-align: left; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px; color: #94a3b8; font-weight: 600; }
.data-table td { padding: 12px 16px; border-top: 1px solid rgba(255, 255, 255, 0.04); font-size: 0.9rem; }
.data-table tr:hover td { background: rgba(255, 255, 255, 0.02); }
.actions-cell { display: flex; gap: 8px; }
.btn-sm { padding: 6px 12px; font-size: 0.75rem; border-radius: 6px; font-weight: 600; border: none; cursor: pointer; }
.error-text { color: #f87171; font-size: 0.85rem; text-align: center; padding: 10px; margin-top: 12px; }
.loading-state { text-align: center; padding: 60px 20px; color: #94a3b8; font-size: 1.1rem; }

.detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 24px; }
.detail-card { background: rgba(30, 41, 59, 0.6); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 10px; padding: 16px; }
.detail-label { display: block; color: #94a3b8; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 6px; }
.detail-value { color: #e2e8f0; font-size: 1rem; font-weight: 500; }
.detail-text { color: #cbd5e1; font-size: 0.9rem; line-height: 1.6; margin: 0; }
.full-width-card { grid-column: 1 / -1; }
</style>
