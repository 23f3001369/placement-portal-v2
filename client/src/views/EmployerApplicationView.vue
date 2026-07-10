<script setup>
import { ref, onMounted, computed, watch } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useApi } from "../composables/useApi";
import { useAuth } from "../composables/useAuth";

// sponsor views applications list or single application detail
const router = useRouter();
const route = useRoute();
const { get, patch } = useApi();
const { logout } = useAuth();

const appList = ref([]);
const appDetail = ref(null);
const statusFilter = ref("");
const apiErr = ref(null);
const ivForm = ref({ date: "", location: "" });
const offForm = ref({ salary: "", joining_date: "", remarks: "" });

const appId = computed(() => parseInt(route.params.id));

async function loadApplications(status) {
  const url = status
    ? `/employer/applications?status=${status}`
    : "/employer/applications";
  const res = await get(url, (d) => d.appData || []);
  if (res) appList.value = res;
}

async function loadDetail(id) {
  const res = await get(`/employer/application/${id}`);
  if (res) appDetail.value = res;
}

async function loadView(id) {
  appDetail.value = null;
  appList.value = [];
  if (id) {
    await loadDetail(id);
    if (!appDetail.value) await loadApplications();
  } else {
    await loadApplications();
  }
}

onMounted(async () => {
  if (route.name === "company-application" && appId.value) {
    await loadView(appId.value);
  } else {
    await loadApplications();
  }
});

watch(
  () => route.params.id,
  async (newId) => {
    if (newId) {
      await loadView(parseInt(newId));
    }
  },
);

async function updateStatus(appId, newStatus) {
  const res = await patch(`/employer/applications/${appId}/status`, {
    status: newStatus,
  });
  if (res) await loadDetail(appId);
}

async function scheduleInterview(appId) {
  const res = await patch(`/employer/application/${appId}/interview`, {
    interview_date: ivForm.value.date,
    interview_location: ivForm.value.location,
  });
  if (res) {
    ivForm.value = { date: "", location: "" };
    await loadDetail(appId);
  }
}

async function releaseOffer(appId) {
  const res = await patch(`/employer/applications/${appId}/status`, {
    status: "offer_issued",
    salary: offForm.value.salary,
    joining_date: offForm.value.joining_date,
    feedback: offForm.value.remarks || undefined,
  });
  if (res) {
    offForm.value = { salary: "", joining_date: "", remarks: "" };
    await loadDetail(appId);
  }
}

function signOut() {
  logout();
}
</script>

<template>
  <div class="dashboard-wrapper">
    <nav class="top-bar">
      <h2 class="brand">Employer — Applications</h2>
      <div class="top-actions">
        <button
          class="btn btn-nav"
          @click="router.push({ name: 'company-home' })"
        >
          Dashboard
        </button>
        <button class="btn btn-logout" @click="signOut">Logout</button>
      </div>
    </nav>
    <div class="dashboard-body">
      <div v-if="appDetail">
        <h2 class="section-title">Application Detail</h2>
        <div class="detail-card">
          <div class="detail-row">
            <span class="detail-label">Candidate:</span
            ><span class="detail-value">{{ appDetail.candidate_name }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Email:</span
            ><span class="detail-value">{{ appDetail.candidate_email }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Job Title:</span
            ><span class="detail-value">{{ appDetail.job_title }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">GPA:</span
            ><span class="detail-value">{{ appDetail.gpa }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Department:</span
            ><span class="detail-value">{{ appDetail.department }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Skills:</span
            ><span class="detail-value">{{ appDetail.skills }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Status:</span
            ><span class="detail-value">
              <span
                :class="
                  'badge badge-' + (appDetail.status || 'pending').toLowerCase()
                "
                >{{ appDetail.status || "Pending" }}</span
              >
            </span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Applied On:</span
            ><span class="detail-value">{{
              appDetail.submitted_at
                ? new Date(appDetail.submitted_at).toLocaleDateString()
                : "—"
            }}</span>
          </div>
          <div class="detail-actions">
            <button
              v-if="appDetail.status === 'applied'"
              class="btn btn-sm btn-accept"
              @click="updateStatus(appDetail.id, 'shortlisted')"
            >
              Shortlist
            </button>
            <button
              v-if="appDetail.status === 'applied'"
              class="btn btn-sm btn-reject"
              @click="updateStatus(appDetail.id, 'refused')"
            >
              Reject
            </button>

            <button
              v-if="appDetail.status === 'shortlisted'"
              class="btn btn-sm btn-reject"
              @click="updateStatus(appDetail.id, 'refused')"
            >
              Reject
            </button>
          </div>
          <div v-if="appDetail.status === 'shortlisted'" class="inline-form">
            <h4>Schedule Interview</h4>
            <input
              v-model="ivForm.date"
              type="datetime-local"
              class="form-input"
              placeholder="Date & Time"
            />
            <input
              v-model="ivForm.location"
              class="form-input"
              placeholder="Location / Link"
            />
            <button
              class="btn btn-sm btn-accept"
              @click="scheduleInterview(appDetail.id)"
              :disabled="!ivForm.date || !ivForm.location"
            >
              Confirm Schedule
            </button>
          </div>
          <div
            v-if="appDetail.status === 'interview_set'"
            class="detail-actions"
          >
            <button
              class="btn btn-sm btn-reject"
              @click="updateStatus(appDetail.id, 'refused')"
            >
              Reject
            </button>
          </div>
          <div v-if="appDetail.status === 'interview_set'" class="inline-form">
            <h4>Release Offer</h4>
            <input
              v-model="offForm.salary"
              type="number"
              class="form-input"
              placeholder="Salary"
            />
            <input
              v-model="offForm.joining_date"
              type="date"
              class="form-input"
              placeholder="Joining Date"
            />
            <textarea
              v-model="offForm.remarks"
              class="form-input"
              placeholder="Remarks (optional)"
              rows="2"
            ></textarea>
            <button
              class="btn btn-sm btn-accept"
              @click="releaseOffer(appDetail.id)"
              :disabled="!offForm.salary || !offForm.joining_date"
            >
              Confirm Offer
            </button>
          </div>
        </div>
      </div>
      <div v-else>
        <div class="header-row">
          <h2 class="section-title">Candidate Applications</h2>
          <div class="filter-group">
            <select
              v-model="statusFilter"
              @change="loadApplications(statusFilter)"
              class="filter-select"
            >
              <option value="">All Status</option>
              <option value="applied">Applied</option>
              <option value="shortlisted">Shortlisted</option>
              <option value="refused">Rejected</option>
              <option value="offer_accepted">Accepted</option>
            </select>
          </div>
        </div>

        <div class="table-container" v-if="appList.length > 0">
          <table class="data-table">
            <thead>
              <tr>
                <th>Candidate</th>
                <th>Job Title</th>
                <th>Applied On</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="a in appList" :key="a.id">
                <td>{{ a.candidate_name }}</td>
                <td>{{ a.job_title }}</td>
                <td>
                  {{
                    a.submitted_at
                      ? new Date(a.submitted_at).toLocaleDateString()
                      : "—"
                  }}
                </td>
                <td>
                  <span
                    :class="
                      'badge badge-' + (a.status || 'pending').toLowerCase()
                    "
                  >
                    {{ a.status || "Pending" }}
                  </span>
                </td>
                <td class="actions-cell">
                  <button
                    class="btn btn-sm btn-accept"
                    @click="
                      router.push({
                        name: 'company-application',
                        params: { id: a.id },
                      })
                    "
                  >
                    View
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="empty-state">
          <p>No applications found.</p>
        </div>
      </div>

      <p v-if="apiErr" class="error-text">{{ apiErr }}</p>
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
.btn-nav {
  background: rgba(255, 255, 255, 0.05);
  color: #cbd5e1;
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 8px 20px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.85rem;
  cursor: pointer;
}
.btn-nav:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffffff;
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
.header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}
.section-title {
  font-size: 1.8rem;
  font-weight: 700;
  color: #ffffff;
}
.filter-select {
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  padding: 10px 14px;
  color: #ffffff;
  font-size: 0.9rem;
}
.filter-select:focus {
  outline: none;
  border-color: #38bdf8;
}

.table-container {
  overflow-x: auto;
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 12px;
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
}
.data-table tr:hover td {
  background: rgba(255, 255, 255, 0.02);
}
.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #64748b;
  border: 1px dashed rgba(255, 255, 255, 0.1);
  border-radius: 12px;
}
.actions-cell {
  display: flex;
  gap: 8px;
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
  background: rgba(52, 211, 153, 0.15);
  color: #6ee7b7;
}
.btn-accept:hover {
  background: rgba(52, 211, 153, 0.25);
}
.btn-reject {
  background: rgba(248, 113, 113, 0.15);
  color: #fca5a5;
}
.btn-reject:hover {
  background: rgba(248, 113, 113, 0.25);
}

.badge {
  font-size: 0.75rem;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 20px;
}
.badge-pending {
  background: rgba(251, 191, 36, 0.15);
  color: #fcd34d;
}
.badge-applied {
  background: rgba(56, 189, 248, 0.15);
  color: #7dd3fc;
}
.badge-shortlisted {
  background: rgba(52, 211, 153, 0.15);
  color: #6ee7b7;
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

.error-text {
  color: #f87171;
  font-size: 0.85rem;
  text-align: center;
  padding: 10px;
  margin-top: 20px;
}
.detail-card {
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 12px;
  padding: 24px;
}
.detail-row {
  display: flex;
  padding: 10px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}
.detail-label {
  width: 140px;
  font-weight: 600;
  color: #94a3b8;
  font-size: 0.85rem;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.detail-value {
  flex: 1;
  color: #e2e8f0;
}
.detail-actions {
  display: flex;
  gap: 12px;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
}
.inline-form {
  margin-top: 16px;
  padding: 16px;
  background: rgba(30, 41, 59, 0.4);
  border-radius: 8px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  align-items: center;
}
.inline-form h4 {
  width: 100%;
  margin: 0 0 8px;
  font-size: 0.95rem;
  color: #94a3b8;
}
.form-input {
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 6px;
  padding: 8px 12px;
  color: #e2e8f0;
  font-size: 0.85rem;
  flex: 1;
  min-width: 140px;
}
.form-input:focus {
  outline: none;
  border-color: #38bdf8;
}
</style>
