<script setup>
import { useStudentDashboard } from "../composables/useSeekerDashboard";

const {
  error,
  successMsg,
  loading,
  logout,
  router,
  profile,
  jobs,
  enrollments,
  isEditingProfile,
  profileEditForm,
  resumeFile,
  seekerJobSearch,
  seekerAppSearch,
  exportingCSV,
  startEditProfile,
  cancelEditProfile,
  onResumeFileChange,
  saveProfile,
  downloadResume,
  exportCSV,
  filteredJobs,
  filteredEnrollments,
  appliedEnrollments,
  shortlistedEnrollments,
  interviewEnrollments,
  rejectedEnrollments,
  offerEnrollments,
  respondToOffer,
  formatLocalDate,
  STATUS,
} = useStudentDashboard();
</script>

<template>
  <div class="dashboard-wrapper">
    <nav class="top-bar">
      <h2 class="brand">Candidate Dashboard</h2>
      <div class="top-actions">
        <button class="btn btn-logout" @click="logout">Logout</button>
      </div>
    </nav>
    <div class="dashboard-body">
      <div v-if="error" class="alert alert-danger">
        {{ error }}
        <button class="btn btn-danger" @click="logout">Try login again</button>
      </div>

      <div v-if="successMsg" class="alert alert-success">{{ successMsg }}</div>

      <div v-if="profile">
        <p class="welcome-text">Welcome, {{ profile.name }}</p>

        <h3 class="section-title">Candidate Profile</h3>
        <div class="profile-grid">
          <div class="profile-field">
            <span class="field-label">Name</span
            ><span class="field-value">{{ profile.name }}</span>
          </div>
          <div class="profile-field">
            <span class="field-label">Email</span
            ><span class="field-value">{{ profile.email }}</span>
          </div>
          <div class="profile-field">
            <span class="field-label">GPA</span
            ><span class="field-value">{{ profile.gpa }}</span>
          </div>
          <div class="profile-field">
            <span class="field-label">Department</span
            ><span class="field-value">{{ profile.department }}</span>
          </div>
          <div class="profile-field">
            <span class="field-label">Graduation Year</span
            ><span class="field-value">{{ profile.grad_year }}</span>
          </div>
          <div class="profile-field">
            <span class="field-label">Status</span
            ><span class="field-value">{{
              profile.hiring ? "Placed" : "Unplaced"
            }}</span>
          </div>
          <div class="profile-field">
            <span class="field-label">Skills</span
            ><span class="field-value">{{ profile.skills || "N/A" }}</span>
          </div>
          <div class="profile-field">
            <span class="field-label">Resume</span
            ><span class="field-value">
              <button
                v-if="profile.resume_file"
                @click="downloadResume"
                class="btn btn-sm btn-accept"
              >
                Download Resume
              </button>
              <span v-else>Not uploaded</span>
            </span>
          </div>
        </div>
        <p v-if="profile.is_suspended" class="text-danger">
          Status: Suspensioned
        </p>
        <button
          v-if="!profile.is_suspended"
          @click="startEditProfile"
          class="btn btn-primary"
        >
          Edit Profile
        </button>

        <div v-if="isEditingProfile" class="form-card">
          <h3>Edit Profile</h3>
          <div class="grid-form">
            <div class="form-field">
              <label class="form-label">Skills</label>
              <input
                v-model="profileEditForm.skills"
                type="text"
                class="form-input"
                placeholder="Python,JavaScript,SQL"
              />
            </div>
            <div class="form-field">
              <label class="form-label">GPA</label>
              <input
                v-model="profileEditForm.gpa"
                type="number"
                step="0.01"
                min="0"
                max="10"
                class="form-input"
                placeholder="8.5"
              />
            </div>
            <div class="form-field">
              <label class="form-label">Resume (PDF)</label>
              <input
                @change="onResumeFileChange"
                type="file"
                accept=".pdf"
                class="form-input"
              />
            </div>
          </div>
          <div class="form-actions">
            <button @click="saveProfile" class="btn btn-save">Save</button>
            <button @click="cancelEditProfile" class="btn btn-cancel">
              Cancel
            </button>
          </div>
        </div>

        <div class="action-bar">
          <button
            @click="exportCSV"
            :disabled="exportingCSV"
            class="btn btn-primary"
          >
            Export your enrollment data
          </button>
        </div>

        <div v-if="profile.hiring" class="detail-card mt-3">
          <h3 class="section-title">Hiring Details</h3>
          <div class="profile-grid">
            <div class="profile-field">
              <span class="field-label">Employer</span
              ><span class="field-value">{{
                profile.hiring.employer_name
              }}</span>
            </div>
            <div class="profile-field">
              <span class="field-label">Job Title</span
              ><span class="field-value">{{ profile.hiring.job_title }}</span>
            </div>
            <div class="profile-field">
              <span class="field-label">Salary</span
              ><span class="field-value"
                >Rs. {{ profile.hiring.salary?.toLocaleString() }}</span
              >
            </div>
            <div class="profile-field">
              <span class="field-label">Joining Date</span
              ><span class="field-value">{{
                formatLocalDate(profile.hiring.joining_date)
              }}</span>
            </div>
          </div>
        </div>

        <div v-else-if="!profile.is_suspended">
          <h3 class="section-title">Available Jobs</h3>
          <div class="search-bar">
            <input
              v-model="seekerJobSearch"
              type="text"
              class="form-input"
              placeholder="Search jobs by title, employer or skills.."
            />
          </div>

          <h4 class="subsection-title">Jobs: {{ filteredJobs.length }}</h4>
          <div v-if="filteredJobs.length > 0" class="table-container">
            <table class="data-table">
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
                    <button
                      @click="
                        router.push({
                          name: 'student-job',
                          params: { id: job.id },
                        })
                      "
                      class="btn btn-sm btn-accept"
                    >
                      View
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
        <div v-else>
          <div class="alert alert-danger">
            Your account is suspensioned. You cannot view or apply for job
            drives.
          </div>
        </div>

        <h3 class="section-title">My Enrollments</h3>
        <div class="search-bar">
          <input
            v-model="seekerAppSearch"
            type="text"
            class="form-input"
            placeholder="Search by job title.."
          />
        </div>

        <h4 class="subsection-title">
          Applied: {{ appliedEnrollments.length }}
        </h4>
        <div v-if="appliedEnrollments.length > 0" class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Id</th>
                <th>Job Title</th>
                <th>Employer</th>
                <th>Applied</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="app in appliedEnrollments">
                <td>{{ app.id }}</td>
                <td>{{ app.job_title }}</td>
                <td>{{ app.employer_name }}</td>
                <td>{{ formatLocalDate(app.submitted_at) }}</td>
                <td>
                  <button
                    @click="
                      router.push({
                        name: 'student-application',
                        params: { id: app.id },
                      })
                    "
                    class="btn btn-sm btn-accept"
                  >
                    View
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <h4 class="subsection-title">
          Shortlisted: {{ shortlistedEnrollments.length }}
        </h4>
        <div v-if="shortlistedEnrollments.length > 0" class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Id</th>
                <th>Job Title</th>
                <th>Employer</th>
                <th>Applied</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="app in shortlistedEnrollments">
                <td>{{ app.id }}</td>
                <td>{{ app.job_title }}</td>
                <td>{{ app.employer_name }}</td>
                <td>{{ formatLocalDate(app.submitted_at) }}</td>
                <td>
                  <button
                    @click="
                      router.push({
                        name: 'student-application',
                        params: { id: app.id },
                      })
                    "
                    class="btn btn-sm btn-accept"
                  >
                    View
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <h4 class="subsection-title">
          Interview: {{ interviewEnrollments.length }}
        </h4>
        <div v-if="interviewEnrollments.length > 0" class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Id</th>
                <th>Job Title</th>
                <th>Employer</th>
                <th>Applied</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="app in interviewEnrollments">
                <td>{{ app.id }}</td>
                <td>{{ app.job_title }}</td>
                <td>{{ app.employer_name }}</td>
                <td>{{ formatLocalDate(app.submitted_at) }}</td>
                <td>
                  <button
                    @click="
                      router.push({
                        name: 'student-application',
                        params: { id: app.id },
                      })
                    "
                    class="btn btn-sm btn-accept"
                  >
                    View
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <h4 class="subsection-title">
          Rejected: {{ rejectedEnrollments.length }}
        </h4>
        <div v-if="rejectedEnrollments.length > 0" class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Id</th>
                <th>Job Title</th>
                <th>Employer</th>
                <th>Applied</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="app in rejectedEnrollments">
                <td>{{ app.id }}</td>
                <td>{{ app.job_title }}</td>
                <td>{{ app.employer_name }}</td>
                <td>{{ formatLocalDate(app.submitted_at) }}</td>
                <td>
                  <button
                    @click="
                      router.push({
                        name: 'student-application',
                        params: { id: app.id },
                      })
                    "
                    class="btn btn-sm btn-accept"
                  >
                    View
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <h4 class="subsection-title">
          Offer Letter: {{ offerEnrollments.length }}
        </h4>
        <div v-if="offerEnrollments.length > 0" class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Id</th>
                <th>Job Title</th>
                <th>Employer</th>
                <th>Status</th>
                <th>Applied</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="app in offerEnrollments">
                <td>{{ app.id }}</td>
                <td>{{ app.job_title }}</td>
                <td>{{ app.employer_name }}</td>
                <td>
                  <span :class="'badge badge-' + app.status.toLowerCase()">{{
                    app.status
                  }}</span>
                </td>
                <td>{{ formatLocalDate(app.submitted_at) }}</td>
                <td>
                  <button
                    @click="
                      router.push({
                        name: 'student-application',
                        params: { id: app.id },
                      })
                    "
                    class="btn btn-sm btn-accept me-1"
                  >
                    View
                  </button>
                  <button
                    v-if="app.status === STATUS.OFFER_RELEASED"
                    @click="respondToOffer(app.id, 'offer_accepted')"
                    class="btn btn-sm btn-success me-1"
                  >
                    Accept
                  </button>
                  <button
                    v-if="app.status === STATUS.OFFER_RELEASED"
                    @click="respondToOffer(app.id, 'offer_declined')"
                    class="btn btn-sm btn-decline"
                  >
                    Decline
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard-wrapper {
  min-height: 100vh;
  background: #0f172a;
  color: #e2e8f0;
}
.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 32px;
  background: rgba(30, 41, 59, 0.8);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}
.brand {
  font-size: 1.3rem;
  font-weight: 700;
  color: #ffffff;
}
.top-actions {
  display: flex;
  gap: 12px;
}
.btn-logout {
  background: rgba(248, 113, 113, 0.15);
  color: #fca5a5;
  border: 1px solid rgba(248, 113, 113, 0.2);
  padding: 8px 20px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.85rem;
  cursor: pointer;
}
.btn-logout:hover {
  background: rgba(248, 113, 113, 0.25);
  color: #f87171;
}
.dashboard-body {
  max-width: 1200px;
  margin: 0 auto;
  padding: 32px;
}
.section-title {
  font-size: 1.8rem;
  font-weight: 700;
  color: #ffffff;
  margin: 28px 0 16px;
}
.subsection-title {
  font-size: 1.1rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 20px 0 12px;
}
.welcome-text {
  color: #cbd5e1;
  font-size: 1rem;
  margin-bottom: 16px;
}
.profile-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 12px;
}
.profile-field {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.field-label {
  color: #94a3b8;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.field-value {
  color: #cbd5e1;
  font-size: 0.95rem;
}
.action-bar {
  display: flex;
  gap: 12px;
  margin: 16px 0;
}
.btn {
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.85rem;
  padding: 8px 20px;
  border: none;
  cursor: pointer;
}
.btn-primary {
  background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%);
  color: #ffffff;
}
.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(14, 165, 233, 0.3);
}
.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}
.btn-save {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  color: #ffffff;
  padding: 10px 24px;
  border-radius: 8px;
  font-weight: 600;
  border: none;
  cursor: pointer;
}
.btn-save:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}
.btn-cancel {
  background: rgba(255, 255, 255, 0.05);
  color: #cbd5e1;
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 10px 24px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
}
.btn-cancel:hover {
  background: rgba(255, 255, 255, 0.1);
}
.form-card {
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 24px;
}
.form-card h3 {
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 16px;
  color: #e2e8f0;
}
.grid-form {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}
.form-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.form-label {
  color: #94a3b8;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.form-input {
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  padding: 10px 14px;
  color: #ffffff;
  font-size: 0.9rem;
  width: 100%;
  box-sizing: border-box;
}
.form-input:focus {
  outline: none;
  border-color: #38bdf8;
  box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.15);
}
.form-input::placeholder {
  color: #64748b;
}
.form-actions {
  display: flex;
  gap: 12px;
  margin-top: 12px;
}
.search-bar {
  margin: 12px 0;
}
.search-bar .form-input {
  max-width: 400px;
}
.alert {
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 16px;
}
.alert-danger {
  background: rgba(248, 113, 113, 0.15);
  color: #fca5a5;
  border: 1px solid rgba(248, 113, 113, 0.2);
}
.alert-success {
  background: rgba(16, 185, 129, 0.15);
  color: #6ee7b7;
  border: 1px solid rgba(16, 185, 129, 0.2);
}
.table-container {
  overflow-x: auto;
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 12px;
  margin-bottom: 16px;
}
.data-table {
  width: 100%;
  border-collapse: collapse;
}
.data-table th {
  background: rgba(30, 41, 59, 0.4);
  padding: 12px 16px;
  text-align: left;
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: #94a3b8;
  font-weight: 600;
}
.data-table td {
  padding: 12px 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.04);
  font-size: 0.9rem;
  color: #e2e8f0;
}
.data-table tr:hover td {
  background: rgba(255, 255, 255, 0.02);
}
.btn-sm {
  padding: 6px 12px;
  font-size: 0.75rem;
  border-radius: 6px;
  font-weight: 600;
  border: none;
  cursor: pointer;
}
.btn-accept {
  background: rgba(56, 189, 248, 0.15);
  color: #7dd3fc;
}
.btn-accept:hover {
  background: rgba(56, 189, 248, 0.25);
}
.btn-success {
  background: rgba(52, 211, 153, 0.15);
  color: #6ee7b7;
  border: 1px solid rgba(52, 211, 153, 0.2);
  padding: 6px 12px;
  font-size: 0.75rem;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
}
.btn-success:hover {
  background: rgba(52, 211, 153, 0.25);
}
.btn-decline {
  background: rgba(248, 113, 113, 0.15);
  color: #fca5a5;
  border: 1px solid rgba(248, 113, 113, 0.2);
  padding: 6px 12px;
  font-size: 0.75rem;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
}
.btn-decline:hover {
  background: rgba(248, 113, 113, 0.25);
}
.me-1 {
  margin-right: 4px;
}
.badge {
  font-size: 0.75rem;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 20px;
}
.badge-applied {
  background: rgba(56, 189, 248, 0.15);
  color: #7dd3fc;
}
.badge-shortlisted {
  background: rgba(52, 211, 153, 0.15);
  color: #6ee7b7;
}
.badge-interview_set {
  background: rgba(251, 191, 36, 0.15);
  color: #fcd34d;
}
.badge-refused {
  background: rgba(248, 113, 113, 0.15);
  color: #fca5a5;
}
.badge-offer_issued {
  background: rgba(251, 191, 36, 0.15);
  color: #fcd34d;
}
.badge-offer_accepted {
  background: rgba(52, 211, 153, 0.15);
  color: #6ee7b7;
}
.badge-offer_declined {
  background: rgba(248, 113, 113, 0.15);
  color: #fca5a5;
}
.text-danger {
  color: #f87171;
}
.detail-card {
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 12px;
  padding: 24px;
}
.mt-3 {
  margin-top: 16px;
}
</style>
