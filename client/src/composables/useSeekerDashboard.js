import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useApi } from './useApi'
import { useAuth } from './useAuth'

const STATUS = Object.freeze({
    APPLIED: 'registered',
    SHORTLISTED: 'shortlisted',
    INTERVIEW_SCHEDULED: 'interview_set',
    REJECTED: 'refused',
    OFFER_RELEASED: 'offer_issued',
    OFFER_ACCEPTED: 'offer_accepted',
    OFFER_REJECTED: 'offer_declined'
})

function formatLocalDate(raw) {
    if (!raw) return ''
    return new Date(raw).toLocaleDateString('en-GB', {
        day: '2-digit', month: 'short', year: 'numeric'
    })
}

export function useSeekerDashboard() {
    const router = useRouter()
    const { error, successMsg, loading, get, post, patch, getBlob, autoDismiss } = useApi()
    const { logout } = useAuth()

    const profile = ref(null)
    const jobs = ref(null)
    const enrollments = ref(null)
    const isEditingProfile = ref(false)
    const editForm = ref({})
    const resumeFile = ref(null)
    const jobSearch = ref('')
    const appSearch = ref('')
    const exportingCSV = ref(false)

    async function loadProfile() {
        const data = await get('/candidate/profile')
        if (data) profile.value = data
    }

    async function loadJobs() {
        const data = await get('/candidate/jobs', d => d.vacancyData || [])
        if (data) jobs.value = data
    }

    async function loadEnrollments() {
        const data = await get('/candidate/enrollments', d => d.enrollmentData || [])
        if (data) enrollments.value = data
    }

    function startEditProfile() {
        editForm.value = {
            skills: profile.value.skills || '',
            gpa: profile.value.gpa || ''
        }
        resumeFile.value = null
        isEditingProfile.value = true
    }

    function cancelEditProfile() {
        isEditingProfile.value = false
        editForm.value = {}
        resumeFile.value = null
    }

    function onResumeFileChange(event) {
        resumeFile.value = event.target.files[0] || null
    }

    async function saveProfile() {
        const formData = new FormData()
        if (editForm.value.skills) formData.append('skills', editForm.value.skills)
        if (editForm.value.gpa) formData.append('gpa', editForm.value.gpa)
        if (resumeFile.value) formData.append('resume', resumeFile.value)
        const result = await patch('/candidate/profile', formData)
        if (result) {
            isEditingProfile.value = false
            resumeFile.value = null
            await loadProfile()
            autoDismiss()
        }
    }

    async function downloadResume() {
        const blob = await getBlob('/candidate/resume')
        if (blob) {
            const url = window.URL.createObjectURL(new Blob([blob], { type: 'application/pdf' }))
            const link = document.createElement('a')
            link.href = url
            link.setAttribute('download', 'resume.pdf')
            document.body.appendChild(link)
            link.click()
            link.remove()
            window.URL.revokeObjectURL(url)
        }
    }

    async function respondToOffer(enrollmentId, decision) {
        const result = await patch(`/candidate/application/${enrollmentId}`, { status: decision })
        if (result) {
            await loadEnrollments()
            await loadProfile()
            autoDismiss()
        }
    }

    async function exportCSV() {
        exportingCSV.value = true
        const result = await post('/candidate/export/csv')
        if (result) {
            setTimeout(() => { exportingCSV.value = false }, 10000)
        } else {
            exportingCSV.value = false
        }
    }

    const filteredJobs = computed(() => {
        if (!jobs.value) return []
        if (!jobSearch.value) return jobs.value
        const q = jobSearch.value.toLowerCase()
        return jobs.value.filter(j =>
            j.title.toLowerCase().includes(q) ||
            j.employer.toLowerCase().includes(q) ||
            j.required_skills.toLowerCase().includes(q)
        ) || []
    })

    const filteredEnrollments = computed(() => {
        if (!enrollments.value) return []
        if (!appSearch.value) return enrollments.value
        return enrollments.value.filter(a =>
            a.job_title.toLowerCase().includes(appSearch.value.toLowerCase())
        ) || []
    })

    const appliedEnrollments = computed(() =>
        filteredEnrollments.value?.filter(a => a.status === STATUS.APPLIED) || []
    )

    const shortlistedEnrollments = computed(() =>
        filteredEnrollments.value?.filter(a => a.status === STATUS.SHORTLISTED) || []
    )

    const interviewEnrollments = computed(() =>
        filteredEnrollments.value?.filter(a => a.status === STATUS.INTERVIEW_SCHEDULED) || []
    )

    const rejectedEnrollments = computed(() =>
        filteredEnrollments.value?.filter(a =>
            a.status === STATUS.REJECTED || a.status === STATUS.OFFER_REJECTED
        ) || []
    )

    const offerEnrollments = computed(() =>
        filteredEnrollments.value?.filter(a =>
            a.status === STATUS.OFFER_RELEASED || a.status === STATUS.OFFER_ACCEPTED
        ) || []
    )

    onMounted(async () => {
        await loadProfile()
        loadJobs()
        loadEnrollments()
    })

    return {
        error, successMsg, loading, logout, router, profile, jobs, enrollments,
        isEditingProfile, editForm, resumeFile, jobSearch, appSearch, exportingCSV,
        loadProfile, loadJobs, loadEnrollments,
        startEditProfile, cancelEditProfile, onResumeFileChange, saveProfile,
        downloadResume, exportCSV, respondToOffer,
        filteredJobs, filteredEnrollments, appliedEnrollments, shortlistedEnrollments,
        interviewEnrollments, rejectedEnrollments, offerEnrollments,
        formatLocalDate, STATUS
    }
}
