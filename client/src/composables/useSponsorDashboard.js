import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useApi } from './useApi'
import { useAuth } from './useAuth'

const JOB_STATE = Object.freeze({
    OPEN: 'active', CLOSED: 'frozen', PENDING: 'pending_review', REJECTED: 'declined'
})

function formatLocalDate(raw) {
    if (!raw) return ''
    return new Date(raw).toLocaleDateString('en-GB', {
        day: '2-digit', month: 'short', year: 'numeric'
    })
}

export function useSponsorDashboard() {
    const router = useRouter()
    const { error, successMsg, loading, get, post, patch, autoDismiss } = useApi()
    const { logout } = useAuth()

    const profile = ref(null)
    const stats = ref(null)
    const enrollments = ref(null)
    const hirings = ref(null)
    const isEditingProfile = ref(false)
    const editForm = ref({})
    const jobSearch = ref('')
    const showCreateJob = ref(false)
    const newJob = ref({
        title: '', description: '', deadline: '', vacancies: 1,
        required_skills: '', min_gpa: 0,
        eligible_branches: '', eligible_graduation_years: ''
    })
    const appSearch = ref('')
    const jobToClose = ref(null)
    const exportingCSV = ref(false)
    const exportingMonthlyReport = ref(false)
    const hiringSearch = ref('')

    async function loadProfile() {
        const data = await get('/employer/profile')
        if (data) profile.value = data
    }

    async function loadStats() {
        const data = await get('/employer/stats')
        if (data) stats.value = data
    }

    async function loadEnrollments() {
        const data = await get('/employer/enrollments', d => d.enrollmentData || [])
        if (data) enrollments.value = data
    }

    async function loadHirings() {
        const data = await get('/employer/placements', d => d.hiringData || [])
        if (data) hirings.value = data
    }

    function startEditProfile() {
        editForm.value = {
            name: profile.value.name,
            contact_email: profile.value.contact_email,
            about: profile.value.about,
            industry: profile.value.industry,
            location: profile.value.location,
            website_link: profile.value.website_link || ''
        }
        isEditingProfile.value = true
    }

    function cancelEditProfile() {
        isEditingProfile.value = false
        editForm.value = {}
    }

    async function saveProfile() {
        const result = await patch('/employer/profile', editForm.value)
        if (result) {
            isEditingProfile.value = false
            await loadProfile()
            autoDismiss()
        }
    }

    const filteredOpenJobs = computed(() => {
        const jobs = profile.value?.jobs?.filter(j => j.status === JOB_STATE.OPEN) || []
        if (!jobSearch.value) return jobs
        return jobs.filter(j => j.title.toLowerCase().includes(jobSearch.value.toLowerCase()))
    })

    const filteredClosedJobs = computed(() => {
        const jobs = profile.value?.jobs?.filter(j => j.status === JOB_STATE.CLOSED) || []
        if (!jobSearch.value) return jobs
        return jobs.filter(j => j.title.toLowerCase().includes(jobSearch.value.toLowerCase()))
    })

    const pendingJobs = computed(() =>
        profile.value?.jobs?.filter(j => j.status === JOB_STATE.PENDING) || []
    )

    const rejectedJobs = computed(() =>
        profile.value?.jobs?.filter(j => j.status === JOB_STATE.REJECTED) || []
    )

    function confirmCloseJob(job) {
        jobToClose.value = job
    }

    async function closeJob() {
        if (!jobToClose.value) return
        const result = await patch(`/employer/job/${jobToClose.value.id}`, { approval_status: 'frozen' })
        if (result) {
            jobToClose.value = null
            await loadProfile()
            await loadEnrollments()
            autoDismiss()
        } else {
            jobToClose.value = null
        }
    }

    async function createJob() {
        const result = await post('/employer/job', newJob.value)
        if (result) {
            showCreateJob.value = false
            newJob.value = {
                title: '', description: '', deadline: '', vacancies: 1,
                required_skills: '', min_gpa: 0,
                eligible_branches: '', eligible_graduation_years: ''
            }
            await loadProfile()
            await loadStats()
            autoDismiss()
        }
    }

    async function exportCSV() {
        exportingCSV.value = true
        const result = await post('/employer/export/csv')
        if (result) {
            setTimeout(() => { exportingCSV.value = false }, 10000)
        } else {
            exportingCSV.value = false
        }
    }

    async function monthlyReport() {
        exportingMonthlyReport.value = true
        const result = await post('/employer/report')
        if (result) {
            setTimeout(() => { exportingMonthlyReport.value = false }, 10000)
        } else {
            exportingMonthlyReport.value = false
        }
    }

    const filteredEnrollments = computed(() => {
        if (!enrollments.value) return []
        if (!appSearch.value) return enrollments.value
        const q = appSearch.value.toLowerCase()
        return enrollments.value.filter(a =>
            (a.job_title || '').toLowerCase().includes(q) ||
            (a.candidate_name || '').toLowerCase().includes(q)
        )
    })

    const filteredHirings = computed(() => {
        if (!hirings.value) return []
        if (!hiringSearch.value) return hirings.value
        const q = hiringSearch.value.toLowerCase()
        return hirings.value.filter(h =>
            (h.candidate_name || '').toLowerCase().includes(q) ||
            (h.job_title || '').toLowerCase().includes(q)
        )
    })

    onMounted(async () => {
        await loadProfile()
        loadStats()
        loadEnrollments()
        loadHirings()
    })

    return {
        error, successMsg, loading, logout, router, profile, stats, enrollments, hirings,
        isEditingProfile, editForm, jobSearch, showCreateJob, newJob, appSearch,
        jobToClose, exportingCSV, exportingMonthlyReport,
        loadProfile, loadStats, loadEnrollments, loadHirings,
        startEditProfile, cancelEditProfile, saveProfile,
        confirmCloseJob, closeJob, createJob,
        exportCSV, monthlyReport,
        filteredOpenJobs, filteredClosedJobs, pendingJobs, rejectedJobs,
        filteredEnrollments, filteredHirings, hiringSearch,
        formatLocalDate, JOB_STATE
    }
}
