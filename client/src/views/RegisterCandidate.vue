<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useApi } from "../composables/useApi";

const router = useRouter();
const { post } = useApi();

// student registration form — mirrors backend seeker model
const stdForm = ref({
  name: "",
  email: "",
  password: "",
  gpa: "",
  department: "",
  grad_year: "",
});
const regErr = ref(null);
const regOk = ref(null);

// common dept names — used for validation hint
// TODO: fetch these from backend instead of hardcoding
const KNOWN_DEPS = ["CSE", "IT", "ECE", "EEE", "ME", "CE", "AIML", "CS"];

// try to register a new student account
// redirects to login page on success
async function doStudentReg() {
  regErr.value = null;
  const f = stdForm.value;

  // quick field checks
  if (!f.name?.trim()) {
    regErr.value = "Name is required";
    return;
  }
  if (!f.email?.includes("@")) {
    regErr.value = "Enter a valid email address";
    return;
  }
  if (!f.password || f.password.length < 6) {
    regErr.value = "Password needs at least 6 characters";
    return;
  }

  const gpaVal = parseFloat(f.gpa);
  if (isNaN(gpaVal) || gpaVal < 0 || gpaVal > 10) {
    regErr.value = "GPA must be between 0 and 10";
    return;
  }

  const yr = parseInt(f.grad_year);
  const currYr = new Date().getFullYear();
  if (isNaN(yr) || yr < currYr - 1 || yr > currYr + 6) {
    regErr.value = `Graduation year should be between ${currYr - 1} and ${currYr + 6}`;
    return;
  }

  const payload = {
    name: f.name.trim(),
    email: f.email.trim().toLowerCase(),
    password: f.password,
    gpa: gpaVal,
    department: f.department?.trim() || "",
    grad_year: yr,
  };

  const res = await post("/gateway/register/candidate", payload);
  if (res) {
    regOk.value = "Account created! Redirecting to login...";
    setTimeout(() => router.push({ name: "signin" }), 2000);
  } else {
    regErr.value = "Registration failed — email might already be taken";
  }
}
</script>

<template>
  <div class="register-container">
    <div class="register-card">
      <h2 class="register-title">Student Registration</h2>
      <p class="register-subtitle">
        Create your profile to apply for placements
      </p>

      <form @submit.prevent="doStudentReg" class="register-form">
        <div class="form-row">
          <div class="form-field">
            <label class="form-label">Full Name</label>
            <input
              v-model="stdForm.name"
              type="text"
              placeholder="e.g. Tony Stark"
              class="form-input"
              required
            />
          </div>
          <div class="form-field">
            <label class="form-label">Email Address</label>
            <input
              v-model="stdForm.email"
              type="email"
              placeholder="jarvis@mail.com"
              class="form-input"
              required
            />
          </div>
        </div>
        <div class="form-row">
          <div class="form-field">
            <label class="form-label">Password</label>
            <input
              v-model="stdForm.password"
              type="password"
              placeholder="min 6 chars"
              class="form-input"
              required
            />
          </div>
          <div class="form-field">
            <label class="form-label">GPA (0.0 — 10.0)</label>
            <input
              v-model="stdForm.gpa"
              type="number"
              step="0.01"
              min="0"
              max="10"
              placeholder="e.g. 8.5"
              class="form-input"
              required
            />
          </div>
        </div>
        <div class="form-row">
          <div class="form-field">
            <label class="form-label">Department</label>
            <input
              v-model="stdForm.department"
              type="text"
              placeholder="e.g. CSE, IT, ECE"
              class="form-input"
              required
            />
          </div>
          <div class="form-field">
            <label class="form-label">Grad Year</label>
            <input
              v-model="stdForm.grad_year"
              type="number"
              min="2024"
              max="2032"
              placeholder="e.g. 2026"
              class="form-input"
              required
            />
          </div>
        </div>
        <div class="form-actions mt-4">
          <button type="submit" class="btn btn-register">Create Account</button>
          <button
            type="button"
            class="btn btn-back"
            @click="router.push({ name: 'home' })"
          >
            Back
          </button>
        </div>
      </form>

      <p v-if="regErr" class="error-text">{{ regErr }}</p>
      <p v-if="regOk" class="success-text">{{ regOk }}</p>
    </div>
  </div>
</template>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: radial-gradient(circle at top right, #1e293b 0%, #0f172a 100%);
  padding: 40px 20px;
}
.register-card {
  background: rgba(30, 41, 59, 0.7);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 20px;
  padding: 40px;
  max-width: 600px;
  width: 100%;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
}
.register-title {
  font-size: 2.2rem;
  font-weight: 700;
  color: #ffffff;
  margin-bottom: 5px;
  letter-spacing: -0.5px;
}
.register-subtitle {
  color: #94a3b8;
  font-size: 0.95rem;
  margin-bottom: 30px;
}
.register-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.form-row {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
@media (min-width: 576px) {
  .form-row {
    flex-direction: row;
  }
  .form-row > * {
    flex: 1;
  }
}
.form-field {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.form-label {
  color: #cbd5e1;
  font-size: 0.85rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.form-input {
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  padding: 12px 16px;
  color: #ffffff;
  font-size: 0.95rem;
  transition: all 0.3s ease;
  width: 100%;
}
.form-input:focus {
  outline: none;
  border-color: #38bdf8;
  box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.15);
}
.form-actions {
  display: flex;
  gap: 12px;
}
.btn {
  flex: 1;
  padding: 12px;
  font-size: 0.95rem;
  font-weight: 600;
  border-radius: 10px;
  border: none;
  cursor: pointer;
  transition: all 0.2s ease;
}
.btn-register {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  color: #ffffff;
}
.btn-register:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.35);
}
.btn-back {
  background: rgba(255, 255, 255, 0.05);
  color: #cbd5e1;
  border: 1px solid rgba(255, 255, 255, 0.1);
}
.btn-back:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffffff;
}
.error-text {
  color: #f87171;
  font-size: 0.85rem;
  margin-top: 20px;
  text-align: center;
  background: rgba(248, 113, 113, 0.1);
  border: 1px solid rgba(248, 113, 113, 0.2);
  padding: 10px;
  border-radius: 8px;
}
.success-text {
  color: #34d399;
  font-size: 0.85rem;
  margin-top: 20px;
  text-align: center;
  background: rgba(52, 211, 153, 0.1);
  border: 1px solid rgba(52, 211, 153, 0.2);
  padding: 10px;
  border-radius: 8px;
}
</style>
