<script setup>
    import { ref, onMounted } from 'vue'
    import { useRouter } from 'vue-router'
    import { useApi } from '../composables/useApi'
    import { useAuth } from '../composables/useAuth'

    const router = useRouter()
    const { get, post, patch } = useApi()
    const { logout } = useAuth()

    const jobs = ref([])
    const showForm = ref(false)
    const editingId = ref(null)
    const form = ref({ title: '', description: '', location: '', job_type: 'full-time', salary_range: '', vacancies: 1 })
    const error = ref(null)

    onMounted(async () => {
        const res = await get('/employer/jobs')
        if (res) jobs.value = res
    })

    function openCreate() {
        editingId.value = null
        form.value = { title: '', description: '', location: '', job_type: 'full-time', salary_range: '', vacancies: 1 }
        showForm.value = true
        error.value = null
    }

    function openEdit(job) {
        editingId.value = job.id
        form.value = {
            title: job.title,
            description: job.description || '',
            location: job.location || '',
            job_type: job.job_type || 'full-time',
            salary_range: job.salary_range || '',
            vacancies: job.vacancies || 1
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
            const j = await get('/employer/jobs')
            if (j) jobs.value = j
        }
    }

    async function deleteJob(jobId) {
        if (!confirm('Delete this job listing?')) return
        const res = await post(`/employer/jobs/${jobId}/delete`, {})
        if (res) {
            const j = await get('/employer/jobs')
            if (j) jobs.value = j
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
            <h2 class="brand">Employer — Jobs</h2>
            <div class="top-actions">
                <button class="btn btn-nav" @click="router.push({name: 'sponsor-home'})">Dashboard</button>
                <button class="btn btn-logout" @click="signOut">Logout</button>
            </div>
        </nav>
        <div class="dashboard-body">
            <div class="header-row">
                <h2 class="section-title">Job Listings</h2>
                <button class="btn btn-primary" @click="openCreate">+ Create Job</button>
            </div>

            <div v-if="showForm" class="form-card">
                <h3>{{ editingId ? 'Edit Job' : 'Create Job' }}</h3>
                <form @submit.prevent="saveJob" class="grid-form">
                    <div class="form-field">
                        <label class="form-label">Job Title</label>
                        <input v-model="form.title" type="text" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Location</label>
                        <input v-model="form.location" type="text" class="form-input"/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Job Type</label>
                        <select v-model="form.job_type" class="form-input">
                            <option value="full-time">Full-Time</option>
                            <option value="part-time">Part-Time</option>
                            <option value="internship">Internship</option>
                            <option value="contract">Contract</option>
                        </select>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Salary Range</label>
                        <input v-model="form.salary_range" type="text" class="form-input" placeholder="e.g. $50k-$70k"/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Vacancies</label>
                        <input v-model="form.vacancies" type="number" min="1" class="form-input" required/>
                    </div>
                    <div class="form-field full-width">
                        <label class="form-label">Description</label>
                        <textarea v-model="form.description" class="form-input" rows="4"></textarea>
                    </div>
                    <div class="form-actions full-width">
                        <button type="submit" class="btn btn-save">{{ editingId ? 'Update' : 'Create' }}</button>
                        <button type="button" class="btn btn-cancel" @click="showForm = false">Cancel</button>
                    </div>
                </form>
                <p v-if="error" class="error-text">{{ error }}</p>
            </div>

            <div class="table-container">
                <table class="data-table">
                    <thead>
                        <tr><th>Title</th><th>Location</th><th>Type</th><th>Vacancies</th><th>Salary</th><th>Actions</th></tr>
                    </thead>
                    <tbody>
                        <tr v-for="j in jobs" :key="j.id">
                            <td>{{ j.title }}</td>
                            <td>{{ j.location || '—' }}</td>
                            <td>{{ j.job_type || '—' }}</td>
                            <td>{{ j.vacancies || '—' }}</td>
                            <td>{{ j.salary_range || '—' }}</td>
                            <td class="actions-cell">
                                <button class="btn btn-sm btn-edit" @click="openEdit(j)">Edit</button>
                                <button class="btn btn-sm btn-danger" @click="deleteJob(j.id)">Delete</button>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>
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
.btn-primary { background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%); color: #ffffff; padding: 10px 24px; border-radius: 10px; font-weight: 600; font-size: 0.9rem; border: none; cursor: pointer; }
.btn-primary:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(14, 165, 233, 0.3); }
.form-card { background: rgba(30, 41, 59, 0.6); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; padding: 24px; margin-bottom: 24px; }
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
.table-container { overflow-x: auto; border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { background: rgba(30, 41, 59, 0.4); padding: 12px 16px; text-align: left; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px; color: #94a3b8; font-weight: 600; }
.data-table td { padding: 12px 16px; border-top: 1px solid rgba(255, 255, 255, 0.04); font-size: 0.9rem; }
.data-table tr:hover td { background: rgba(255, 255, 255, 0.02); }
.actions-cell { display: flex; gap: 8px; }
.btn-sm { padding: 6px 12px; font-size: 0.75rem; border-radius: 6px; font-weight: 600; border: none; cursor: pointer; }
.btn-edit { background: rgba(56, 189, 248, 0.15); color: #7dd3fc; }
.btn-edit:hover { background: rgba(56, 189, 248, 0.25); }
.btn-danger { background: rgba(248, 113, 113, 0.15); color: #fca5a5; }
.btn-danger:hover { background: rgba(248, 113, 113, 0.25); }
.error-text { color: #f87171; font-size: 0.85rem; text-align: center; padding: 10px; margin-top: 12px; }
</style>
