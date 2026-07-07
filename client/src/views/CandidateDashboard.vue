<script setup>
import { useSeekerDashboard } from '../composables/useSeekerDashboard'

const {
    error, successMsg, loading, logout, router,
    profile, jobs, enrollments,
    isEditingProfile, editForm, resumeFile, jobSearch, appSearch, exportingCSV,
    startEditProfile, cancelEditProfile, onResumeFileChange, saveProfile,
    downloadResume, exportCSV,
    filteredJobs, filteredEnrollments,
    appliedEnrollments, shortlistedEnrollments, interviewEnrollments,
    rejectedEnrollments, offerEnrollments,
    formatLocalDate, STATUS
} = useSeekerDashboard()
</script>

<template>
    <div class="container py-4">
        <div class="text-center">
            <h1>Candidate Dashboard</h1>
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

            <h3 class="mt-5">Candidate Profile</h3>
            <div class="row mt-3">
                <div class="col-6">
                    <p><strong>Name:</strong> {{ profile.name }}</p>
                    <p><strong>Email:</strong> {{ profile.email }}</p>
                    <p><strong>GPA:</strong> {{ profile.gpa }}</p>
                </div>
                <div class="col-6">
                    <p><strong>Department:</strong> {{ profile.department }}</p>
                    <p><strong>Graduation Year:</strong> {{ profile.grad_year }}</p>
                    <p><strong>Status:</strong> {{ profile.hiring ? 'Placed' : 'Unplaced' }}</p>
                </div>
                <div v-if="!isEditingProfile">
                    <p><strong>Skills:</strong> {{ profile.skills || 'N/A' }}</p>
                    <p><strong>Resume:</strong>
                        <button v-if="profile.resume_file" @click="downloadResume" class="btn btn-primary">Download Resume</button>
                        <span v-else class="text-muted">Not uploaded</span>
                    </p>
                    <p v-if="profile.is_suspended" class="text-danger">Status: Suspensioned</p>
                    <button v-if="!profile.is_suspended" @click="startEditProfile" class="btn btn-primary">Edit Profile</button>
                </div>
                <div v-else>
                    <div class="row mb-3">
                        <div class="col-4">
                            <label>Skills</label>
                            <input v-model="editForm.skills" type="text" class="form-control" placeholder="Python,JavaScript,SQL">
                        </div>
                        <div class="col-4">
                            <label>GPA</label>
                            <input v-model="editForm.gpa" type="number" step="0.01" min="0" max="10" class="form-control" placeholder="8.5">
                        </div>
                        <div class="col-4">
                            <label>Resume (PDF)</label>
                            <input @change="onResumeFileChange" type="file" accept=".pdf" class="form-control">
                        </div>
                    </div>
                    <button @click="saveProfile" class="btn btn-success">Save</button>
                    <button @click="cancelEditProfile" class="btn btn-secondary">Cancel</button>
                </div>
            </div>

            <div class="mt-3">
                <button @click="exportCSV" :disabled="exportingCSV" class="btn btn-primary">Export your enrollment data</button>
            </div>

            <div v-if="profile.hiring">
                <h3 class="mt-5">Hiring Details</h3>
                <div class="row mt-3">
                    <div class="col-6">
                        <p><strong>Employer:</strong> {{ profile.hiring.employer_name }}</p>
                        <p><strong>Job Title:</strong> {{ profile.hiring.job_title }}</p>
                    </div>
                    <div class="col-6">
                        <p><strong>Salary:</strong> Rs. {{ profile.hiring.salary?.toLocaleString() }}</p>
                        <p><strong>Joining Date:</strong> {{ formatLocalDate(profile.hiring.joining_date) }}</p>
                    </div>
                </div>
            </div>
            <div v-else-if="!profile.is_suspended">
                <h3 class="mt-5">Available Jobs</h3>
                <div>
                    <input v-model="jobSearch" type="text" class="form-control" placeholder="Search jobs by title, employer or skills..">
                </div>

                <h4 class="mt-3">Jobs: {{ filteredJobs.length }}</h4>
                <div v-if="filteredJobs.length > 0">
                    <table class="table text-center">
                        <thead>
                            <tr>
                                <th>Id</th>
                                <th>Title</th>
                                <th>Employer</th>
                                <th>Skills Required</th>
                                <th>Deadline</th>
                                <th>Details</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="job in filteredJobs">
                                <td>{{ job.id }}</td>
                                <td>{{ job.title }}</td>
                                <td>{{ job.employer }}</td>
                                <td>{{ job.required_skills }}</td>
                                <td>{{ formatLocalDate(job.deadline) }}</td>
                                <td>
                                    <button @click="router.push({name: 'seeker-opportunity', params: {id: job.id}})" class="btn btn-primary">View</button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
            <div v-else>
                <div class="alert alert-danger mt-5">
                    Your account is suspensioned. You cannot view or apply for job drives.
                </div>
            </div>

            <h3 class="mt-5">My Enrollments</h3>
            <div>
                <input v-model="appSearch" type="text" class="form-control" placeholder="Search by job title..">
            </div>

            <h4 class="mt-3">Applied: {{ appliedEnrollments.length }}</h4>
            <div v-if="appliedEnrollments.length > 0">
                <table class="table text-center">
                    <thead>
                        <tr><th>Id</th><th>Job Title</th><th>Employer</th><th>Applied</th><th>Details</th></tr>
                    </thead>
                    <tbody>
                        <tr v-for="app in appliedEnrollments">
                            <td>{{ app.id }}</td>
                            <td>{{ app.job_title }}</td>
                            <td>{{ app.employer_name }}</td>
                            <td>{{ formatLocalDate(app.submitted_at) }}</td>
                            <td><button @click="router.push({name: 'seeker-request', params: {id: app.id}})" class="btn btn-primary">View</button></td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <h4 class="mt-3">Shortlisted: {{ shortlistedEnrollments.length }}</h4>
            <div v-if="shortlistedEnrollments.length > 0">
                <table class="table text-center">
                    <thead>
                        <tr><th>Id</th><th>Job Title</th><th>Employer</th><th>Applied</th><th>Details</th></tr>
                    </thead>
                    <tbody>
                        <tr v-for="app in shortlistedEnrollments">
                            <td>{{ app.id }}</td>
                            <td>{{ app.job_title }}</td>
                            <td>{{ app.employer_name }}</td>
                            <td>{{ formatLocalDate(app.submitted_at) }}</td>
                            <td><button @click="router.push({name: 'seeker-request', params: {id: app.id}})" class="btn btn-primary">View</button></td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <h4 class="mt-3">Interview: {{ interviewEnrollments.length }}</h4>
            <div v-if="interviewEnrollments.length > 0">
                <table class="table text-center">
                    <thead>
                        <tr><th>Id</th><th>Job Title</th><th>Employer</th><th>Applied</th><th>Details</th></tr>
                    </thead>
                    <tbody>
                        <tr v-for="app in interviewEnrollments">
                            <td>{{ app.id }}</td>
                            <td>{{ app.job_title }}</td>
                            <td>{{ app.employer_name }}</td>
                            <td>{{ formatLocalDate(app.submitted_at) }}</td>
                            <td><button @click="router.push({name: 'seeker-request', params: {id: app.id}})" class="btn btn-primary">View</button></td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <h4 class="mt-3">Rejected: {{ rejectedEnrollments.length }}</h4>
            <div v-if="rejectedEnrollments.length > 0">
                <table class="table text-center">
                    <thead>
                        <tr><th>Id</th><th>Job Title</th><th>Employer</th><th>Applied</th><th>Details</th></tr>
                    </thead>
                    <tbody>
                        <tr v-for="app in rejectedEnrollments">
                            <td>{{ app.id }}</td>
                            <td>{{ app.job_title }}</td>
                            <td>{{ app.employer_name }}</td>
                            <td>{{ formatLocalDate(app.submitted_at) }}</td>
                            <td><button @click="router.push({name: 'seeker-request', params: {id: app.id}})" class="btn btn-primary">View</button></td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <h4 class="mt-3">Offer Letter: {{ offerEnrollments.length }}</h4>
            <div v-if="offerEnrollments.length > 0">
                <table class="table text-center">
                    <thead>
                        <tr><th>Id</th><th>Job Title</th><th>Employer</th><th>Status</th><th>Applied</th><th>Details</th></tr>
                    </thead>
                    <tbody>
                        <tr v-for="app in offerEnrollments">
                            <td>{{ app.id }}</td>
                            <td>{{ app.job_title }}</td>
                            <td>{{ app.employer_name }}</td>
                            <td>{{ app.status }}</td>
                            <td>{{ formatLocalDate(app.submitted_at) }}</td>
                            <td><button @click="router.push({name: 'seeker-request', params: {id: app.id}})" class="btn btn-primary">View</button></td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</template>
