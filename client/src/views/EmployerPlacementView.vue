<script setup>
import { ref, onMounted } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useApi } from "../composables/useApi";
import { useAuth } from "../composables/useAuth";

// sponsor views hiring/hireDetail records
const router = useRouter();
const route = useRoute();
const { get, getBlob } = useApi();
const { logout } = useAuth();

const hireDetail = ref(null);
const hireList = ref([]);
const pageErr = ref(null);

onMounted(async () => {
  const id = parseInt(route.params.id);
  if (id) {
    const res = await get(`/employer/placement/${id}`);
    if (res) hireDetail.value = res;
    else pageErr.value = "Placement not found";
  } else {
    const res = await get("/employer/placements");
    if (res) hireList.value = res.hireData || res;
  }
});

async function downloadContract(seekerId) {
  const blob = await getBlob(`/employer/placement/${seekerId}/letter`);
  if (blob) {
    const url = window.URL.createObjectURL(
      new Blob([blob], { type: "application/pdf" }),
    );
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `contract_seeker_${seekerId}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  }
}

function signOut() {
  logout();
  router.push({ name: "home" });
}
</script>

<template>
  <div class="dashboard-wrapper">
    <nav class="top-bar">
      <h2 class="brand">Employer — Placements</h2>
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
      <div v-if="pageErr" class="empty-state">
        <p>{{ pageErr }}</p>
        <button
          class="btn btn-nav mt-2"
          @click="router.push({ name: 'company-home' })"
        >
          Back to Dashboard
        </button>
      </div>

      <div v-else-if="hireDetail">
        <button
          class="btn btn-nav mb-3"
          @click="router.push({ name: 'company-home' })"
        >
          &larr; Back to Dashboard
        </button>
        <h2 class="section-title">Placement Detail</h2>
        <div class="detail-card">
          <div class="detail-row">
            <span class="detail-label">Candidate:</span
            ><span class="detail-value">{{ hireDetail.candidate_name }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Email:</span
            ><span class="detail-value">{{
              hireDetail.candidate_email || "—"
            }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Job Title:</span
            ><span class="detail-value">{{ hireDetail.job_title }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Salary:</span
            ><span class="detail-value">{{
              hireDetail.salary?.toLocaleString() || "—"
            }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Joining Date:</span
            ><span class="detail-value">{{
              hireDetail.joining_date
                ? new Date(hireDetail.joining_date).toLocaleDateString()
                : "—"
            }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Placed On:</span
            ><span class="detail-value">{{
              hireDetail.hired_at
                ? new Date(hireDetail.hired_at).toLocaleDateString()
                : "—"
            }}</span>
          </div>
          <div class="detail-row" v-if="hireDetail.contract_file">
            <span class="detail-label">Contract:</span
            ><span class="detail-value">{{ hireDetail.contract_file }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">Offer Letter:</span>
            <span class="detail-value">
              <button
                class="btn btn-sm btn-offer"
                @click="downloadContract(hireDetail.candidate_id)"
              >
                Download PDF
              </button>
            </span>
          </div>
        </div>
      </div>

      <template v-else>
        <h2 class="section-title">Placement Records</h2>
        <div v-if="hireList.length === 0" class="empty-state">
          <p>
            No hireList found. Accepted applications will appear here as
            hireList.
          </p>
        </div>
        <div class="table-container" v-else>
          <table class="data-table">
            <thead>
              <tr>
                <th>Candidate</th>
                <th>Job Title</th>
                <th>Salary</th>
                <th>Placed On</th>
                <th>Offer Letter</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in hireList" :key="p.id">
                <td>{{ p.candidate_name || p.candidate_id }}</td>
                <td>{{ p.job_title || p.job_id }}</td>
                <td>{{ p.salary?.toLocaleString() || "—" }}</td>
                <td>
                  {{
                    p.hired_at ? new Date(p.hired_at).toLocaleDateString() : "—"
                  }}
                </td>
                <td>
                  <button
                    class="btn btn-sm btn-offer"
                    @click="downloadContract(p.candidate_id)"
                  >
                    Download PDF
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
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
  margin-bottom: 24px;
  color: #ffffff;
}
.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #64748b;
  border: 1px dashed rgba(255, 255, 255, 0.1);
  border-radius: 12px;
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
.btn-sm {
  padding: 6px 12px;
  font-size: 0.75rem;
  border-radius: 6px;
  font-weight: 600;
  border: none;
  cursor: pointer;
}
.btn-offer {
  background: rgba(139, 92, 246, 0.15);
  color: #c4b5fd;
}
.btn-offer:hover {
  background: rgba(139, 92, 246, 0.25);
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

.mt-2 {
  margin-top: 8px;
}
.mb-3 {
  margin-bottom: 16px;
}
</style>
