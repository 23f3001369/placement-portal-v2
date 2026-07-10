<script setup>
import { ref, computed } from "vue";
import { useCompanyDashboard } from "../composables/useSponsorDashboard";

const {
  error,
  successMsg,
  loading,
  logout,
  router,
  profile,
  stats,
  enrollments,
  hirings,
  isEditingProfile,
  firmEditForm,
  sponsorJobSearch,
  showCreateJob,
  jobDraft,
  sponsorAppSearch,
  jobToClose,
  exportingCSV,
  exportingMonthlyReport,
  startEditProfile,
  cancelEditProfile,
  saveProfile,
  confirmCloseJob,
  closeJob,
  createJob,
  exportCSV,
  monthlyReport,
  filteredOpenJobs,
  filteredClosedJobs,
  pendingJobs,
  rejectedJobs,
  filteredEnrollments,
  formatLocalDate,
  JOB_STATE,
} = useCompanyDashboard();

const hireSearchText = ref("");

const filteredHirings = computed(() => {
  if (!hirings.value) return [];
  if (!hireSearchText.value) return hirings.value;
  const q = hireSearchText.value.toLowerCase();
  return hirings.value.filter(
    (h) =>
      (h.candidate_name || "").toLowerCase().includes(q) ||
      (h.job_title || "").toLowerCase().includes(q),
  );
});
</script>

<template>
  <div class="dashboard-wrapper">
    <nav class="top-bar">
      <h2 class="brand">Employer Dashboard</h2>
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

        <div v-if="stats">
          <h2 class="section-title">Overview Statistics</h2>
          <div class="stats-grid">
            <div class="stat-card">
              <span class="stat-label">Total Jobs</span
              ><span class="stat-value">{{ stats.total_jobs }}</span>
            </div>
            <div class="stat-card">
              <span class="stat-label">Enrollments</span
              ><span class="stat-value">{{ stats.total_applications }}</span>
            </div>
            <div class="stat-card">
              <span class="stat-label">Shortlisted</span
              ><span class="stat-value">{{ stats.shortlisted_count }}</span>
            </div>
            <div class="stat-card">
              <span class="stat-label">Hirings</span
              ><span class="stat-value">{{ stats.placements_count }}</span>
            </div>
          </div>
        </div>

        <h3 class="section-title">Employer Profile</h3>
        <div v-if="!isEditingProfile">
          <div class="profile-grid">
            <div class="profile-field">
              <span class="field-label">Name</span
              ><span class="field-value">{{ profile.name }}</span>
            </div>
            <div class="profile-field">
              <span class="field-label">HR Email</span
              ><span class="field-value">{{ profile.contact_email }}</span>
            </div>
            <div class="profile-field">
              <span class="field-label">Industry</span
              ><span class="field-value">{{ profile.industry }}</span>
            </div>
            <div class="profile-field">
              <span class="field-label">Location</span
              ><span class="field-value">{{ profile.location || "N/A" }}</span>
            </div>
            <div class="profile-field">
              <span class="field-label">Website</span
              ><span class="field-value">{{
                profile.website_link || "N/A"
              }}</span>
            </div>
            <div class="profile-field">
              <span class="field-label">Status</span
              ><span
                class="field-value"
                :class="{ 'text-danger': profile.is_suspended }"
                >{{ profile.is_suspended ? "Suspensioned" : "Active" }}</span
              >
            </div>
          </div>
          <p class="profile-desc">
            <span class="field-label">Description</span><br /><span
              class="field-value"
              >{{ profile.about }}</span
            >
          </p>
          <button
            v-if="!profile.is_suspended"
            @click="startEditProfile"
            class="btn btn-primary"
          >
            Edit Profile
          </button>
        </div>

        <div v-else class="form-card">
          <h3>Edit Profile</h3>
          <div class="grid-form">
            <div class="profile-field">
              <span class="field-label">Name</span>
              <span class="field-value">{{ firmEditForm.name }}</span>
            </div>
            <div class="profile-field">
              <span class="field-label">HR Email</span>
              <span class="field-value">{{ firmEditForm.contact_email }}</span>
            </div>
            <div class="form-field">
              <label class="form-label">Industry</label>
              <input
                v-model="firmEditForm.industry"
                type="text"
                class="form-input"
              />
            </div>
            <div class="form-field">
              <label class="form-label">Location</label>
              <input
                v-model="firmEditForm.location"
                type="text"
                class="form-input"
              />
            </div>
            <div class="form-field">
              <label class="form-label">Website</label>
              <input
                v-model="firmEditForm.website_link"
                type="text"
                class="form-input"
              />
            </div>
            <div class="form-field full-width">
              <label class="form-label">Description</label>
              <textarea
                v-model="firmEditForm.about"
                class="form-input"
                rows="3"
              ></textarea>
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
            Export applicants data
          </button>
          <button
            @click="monthlyReport"
            :disabled="exportingMonthlyReport"
            class="btn btn-primary"
          >
            Generate current month report
          </button>
        </div>

        <h3 class="section-title">Jobs Management</h3>
        <div v-if="profile.is_suspended" class="alert alert-danger mb-3">
          Your account is suspensioned. You cant create jobs.
        </div>
        <button
          v-if="!profile.is_suspended"
          @click="showCreateJob = !showCreateJob"
          class="btn btn-primary"
        >
          {{ showCreateJob ? "Cancel" : "+ Create Job" }}
        </button>

        <div v-if="showCreateJob" class="form-card">
          <h3>Create New Job</h3>
          <div class="grid-form">
            <div class="form-field">
              <label class="form-label">Title</label>
              <input
                v-model="jobDraft.title"
                type="text"
                class="form-input"
                required
              />
            </div>
            <div class="form-field">
              <label class="form-label">Deadline</label>
              <input
                v-model="jobDraft.deadline"
                type="datetime-local"
                class="form-input"
                required
              />
            </div>
            <div class="form-field">
              <label class="form-label">Vacancies</label>
              <input
                v-model.number="jobDraft.vacancies"
                type="number"
                min="1"
                class="form-input"
                required
              />
            </div>
            <div class="form-field">
              <label class="form-label">Min GPA</label>
              <input
                v-model.number="jobDraft.min_gpa"
                type="number"
                step="0.1"
                min="0"
                max="10"
                class="form-input"
                required
              />
            </div>
            <div class="form-field">
              <label class="form-label">Eligible Departments</label>
              <input
                v-model="jobDraft.eligible_branches"
                type="text"
                class="form-input"
                placeholder="CSE,IT,AIML"
                required
              />
            </div>
            <div class="form-field">
              <label class="form-label">Skills Required</label>
              <input
                v-model="jobDraft.required_skills"
                type="text"
                class="form-input"
                placeholder="Python,JavaScript,SQL"
                required
              />
            </div>
            <div class="form-field">
              <label class="form-label">Eligible Graduation Years</label>
              <input
                v-model="jobDraft.eligible_graduation_years"
                type="text"
                class="form-input"
                placeholder="2025,2026"
                required
              />
            </div>
            <div class="form-field full-width">
              <label class="form-label">Description</label>
              <textarea
                v-model="jobDraft.description"
                class="form-input"
                rows="3"
                required
              ></textarea>
            </div>
          </div>
          <div class="form-actions">
            <button @click="createJob" class="btn btn-save">Submit Job</button>
          </div>
        </div>

        <h4 class="subsection-title">
          Pending Approval: {{ pendingJobs.length }}
        </h4>
        <div v-if="pendingJobs.length > 0" class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Id</th>
                <th>Title</th>
                <th>Vacancies</th>
                <th>Status</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="job in pendingJobs">
                <td>{{ job.id }}</td>
                <td>{{ job.title }}</td>
                <td>{{ job.vacancies }}</td>
                <td>Pending</td>
                <td>
                  <button
                    @click="
                      router.push({
                        name: 'company-job',
                        params: { id: job.id },
                      })
                    "
                    class="btn btn-sm btn-edit"
                  >
                    View
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <h4 class="subsection-title">
          Rejected Jobs: {{ rejectedJobs.length }}
        </h4>
        <div v-if="rejectedJobs.length > 0" class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Id</th>
                <th>Title</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="job in rejectedJobs">
                <td>{{ job.id }}</td>
                <td>{{ job.title }}</td>
                <td>Rejected</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="search-bar">
          <input
            v-model="sponsorJobSearch"
            type="text"
            class="form-input"
            placeholder="Search jobs by title.."
          />
        </div>

        <h4 class="subsection-title">
          Open Jobs: {{ filteredOpenJobs.length }}
        </h4>
        <div v-if="filteredOpenJobs.length > 0" class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Id</th>
                <th>Title</th>
                <th>Deadline</th>
                <th>Vacancies</th>
                <th>Details</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="job in filteredOpenJobs">
                <td>{{ job.id }}</td>
                <td>{{ job.title }}</td>
                <td>{{ formatLocalDate(job.deadline) }}</td>
                <td>{{ job.vacancies }}</td>
                <td>
                  <button
                    @click="
                      router.push({
                        name: 'company-job',
                        params: { id: job.id },
                      })
                    "
                    class="btn btn-sm btn-edit"
                  >
                    View
                  </button>
                </td>
                <td>
                  <button
                    @click="confirmCloseJob(job)"
                    class="btn btn-sm btn-danger"
                  >
                    Close
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <h4 class="subsection-title">
          Closed Jobs: {{ filteredClosedJobs.length }}
        </h4>
        <div v-if="filteredClosedJobs.length > 0" class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Id</th>
                <th>Title</th>
                <th>Deadline</th>
                <th>Vacancies</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="job in filteredClosedJobs">
                <td>{{ job.id }}</td>
                <td>{{ job.title }}</td>
                <td>{{ formatLocalDate(job.deadline) }}</td>
                <td>{{ job.vacancies }}</td>
                <td>
                  <button
                    @click="
                      router.push({
                        name: 'company-job',
                        params: { id: job.id },
                      })
                    "
                    class="btn btn-sm btn-edit"
                  >
                    View
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <h3 class="section-title">Enrollments Management</h3>
        <div class="search-bar">
          <input
            v-model="sponsorAppSearch"
            type="text"
            class="form-input"
            placeholder="Search by job title.."
          />
        </div>

        <h4 class="subsection-title">
          Enrollments: {{ filteredEnrollments.length }}
        </h4>
        <div v-if="filteredEnrollments.length > 0" class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Id</th>
                <th>Candidate</th>
                <th>Job Title</th>
                <th>Status</th>
                <th>Applied</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="app in filteredEnrollments">
                <td>{{ app.id }}</td>
                <td>{{ app.candidate_name }}</td>
                <td>{{ app.job_title }}</td>
                <td>{{ app.status }}</td>
                <td>{{ formatLocalDate(app.submitted_at) }}</td>
                <td>
                  <button
                    @click="
                      router.push({
                        name: 'company-application',
                        params: { id: app.id },
                      })
                    "
                    class="btn btn-sm btn-edit"
                  >
                    View
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <h3 class="section-title">Hirings</h3>
        <label class="hire-search-label">Search:</label>
        <div class="search-bar">
          <input
            v-model="hireSearchText"
            type="text"
            class="form-input hire-search-input"
            placeholder="Search by candidate or job title.."
          />
        </div>

        <h4 class="subsection-title">
          Hirings: {{ filteredHirings?.length || 0 }}
        </h4>
        <div v-if="filteredHirings?.length > 0" class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Id</th>
                <th>Candidate</th>
                <th>Job Title</th>
                <th>Salary</th>
                <th>Placed On</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="hiring in filteredHirings">
                <td>{{ hiring.id }}</td>
                <td>{{ hiring.candidate_name }}</td>
                <td>{{ hiring.job_title }}</td>
                <td>{{ hiring.salary?.toLocaleString() || "N/A" }}</td>
                <td>{{ formatLocalDate(hiring.hired_at) }}</td>
                <td>
                  <button
                    @click="
                      router.push({
                        name: 'company-hire',
                        params: { id: hiring.id },
                      })
                    "
                    class="btn btn-sm btn-edit"
                  >
                    View
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="jobToClose" class="modal-overlay">
        <div class="modal-card">
          <div class="modal-header">
            <h5 class="modal-title">Confirm Close Job</h5>
          </div>
          <div class="modal-body">
            <p>
              Warning: Closing this job will automatically reject all pending
              enrollments (except those with accepted offers).
            </p>
            <p>Are you sure you want to close {{ jobToClose.title }}?</p>
          </div>
          <div class="modal-actions">
            <button @click="jobToClose = null" class="btn btn-cancel">
              Cancel
            </button>
            <button @click="closeJob" class="btn btn-danger-outline">
              Close Job
            </button>
          </div>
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
  transition: all 0.3s;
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
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}
.stat-card {
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 12px;
  padding: 20px;
  text-align: center;
}
.stat-label {
  display: block;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: #94a3b8;
  margin-bottom: 4px;
}
.stat-value {
  display: block;
  font-size: 1.5rem;
  font-weight: 700;
  color: #38bdf8;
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
.profile-desc {
  margin-bottom: 16px;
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
  transition: all 0.3s;
  display: inline-flex;
  align-items: center;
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
.btn-danger-outline {
  background: rgb(248, 113, 113);
  color: #fff;
  border: none;
  padding: 10px 24px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
}
.btn-danger-outline:hover {
  background: rgb(239, 68, 68);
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
.full-width {
  grid-column: 1 / -1;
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
  transition: all 0.3s;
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

.hire-search-label {
  display: block;
  color: #38bdf8;
  font-weight: 700;
  margin-bottom: 4px;
}
.hire-search-input {
  border: 2px solid #38bdf8 !important;
  background: rgba(15, 23, 42, 0.8) !important;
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
.btn-edit {
  background: rgba(56, 189, 248, 0.15);
  color: #7dd3fc;
}
.btn-edit:hover {
  background: rgba(56, 189, 248, 0.25);
}
.btn-danger {
  background: rgba(248, 113, 113, 0.15);
  color: #fca5a5;
  border: 1px solid rgba(248, 113, 113, 0.2);
  padding: 8px 20px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.85rem;
  cursor: pointer;
}
.btn-danger:hover {
  background: rgba(248, 113, 113, 0.25);
  color: #f87171;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}
.modal-card {
  background: #1e293b;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  max-width: 500px;
  width: 90%;
  color: #e2e8f0;
}
.modal-header {
  padding: 16px 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}
.modal-title {
  font-size: 1.1rem;
  font-weight: 600;
  margin: 0;
}
.modal-body {
  padding: 16px 24px;
}
.modal-actions {
  padding: 12px 24px;
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
}

.text-danger {
  color: #f87171;
}
</style>
