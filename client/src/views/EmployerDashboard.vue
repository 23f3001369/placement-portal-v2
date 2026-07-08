<script setup>
import { useSponsorDashboard } from '../composables/useSponsorDashboard'

const {
    error, successMsg, loading, logout, router,
    profile, stats, enrollments, hirings,
    isEditingProfile, editForm, jobSearch, showCreateJob, newJob, appSearch,
    jobToClose, exportingCSV, exportingMonthlyReport,
    startEditProfile, cancelEditProfile, saveProfile,
    confirmCloseJob, closeJob, createJob,
    exportCSV, monthlyReport,
    filteredOpenJobs, filteredClosedJobs, pendingJobs, rejectedJobs,
    filteredEnrollments,
    formatLocalDate, JOB_STATE
} = useSponsorDashboard()
</script>

<template>
    <div class="container py-4">
        <div class="text-center">
            <h1>Employer Dashboard</h1>
        </div>

        <div v-if="error" class="alert alert-danger">
            {{ error }}
            <button class="btn btn-danger" @click="logout">Try login again</button>
        </div>

        <div v-if="successMsg" class="alert alert-success">{{ successMsg }}</div>

        <div v-if="profile">
            <p class="text-muted text-center">Welcome, {{ profile.name }}</p>
            <div class="text-end">
                <button class="btn btn-danger" @click="logout">Logout</button>
            </div>

            <div v-if="stats">
                <h3>Overview Statistics</h3>
                <div class="row text-center mt-3">
                    <div class="col"><h5>Total Jobs</h5><p>{{ stats.total_jobs }}</p></div>
                    <div class="col"><h5>Enrollments</h5><p>{{ stats.total_applications }}</p></div>
                    <div class="col"><h5>Shortlisted</h5><p>{{ stats.shortlisted_count }}</p></div>
                    <div class="col"><h5>Hirings</h5><p>{{ stats.placements_count }}</p></div>
                </div>
            </div>

            <h3 class="mt-5">Employer Profile</h3>
            <div v-if="!isEditingProfile">
                <div class="row mt-3">
                    <div class="col-6">
                        <p><strong>Name:</strong> {{ profile.name }}</p>
                        <p><strong>HR Email:</strong> {{ profile.contact_email }}</p>
                        <p><strong>Industry:</strong> {{ profile.industry }}</p>
                    </div>
                    <div class="col-6">
                        <p><strong>Location:</strong> {{ profile.location || 'N/A' }}</p>
                        <p><strong>Website:</strong> {{ profile.website_link || 'N/A' }}</p>
                        <p><strong>Status:</strong> {{ profile.is_suspended ? 'Suspensioned' : 'Active' }}</p>
                    </div>
                </div>
                <p><strong>Description:</strong> {{ profile.about }}</p>
                <button v-if="!profile.is_suspended" @click="startEditProfile" class="btn btn-primary">Edit Profile</button>
            </div>
            <div v-else class="mt-3">
                <div class="row">
                    <div class="col-6 mb-2">
                        <label>HR Email</label>
                        <input v-model="editForm.contact_email" type="email" class="form-control">
                    </div>
                    <div class="col-6 mb-2">
                        <label>Industry</label>
                        <input v-model="editForm.industry" type="text" class="form-control">
                    </div>
                    <div class="col-6 mb-2">
                        <label>Location</label>
                        <input v-model="editForm.location" type="text" class="form-control">
                    </div>
                    <div class="col-6 mb-2">
                        <label>Website</label>
                        <input v-model="editForm.website_link" type="text" class="form-control">
                    </div>
                    <div class="col-12 mb-2">
                        <label>Description</label>
                        <textarea v-model="editForm.about" class="form-control" rows="3"></textarea>
                    </div>
                </div>
                <button @click="saveProfile" class="btn btn-success">Save</button>
                <button @click="cancelEditProfile" class="btn btn-secondary">Cancel</button>
            </div>

            <div class="mt-3">
                <button @click="exportCSV" :disabled="exportingCSV" class="btn btn-primary">Export applicants data</button>
                <button @click="monthlyReport" :disabled="exportingMonthlyReport" class="btn btn-primary mx-3">Generate last month report</button>
            </div>

            <h3 class="mt-5">Jobs Management</h3>
            <div v-if="profile.is_suspended" class="alert alert-danger mb-3">
                Your account is suspensioned. You cant create jobs.
            </div>
            <button v-if="!profile.is_suspended" @click="showCreateJob = !showCreateJob" class="btn btn-primary mb-3">
                {{ showCreateJob ? 'Cancel' : ' + Create Job' }}
            </button>

            <div v-if="showCreateJob" class="mb-4">
                <h4>Create New Job</h4>
                <div class="row mb-2">
                    <div class="col-6 mb-2">
                        <label>Title</label>
                        <input v-model="newJob.title" type="text" class="form-control" required>
                    </div>
                    <div class="col-6 mb-2">
                        <label>Deadline</label>
                        <input v-model="newJob.deadline" type="datetime-local" class="form-control" required>
                    </div>
                    <div class="col-4 mb-2">
                        <label>Vacancies</label>
                        <input v-model.number="newJob.vacancies" type="number" min="1" class="form-control" required>
                    </div>
                    <div class="col-4 mb-2">
                        <label>Min GPA</label>
                        <input v-model.number="newJob.min_gpa" type="number" step="0.1" min="0" max="10" class="form-control" required>
                    </div>
                    <div class="col-4 mb-2">
                        <label>Eligible Departments</label>
                        <input v-model="newJob.eligible_branches" type="text" class="form-control" placeholder="CSE,IT,AIML" required>
                    </div>
                    <div class="col-6 mb-2">
                        <label>Skills Required</label>
                        <input v-model="newJob.required_skills" type="text" class="form-control" placeholder="Python,JavaScript,SQL" required>
                    </div>
                    <div class="col-6 mb-2">
                        <label>Eligible Graduation Years</label>
                        <input v-model="newJob.eligible_graduation_years" type="text" class="form-control" placeholder="2025,2026" required>
                    </div>
                    <div class="col-12 mb-2">
                        <label>Description</label>
                        <textarea v-model="newJob.description" class="form-control" rows="3" required></textarea>
                    </div>
                </div>
                <button @click="createJob" class="btn btn-success">Submit Job</button>
            </div>

            <h4 class="mt-3">Pending Approval: {{ pendingJobs.length }}</h4>
            <div v-if="pendingJobs.length > 0">
                <table class="table text-center">
                    <thead><tr><th>Id</th><th>Title</th><th>Vacancies</th><th>Status</th><th>Details</th></tr></thead>
                    <tbody>
                        <tr v-for="job in pendingJobs">
                            <td>{{ job.id }}</td><td>{{ job.title }}</td><td>{{ job.vacancies }}</td><td>Pending</td>
                            <td><button @click="router.push({name: 'sponsor-opportunity', params: {id: job.id}})" class="btn btn-primary">View</button></td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <h4 class="mt-3">Rejected Jobs: {{ rejectedJobs.length }}</h4>
            <div v-if="rejectedJobs.length > 0">
                <table class="table text-center">
                    <thead><tr><th>Id</th><th>Title</th><th>Status</th></tr></thead>
                    <tbody>
                        <tr v-for="job in rejectedJobs">
                            <td>{{ job.id }}</td><td>{{ job.title }}</td><td>Rejected</td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <div><input v-model="jobSearch" type="text" class="form-control" placeholder="Search jobs by title.."></div>

            <h4 class="mt-3">Open Jobs: {{ filteredOpenJobs.length }}</h4>
            <div v-if="filteredOpenJobs.length > 0">
                <table class="table text-center">
                    <thead><tr><th>Id</th><th>Title</th><th>Deadline</th><th>Vacancies</th><th>Details</th><th>Action</th></tr></thead>
                    <tbody>
                        <tr v-for="job in filteredOpenJobs">
                            <td>{{ job.id }}</td><td>{{ job.title }}</td><td>{{ formatLocalDate(job.deadline) }}</td><td>{{ job.vacancies }}</td>
                            <td><button @click="router.push({name: 'sponsor-opportunity', params: {id: job.id}})" class="btn btn-primary">View</button></td>
                            <td><button @click="confirmCloseJob(job)" class="btn btn-danger">Close</button></td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <h4 class="mt-3">Closed Jobs: {{ filteredClosedJobs.length }}</h4>
            <div v-if="filteredClosedJobs.length > 0">
                <table class="table text-center">
                    <thead><tr><th>Id</th><th>Title</th><th>Deadline</th><th>Vacancies</th><th>Details</th></tr></thead>
                    <tbody>
                        <tr v-for="job in filteredClosedJobs">
                            <td>{{ job.id }}</td><td>{{ job.title }}</td><td>{{ formatLocalDate(job.deadline) }}</td><td>{{ job.vacancies }}</td>
                            <td><button @click="router.push({name: 'sponsor-opportunity', params: {id: job.id}})" class="btn btn-primary">View</button></td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <h3 class="mt-5">Enrollments Management</h3>
            <div><input v-model="appSearch" type="text" class="form-control" placeholder="Search by job title.."></div>

            <h4 class="mt-3">Enrollments: {{ filteredEnrollments.length }}</h4>
            <div v-if="filteredEnrollments.length > 0">
                <table class="table text-center">
                    <thead><tr><th>Id</th><th>Candidate</th><th>Job Title</th><th>Status</th><th>Applied</th><th>Details</th></tr></thead>
                    <tbody>
                        <tr v-for="app in filteredEnrollments">
                            <td>{{ app.id }}</td><td>{{ app.candidate_name }}</td><td>{{ app.job_title }}</td>
                            <td>{{ app.status }}</td><td>{{ formatLocalDate(app.submitted_at) }}</td>
                            <td><button @click="router.push({name: 'sponsor-request', params: {id: app.id}})" class="btn btn-primary">View</button></td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <h3 class="mt-5">Hirings</h3>
            <h4 class="mt-3">Hirings: {{ hirings?.length || 0 }}</h4>
            <div v-if="hirings?.length > 0">
                <table class="table text-center">
                    <thead><tr><th>Id</th><th>Candidate</th><th>Job Title</th><th>Salary</th><th>Placed On</th><th>Details</th></tr></thead>
                    <tbody>
                        <tr v-for="hiring in hirings">
                            <td>{{ hiring.id }}</td><td>{{ hiring.candidate_name }}</td><td>{{ hiring.job_title }}</td>
                            <td>{{ hiring.salary?.toLocaleString() || 'N/A' }}</td><td>{{ formatLocalDate(hiring.hired_at) }}</td>
                            <td><button @click="router.push({name: 'sponsor-placement', params: {id: hiring.id}})" class="btn btn-primary">View</button></td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div v-if="jobToClose" class="modal d-block">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header"><h5 class="modal-title">Confirm Close Job</h5></div>
                    <div class="modal-body">
                        <p>Warning: Closing this job will automatically reject all pending enrollments (except those with accepted offers).</p>
                        <p>Are you sure you want to close {{ jobToClose.title }}?</p>
                    </div>
                    <div class="modal-footer">
                        <button @click="jobToClose = null" class="btn btn-secondary">Cancel</button>
                        <button @click="closeJob" class="btn btn-danger">Close Job</button>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>
