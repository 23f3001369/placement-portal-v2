<script setup>
import { ref, onMounted } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useApi } from "../composables/useApi";
import { useAuth } from "../composables/useAuth";

// seeker views a single job/opportunity detail and can apply
const router = useRouter();
const route = useRoute();
const { error: apiError, get, post } = useApi();
const { logout } = useAuth();

const oppRef = ref(null); // the job/opportunity we're looking at
const myEnrollments = ref([]); // all my existing applications — needed to check if already applied
const appSuccessMsg = ref(null);

// helper — formats date in a readable format
function _fmt(d) {
  if (!d) return "—";
  try {
    return new Date(d).toLocaleDateString("en-GB", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  } catch (_) {
    return d;
  }
}

onMounted(async () => {
  const id = route.params.id;
  const j = await get(`/candidate/jobs/${id}`, (d) => d.jobData || d);
  if (j) oppRef.value = Array.isArray(j) ? j[0] : j;
  // also fetch existing apps so we know if already applied
  const a = await get("/candidate/applications", (d) => d.appData || []);
  if (a) myEnrollments.value = a;
});

// checks whether the current user already applied to this job
function alreadyApplied(jobId) {
  return myEnrollments.value.some((a) => (a.job_id || a.vacancy_id) === jobId);
}

// submit an application for a job
async function applyToJob(jobId) {
  appSuccessMsg.value = null;
  if (alreadyApplied(jobId)) return; // should not happen since button is disabled, but safety check

  const res = await post(`/candidate/jobs/${jobId}/apply`, {});
  if (res) {
    appSuccessMsg.value =
      "Application sent! Check your dashboard for status updates.";
    // refresh the list so the button shows "Applied" immediately
    const a = await get("/candidate/applications", (d) => d.appData || []);
    if (a) myEnrollments.value = a;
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
      <h2 class="brand">Candidate — Jobs</h2>
      <div class="top-actions">
        <button
          class="btn btn-nav"
          @click="router.push({ name: 'student-home' })"
        >
          Dashboard
        </button>
        <button class="btn btn-logout" @click="signOut">Logout</button>
      </div>
    </nav>
    <div class="dashboard-body">
      <h2 class="section-title">Job Details</h2>

      <div v-if="appSuccessMsg" class="success-text">{{ appSuccessMsg }}</div>

      <div v-if="!oppRef" class="empty-state">
        <p>Loading job details...</p>
      </div>

      <div v-else class="job-detail">
        <div class="job-header">
          <h3 class="job-title">{{ oppRef.title }}</h3>
          <span class="job-type">{{ oppRef.job_type || "full-time" }}</span>
        </div>
        <p class="job-employer">
          <strong>Employer:</strong> {{ oppRef.employer_name || "Employer" }}
        </p>
        <p class="job-desc">
          <strong>Description:</strong>
          {{ oppRef.description || "No description provided." }}
        </p>
        <p class="job-skills">
          <strong>Required Skills:</strong>
          {{ oppRef.required_skills || "Not specified" }}
        </p>
        <p class="job-gpa">
          <strong>Minimum Required GPA:</strong>
          {{ oppRef.min_gpa || "Not specified" }}
        </p>
        <div class="job-meta">
          <span><strong>Deadline:</strong> {{ _fmt(oppRef.deadline) }}</span>
          <span><strong>Vacancies:</strong> {{ oppRef.vacancies || 1 }}</span>
          <span
            ><strong>Location:</strong>
            {{ oppRef.location || "Not specified" }}</span
          >
          <span
            ><strong>Salary:</strong>
            {{ oppRef.salary || "Not specified" }}</span
          >
        </div>
        <button
          class="btn btn-apply"
          :disabled="alreadyApplied(oppRef.id)"
          @click="applyToJob(oppRef.id)"
        >
          {{ alreadyApplied(oppRef.id) ? "Applied ✓" : "Apply Now" }}
        </button>
        <button
          class="btn btn-back"
          @click="router.push({ name: 'student-home' })"
        >
          Back to Dashboard
        </button>
      </div>

      <p v-if="apiError" class="error-text">{{ apiError }}</p>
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
.success-text {
  color: #34d399;
  font-size: 0.9rem;
  padding: 12px 16px;
  background: rgba(52, 211, 153, 0.1);
  border: 1px solid rgba(52, 211, 153, 0.2);
  border-radius: 8px;
  margin-bottom: 20px;
}
.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #64748b;
  border: 1px dashed rgba(255, 255, 255, 0.1);
  border-radius: 12px;
}
.job-detail {
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 12px;
  padding: 32px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-width: 800px;
}
.job-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}
.job-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #ffffff;
  margin: 0;
}
.job-type {
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  color: #38bdf8;
  background: rgba(56, 189, 248, 0.1);
  padding: 4px 10px;
  border-radius: 20px;
  white-space: nowrap;
}
.job-employer,
.job-desc,
.job-skills {
  font-size: 0.95rem;
  color: #cbd5e1;
  line-height: 1.6;
  margin: 0;
}
.job-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  font-size: 0.85rem;
  color: #94a3b8;
  padding: 12px 0;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}
.btn-apply {
  background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%);
  color: #ffffff;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.95rem;
  border: none;
  cursor: pointer;
  transition: all 0.2s;
  width: fit-content;
}
.btn-apply:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(14, 165, 233, 0.3);
}
.btn-apply:disabled {
  background: rgba(255, 255, 255, 0.1);
  color: #64748b;
  cursor: not-allowed;
}
.btn-back {
  background: rgba(255, 255, 255, 0.05);
  color: #cbd5e1;
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 10px 20px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.85rem;
  cursor: pointer;
  width: fit-content;
}
.btn-back:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffffff;
}
.error-text {
  color: #f87171;
  font-size: 0.85rem;
  text-align: center;
  padding: 10px;
  margin-top: 20px;
}
</style>
