<script setup>
    import { ref, computed, onMounted } from 'vue'
    import { useRouter } from 'vue-router'
    import { useApi } from '../composables/useApi'
    import { useAuth } from '../composables/useAuth'

    const router = useRouter()
    const { get, patch, post } = useApi()
    const { logout } = useAuth()

    const activeTab = ref('overview')
    const stats = ref({})
    const employers = ref([])
    const jobs = ref([])
    const candidates = ref([])
    const applications = ref([])
    const error = ref(null)
    const searchQuery = ref('')

    const filteredEmployers = computed(() => {
        if (!searchQuery.value) return employers.value
        const q = searchQuery.value.toLowerCase()
        return employers.value.filter(e =>
            (e.name && e.name.toLowerCase().includes(q)) ||
            (e.industry && e.industry.toLowerCase().includes(q))
        )
    })

    const filteredCandidates = computed(() => {
        if (!searchQuery.value) return candidates.value
        const q = searchQuery.value.toLowerCase()
        return candidates.value.filter(c =>
            (c.name && c.name.toLowerCase().includes(q)) ||
            (c.department && c.department.toLowerCase().includes(q))
        )
    })

    const filteredJobs = computed(() => {
        if (!searchQuery.value) return jobs.value
        const q = searchQuery.value.toLowerCase()
        return jobs.value.filter(j =>
            (j.title && j.title.toLowerCase().includes(q)) ||
            (j.employer && j.employer.toLowerCase().includes(q))
        )
    })

    const filteredApplications = computed(() => {
        if (!searchQuery.value) return applications.value
        const q = searchQuery.value.toLowerCase()
        return applications.value.filter(a =>
            (a.candidate_name && a.candidate_name.toLowerCase().includes(q)) ||
            (a.job_title && a.job_title.toLowerCase().includes(q)) ||
            (a.employer_name && a.employer_name.toLowerCase().includes(q))
        )
    })

    onMounted(async () => {
        await loadAll()
    })

    async function loadAll() {
        const s = await get('/admin/stats')
        if (s) {
            stats.value = {
                total_employers: s.employerData?.total || 0,
                pending_employers: (s.employerData?.total || 0) - (s.employerData?.active || 0) - (s.employerData?.blacklisted || 0),
                total_candidates: s.candidateData?.total || 0,
                total_jobs: s.jobData?.total || 0,
                total_applications: s.applicationData?.total || 0,
                total_placements: s.placementData?.total || 0
            }
        }
        const e = await get('/admin/employers')
        if (e) employers.value = e.employerData || []
        const j = await get('/admin/jobs')
        if (j) jobs.value = j.vacancyData || []
        const c = await get('/admin/candidates')
        if (c) candidates.value = c.candidateData || []
        const a = await get('/admin/applications')
        if (a) applications.value = a.enrollmentData || []
    }

    async function toggleApproval(employerId) {
        const res = await patch(`/admin/employers/${employerId}/approve`, { approval_status: 'cleared' })
        if (res) {
            const e = await get('/admin/employers')
            if (e) employers.value = e.employerData || []
        }
    }

    async function toggleSuspendEmployer(employerId, current) {
        const action = current ? 'unsuspend' : 'suspend'
        if (!confirm(`Are you sure you want to ${action} this employer?`)) return
        const res = await post(`/admin/employers/${employerId}/${current ? 'restore' : 'delete'}`, {})
        if (res) {
            const e = await get('/admin/employers')
            if (e) employers.value = e.employerData || []
        }
    }

    async function toggleSuspendCandidate(candidateId, current) {
        const action = current ? 'unsuspend' : 'suspend'
        if (!confirm(`Are you sure you want to ${action} this candidate?`)) return
        const res = await post(`/admin/candidates/${candidateId}/${current ? 'restore' : 'delete'}`, {})
        if (res) {
            const c = await get('/admin/candidates')
            if (c) candidates.value = c.candidateData || []
        }
    }

    async function deleteJob(jobId) {
        if (!confirm('Are you sure you want to delete this job listing?')) return
        const res = await post(`/admin/jobs/${jobId}/delete`, {})
        if (res) {
            const j = await get('/admin/jobs')
            if (j) jobs.value = j.vacancyData || []
        }
    }

    async function approveJob(jobId) {
        const res = await patch(`/admin/jobs/${jobId}/approve`, { status: 'active' })
        if (res) {
            const j = await get('/admin/jobs')
            if (j) jobs.value = j.vacancyData || []
        }
    }

    async function rejectJob(jobId) {
        if (!confirm('Reject this job listing?')) return
        const res = await post(`/admin/jobs/${jobId}/delete`, {})
        if (res) {
            const j = await get('/admin/jobs')
            if (j) jobs.value = j.vacancyData || []
        }
    }

    async function deleteApplication(appId) {
        if (!confirm('Are you sure you want to delete this application?')) return
        const res = await post(`/admin/applications/${appId}/delete`, {})
        if (res) {
            const a = await get('/admin/applications')
            if (a) applications.value = a.enrollmentData || []
        }
    }

    function setTab(tab) {
        activeTab.value = tab
        searchQuery.value = ''
    }

    function signOut() {
        logout()
    }
</script>

<template>
    <div class="dashboard-wrapper">
        <nav class="top-bar">
            <h2 class="brand">Placement Cell — Admin</h2>
            <div class="search-bar" v-if="activeTab !== 'overview'">
                <input v-model="searchQuery" class="search-input" type="text" placeholder="Search..." />
            </div>
            <div class="top-actions">
                <button class="btn btn-logout" @click="signOut">Logout</button>
            </div>
        </nav>

        <div class="dashboard-body">
            <div class="tabs">
                <button :class="['tab', { active: activeTab === 'overview' }]" @click="setTab('overview')">Overview</button>
                <button :class="['tab', { active: activeTab === 'employers' }]" @click="setTab('employers')">Employers</button>
                <button :class="['tab', { active: activeTab === 'jobs' }]" @click="setTab('jobs')">Jobs</button>
                <button :class="['tab', { active: activeTab === 'candidates' }]" @click="setTab('candidates')">Candidates</button>
                <button :class="['tab', { active: activeTab === 'applications' }]" @click="setTab('applications')">Applications</button>
            </div>

            <div v-if="activeTab === 'overview'">
                <h2 class="section-title">Overview</h2>
                <div class="stats-grid" v-if="stats.total_employers !== undefined">
                    <div class="stat-card"><span class="stat-value">{{ stats.total_employers }}</span><span class="stat-label">Employers</span></div>
                    <div class="stat-card"><span class="stat-value">{{ stats.pending_employers }}</span><span class="stat-label">Pending Approval</span></div>
                    <div class="stat-card"><span class="stat-value">{{ stats.total_candidates }}</span><span class="stat-label">Candidates</span></div>
                    <div class="stat-card"><span class="stat-value">{{ stats.total_jobs }}</span><span class="stat-label">Job Listings</span></div>
                </div>
                <div class="quick-links">
                    <button class="quick-link-card" @click="setTab('employers')">
                        <span class="ql-icon">&#x1f3e2;</span>
                        <span class="ql-label">Manage Employers</span>
                        <span class="ql-count">{{ employers.length }}</span>
                    </button>
                    <button class="quick-link-card" @click="setTab('jobs')">
                        <span class="ql-icon">&#x1f4bc;</span>
                        <span class="ql-label">Manage Jobs</span>
                        <span class="ql-count">{{ jobs.length }}</span>
                    </button>
                    <button class="quick-link-card" @click="setTab('candidates')">
                        <span class="ql-icon">&#x1f393;</span>
                        <span class="ql-label">Manage Candidates</span>
                        <span class="ql-count">{{ candidates.length }}</span>
                    </button>
                    <button class="quick-link-card" @click="setTab('applications')">
                        <span class="ql-icon">&#x1f4cb;</span>
                        <span class="ql-label">Manage Applications</span>
                        <span class="ql-count">{{ applications.length }}</span>
                    </button>
                </div>
            </div>

            <div v-if="activeTab === 'employers'">
                <h2 class="section-title">Employer Management</h2>
                <div class="table-container">
                    <table class="data-table">
                        <thead>
                            <tr><th>Name</th><th>Industry</th><th>Status</th><th>Actions</th></tr>
                        </thead>
                        <tbody>
                            <tr v-for="e in filteredEmployers" :key="e.id">
                                <td>{{ e.name }}</td>
                                <td>{{ e.industry || '—' }}</td>
                                <td>
                                    <span :class="e.isApproved === 'cleared' ? 'badge badge-approved' : 'badge badge-pending'">
                                        {{ e.isApproved === 'cleared' ? 'Approved' : 'Pending' }}
                                    </span>
                                </td>
                                <td class="actions-cell">
                                    <button class="btn btn-sm btn-approve" @click="toggleApproval(e.id)" v-if="e.isApproved !== 'cleared'">
                                        Approve
                                    </button>
                                    <button class="btn btn-sm btn-danger" @click="toggleSuspendEmployer(e.id, e.isSuspended)">
                                        {{ e.isSuspended ? 'Restore' : 'Blacklist' }}
                                    </button>
                                </td>
                            </tr>
                            <tr v-if="filteredEmployers.length === 0">
                                <td colspan="4" class="empty-row">No employers found.</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <div v-if="activeTab === 'jobs'">
                <h2 class="section-title">Job Listing Management</h2>
                <div class="table-container">
                    <table class="data-table">
                        <thead>
                            <tr><th>Title</th><th>Employer</th><th>Vacancies</th><th>Status</th><th>Deadline</th><th>Actions</th></tr>
                        </thead>
                        <tbody>
                            <tr v-for="j in filteredJobs" :key="j.id">
                                <td>{{ j.title }}</td>
                                <td>{{ j.employer || '—' }}</td>
                                <td>{{ j.vacancies || '—' }}</td>
                                <td>
                                    <span :class="'badge badge-status badge-' + (j.status || 'pending').toLowerCase()">
                                        {{ j.status || 'Pending' }}
                                    </span>
                                </td>
                                <td>{{ j.deadline ? new Date(j.deadline).toLocaleDateString() : '—' }}</td>
                                <td class="actions-cell">
                                    <button class="btn btn-sm btn-approve" @click="approveJob(j.id)" v-if="j.status === 'pending_review'">Approve</button>
                                    <button class="btn btn-sm btn-danger" @click="rejectJob(j.id)" v-if="j.status === 'pending_review'">Reject</button>
                                </td>
                            </tr>
                            <tr v-if="filteredJobs.length === 0">
                                <td colspan="6" class="empty-row">No jobs found.</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <div v-if="activeTab === 'candidates'">
                <h2 class="section-title">Candidate Management</h2>
                <div class="table-container">
                    <table class="data-table">
                        <thead>
                            <tr><th>Name</th><th>Department</th><th>GPA</th><th>Actions</th></tr>
                        </thead>
                        <tbody>
                            <tr v-for="c in filteredCandidates" :key="c.id">
                                <td>{{ c.name }}</td>
                                <td>{{ c.department || '—' }}</td>
                                <td>{{ c.gpa || '—' }}</td>
                                <td class="actions-cell">
                                    <button class="btn btn-sm btn-danger" @click="toggleSuspendCandidate(c.id, c.isSuspended)">
                                        {{ c.isSuspended ? 'Restore' : 'Blacklist' }}
                                    </button>
                                </td>
                            </tr>
                            <tr v-if="filteredCandidates.length === 0">
                                <td colspan="4" class="empty-row">No candidates found.</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <div v-if="activeTab === 'applications'">
                <h2 class="section-title">Application Management</h2>
                <div class="table-container">
                    <table class="data-table">
                        <thead>
                            <tr><th>Candidate</th><th>Job Title</th><th>Employer</th><th>Status</th><th>Applied</th><th>Actions</th></tr>
                        </thead>
                        <tbody>
                            <tr v-for="a in filteredApplications" :key="a.id">
                                <td>{{ a.candidate_name }}</td>
                                <td>{{ a.job_title }}</td>
                                <td>{{ a.employer_name || '—' }}</td>
                                <td>
                                    <span :class="'badge badge-status badge-' + (a.status || 'pending').toLowerCase()">
                                        {{ a.status || 'Pending' }}
                                    </span>
                                </td>
                                <td>{{ a.submitted_at ? new Date(a.submitted_at).toLocaleDateString() : '—' }}</td>
                                <td class="actions-cell">
                                    <button class="btn btn-sm btn-danger" @click="deleteApplication(a.id)">Delete</button>
                                </td>
                            </tr>
                            <tr v-if="filteredApplications.length === 0">
                                <td colspan="6" class="empty-row">No applications found.</td>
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
.top-bar { display: flex; justify-content: space-between; align-items: center; padding: 16px 32px; background: rgba(30, 41, 59, 0.8); backdrop-filter: blur(8px); border-bottom: 1px solid rgba(255, 255, 255, 0.06); flex-wrap: wrap; gap: 8px; }
.brand { font-size: 1.3rem; font-weight: 700; color: #ffffff; }
.search-bar { flex: 1; max-width: 320px; margin: 0 16px; }
.search-input { width: 100%; padding: 8px 14px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.1); background: rgba(255,255,255,0.05); color: #e2e8f0; font-size: 0.85rem; outline: none; }
.search-input:focus { border-color: #38bdf8; }
.search-input::placeholder { color: #64748b; }
.top-actions { display: flex; gap: 12px; }
.btn-logout { background: rgba(248, 113, 113, 0.15); color: #fca5a5; border: 1px solid rgba(248, 113, 113, 0.2); padding: 8px 20px; border-radius: 8px; font-weight: 600; font-size: 0.85rem; cursor: pointer; transition: all 0.2s; }
.btn-logout:hover { background: rgba(248, 113, 113, 0.25); color: #f87171; }
.dashboard-body { max-width: 1200px; margin: 0 auto; padding: 32px; }
.tabs { display: flex; gap: 4px; margin-bottom: 28px; background: rgba(30, 41, 59, 0.4); border-radius: 12px; padding: 4px; }
.tab { flex: 1; padding: 10px 16px; border: none; border-radius: 8px; background: transparent; color: #94a3b8; font-weight: 600; font-size: 0.85rem; cursor: pointer; transition: all 0.2s; }
.tab:hover { color: #e2e8f0; background: rgba(255,255,255,0.05); }
.tab.active { background: #38bdf8; color: #0f172a; }
.section-title { font-size: 1.5rem; font-weight: 700; margin-bottom: 20px; color: #ffffff; }
.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; margin-bottom: 32px; }
.stat-card { background: rgba(30, 41, 59, 0.6); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; padding: 20px; display: flex; flex-direction: column; }
.stat-value { font-size: 2rem; font-weight: 700; color: #38bdf8; }
.stat-label { font-size: 0.8rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.5px; margin-top: 4px; }
.quick-links { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
.quick-link-card { background: rgba(30, 41, 59, 0.6); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; padding: 24px; display: flex; flex-direction: column; align-items: center; gap: 8px; cursor: pointer; transition: all 0.2s; color: #e2e8f0; }
.quick-link-card:hover { background: rgba(30, 41, 59, 0.9); border-color: #38bdf8; transform: translateY(-2px); }
.ql-icon { font-size: 2rem; }
.ql-label { font-size: 1rem; font-weight: 600; }
.ql-count { font-size: 1.5rem; font-weight: 700; color: #38bdf8; }
.table-container { overflow-x: auto; border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { background: rgba(30, 41, 59, 0.4); padding: 12px 16px; text-align: left; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px; color: #94a3b8; font-weight: 600; }
.data-table td { padding: 12px 16px; border-top: 1px solid rgba(255, 255, 255, 0.04); font-size: 0.9rem; }
.data-table tr:hover td { background: rgba(255, 255, 255, 0.02); }
.empty-row { text-align: center; color: #64748b; padding: 32px 16px !important; }
.actions-cell { display: flex; gap: 8px; flex-wrap: wrap; }
.btn-sm { padding: 6px 12px; font-size: 0.75rem; border-radius: 6px; font-weight: 600; border: none; cursor: pointer; transition: all 0.2s; }
.btn-approve { background: rgba(52, 211, 153, 0.15); color: #6ee7b7; }
.btn-approve:hover { background: rgba(52, 211, 153, 0.25); }
.btn-danger { background: rgba(248, 113, 113, 0.15); color: #fca5a5; }
.btn-danger:hover { background: rgba(248, 113, 113, 0.25); }
.badge { font-size: 0.75rem; font-weight: 600; padding: 4px 10px; border-radius: 20px; display: inline-block; }
.badge-approved { background: rgba(52, 211, 153, 0.15); color: #6ee7b7; }
.badge-pending { background: rgba(251, 191, 36, 0.15); color: #fcd34d; }
.badge-status { font-size: 0.75rem; font-weight: 600; padding: 4px 10px; border-radius: 20px; }
.badge-approved, .badge-accepted { background: rgba(52, 211, 153, 0.15); color: #6ee7b7; }
.badge-pending { background: rgba(251, 191, 36, 0.15); color: #fcd34d; }
.badge-rejected, .badge-declined { background: rgba(248, 113, 113, 0.15); color: #fca5a5; }
.error-text { color: #f87171; font-size: 0.85rem; text-align: center; padding: 10px; margin-top: 20px; }
</style>
