<script setup>
    import { ref, onMounted, computed } from 'vue'
    import { useRoute, useRouter } from 'vue-router'
    import { useApi } from '../composables/useApi'
    import { useAuth } from '../composables/useAuth'

    // import { watch } from 'vue'

    const route = useRoute()
    const router = useRouter()
    const { get, post, patch } = useApi()
    const { logout } = useAuth()

    const oppId = computed(() => route.params.id ? parseInt(route.params.id) : null)

    const oppDetail = ref(null)
    const postingsList = ref([])
    const showEditPanel = ref(false)
    const editTargetId = ref(null)
    const editFields = ref({
        title: '', description: '', deadline: '', vacancies: 1,
        required_skills: '', min_gpa: 0,
        eligible_branches: '', eligible_graduation_years: ''
    })
    const formErr = ref(null)

    function _fmtDt(d) {
        if (!d) return '\u2014'
        try {
            return new Date(d).toLocaleDateString('en-GB', {
                day: '2-digit', month: 'short', year: 'numeric'
            })
        } catch (_) { return d }
    }

    onMounted(async () => {
        if (oppId.value) {
            const res = await get(`/employer/jobs/${oppId.value}`)
            if (res) oppDetail.value = res
        } else {
            const res = await get('/employer/jobs', d => d.jobs || [])
            if (res) postingsList.value = res
        }
    })

    function prepEditForm(src) {
        editTargetId.value = src.id
        editFields.value = {
            title: src.title, description: src.description || '',
            deadline: src.deadline || '', vacancies: src.vacancies || 1,
            required_skills: src.required_skills || '', min_gpa: src.min_gpa || 0,
            eligible_branches: src.eligible_branches || '',
            eligible_graduation_years: src.eligible_graduation_years || ''
        }
        showEditPanel.value = true
        formErr.value = null
    }

    function openCreateForm() {
        editTargetId.value = null
        editFields.value = {
            title: '', description: '', deadline: '', vacancies: 1,
            required_skills: '', min_gpa: 0,
            eligible_branches: '', eligible_graduation_years: ''
        }
        showEditPanel.value = true
        formErr.value = null
    }

    async function savePosting() {
        formErr.value = null
        const payload = {
            ...editFields.value,
            vacancies: parseInt(editFields.value.vacancies) || 1
        }

        let res
        if (editTargetId.value) {
            res = await patch(`/employer/jobs/${editTargetId.value}`, payload)
        } else {
            res = await post('/employer/jobs', payload)
        }

        if (res) {
            showEditPanel.value = false
            if (oppId.value && editTargetId.value === oppId.value) {
                const fresh = await get(`/employer/jobs/${oppId.value}`)
                if (fresh) oppDetail.value = fresh
            } else if (!oppId.value) {
                const fresh = await get('/employer/jobs', d => d.jobs || [])
                if (fresh) postingsList.value = fresh
            }
        }
    }

    async function deletePosting(idToDel) {
        if (!confirm('Delete this job listing permanently?')) return
        const res = await post(`/employer/jobs/${idToDel}/delete`, {})
        if (res) {
            if (oppId.value) {
                router.push({ name: 'company-home' })
            } else {
                const fresh = await get('/employer/jobs', d => d.jobs || [])
                if (fresh) postingsList.value = fresh
            }
        }
    }

    function signOut() {
        logout()
        router.push({ name: 'home' })
    }

    function goBack() {
        router.push({ name: 'company-home' })
    }

    function isExpired(d) {
        if (!d) return false
        return new Date(d) < new Date()
    }
</script>

<template>
    <div class="dashboard-wrapper">
        <nav class="top-bar">
            <h2 class="brand">Employer — {{ oppId ? 'Job Details' : 'Job Listings' }}</h2>
            <div class="top-actions">
                <button class="btn btn-nav" @click="goBack">Dashboard</button>
                <button class="btn btn-logout" @click="signOut">Logout</button>
            </div>
        </nav>
        <div class="dashboard-body">

            <template v-if="oppId && oppDetail">
                <div class="header-row">
                    <h2 class="section-title">{{ oppDetail.title }}</h2>
                    <div class="actions-row">
                        <button class="btn btn-edit" @click="prepEditForm(oppDetail)">Edit</button>
                        <button class="btn btn-danger" @click="deletePosting(oppDetail.id)">Delete</button>
                    </div>
                </div>

                <div class="detail-grid">
                    <div class="detail-card">
                        <span class="detail-label">Status</span>
                        <span class="detail-value">{{ oppDetail.status || '—' }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Deadline</span>
                        <span class="detail-value">{{ _fmtDt(oppDetail.deadline) }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Vacancies</span>
                        <span class="detail-value">{{ oppDetail.vacancies }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Min GPA</span>
                        <span class="detail-value">{{ oppDetail.min_gpa }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Eligible Departments</span>
                        <span class="detail-value">{{ oppDetail.eligible_branches || '—' }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Skills Required</span>
                        <span class="detail-value">{{ oppDetail.required_skills || '—' }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Eligible Graduation Years</span>
                        <span class="detail-value">{{ oppDetail.eligible_graduation_years || '—' }}</span>
                    </div>
                    <div class="detail-card">
                        <span class="detail-label">Created At</span>
                        <span class="detail-value">{{ _fmtDt(oppDetail.created_at) }}</span>
                    </div>
                    <div class="detail-card full-width-card">
                        <span class="detail-label">Description</span>
                        <p class="detail-text">{{ oppDetail.description || 'No description' }}</p>
                    </div>
                </div>

                <div v-if="oppDetail.enrollments && oppDetail.enrollments.length" class="table-container">
                    <h3 class="subsection-title">Applications ({{ oppDetail.enrollments.length }})</h3>
                    <table class="data-table">
                        <thead>
                            <tr><th>Candidate</th><th>GPA</th><th>Submitted</th><th>Status</th></tr>
                        </thead>
                        <tbody>
                            <tr v-for="enr in oppDetail.enrollments" :key="enr.id">
                                <td>{{ enr.candidate_name }}</td>
                                <td>{{ enr.gpa }}</td>
                                <td>{{ _fmtDt(enr.submitted_at) }}</td>
                                <td>{{ enr.status }}</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </template>

            <template v-else-if="!oppId">
                <div class="header-row">
                    <h2 class="section-title">All Job Listings</h2>
                    <button class="btn btn-primary" @click="openCreateForm">+ Create Job</button>
                </div>

                <div class="table-container">
                    <table class="data-table">
                        <thead>
                            <tr><th>Title</th><th>Deadline</th><th>Vacancies</th><th>Status</th><th>Actions</th></tr>
                        </thead>
                        <tbody>
                            <tr v-for="p in postingsList" :key="p.id">
                                <td>{{ p.title }}</td>
                                <td>{{ _fmtDt(p.deadline) }}</td>
                                <td>{{ p.vacancies || '—' }}</td>
                                <td>{{ p.status || '—' }}</td>
                                <td class="actions-cell">
                                    <button class="btn btn-sm btn-edit" @click="prepEditForm(p)">Edit</button>
                                    <button class="btn btn-sm btn-danger" @click="deletePosting(p.id)">Delete</button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </template>

            <div v-if="oppId && !oppDetail && !formErr" class="loading-state">Loading job details...</div>
            <div v-if="oppId && formErr" class="error-text">{{ formErr }}</div>

            <div v-if="showEditPanel" class="form-card">
                <h3>{{ editTargetId ? 'Edit Job' : 'Create Job' }}</h3>
                <form @submit.prevent="savePosting" class="grid-form">
                    <div class="form-field">
                        <label class="form-label">Job Title</label>
                        <input v-model="editFields.title" type="text" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Deadline</label>
                        <input v-model="editFields.deadline" type="datetime-local" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Vacancies</label>
                        <input v-model.number="editFields.vacancies" type="number" min="1" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Min GPA</label>
                        <input v-model.number="editFields.min_gpa" type="number" step="0.1" min="0" max="10" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Eligible Departments</label>
                        <input v-model="editFields.eligible_branches" type="text" class="form-input" placeholder="CSE,IT,AIML" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Skills Required</label>
                        <input v-model="editFields.required_skills" type="text" class="form-input" placeholder="Python,JavaScript,SQL" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Eligible Graduation Years</label>
                        <input v-model="editFields.eligible_graduation_years" type="text" class="form-input" placeholder="2025,2026" required/>
                    </div>
                    <div class="form-field full-width">
                        <label class="form-label">Description</label>
                        <textarea v-model="editFields.description" class="form-input" rows="4" required></textarea>
                    </div>
                    <div class="form-actions full-width">
                        <button type="submit" class="btn btn-save">{{ editTargetId ? 'Update' : 'Create' }}</button>
                        <button type="button" class="btn btn-cancel" @click="showEditPanel = false">Cancel</button>
                    </div>
                </form>
                <p v-if="formErr" class="error-text">{{ formErr }}</p>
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
