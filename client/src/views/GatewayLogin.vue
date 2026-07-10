<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useApi } from "../composables/useApi";

const router = useRouter();
const { post } = useApi();

const emailAddr = ref("");
const pwd = ref("");
const signinErr = ref(null);
// not used yet, maybe for "show password" toggle later
const pwdVisible = ref(false);

// maps backend role strings to frontend route names
// NOTE: if backend changes role names this breaks — update both sides
const routeMap = {
  student: "student-home",
  company: "company-home",
  admin: "admin-home",
};

// tries to sign the user in, saves token if ok
async function doSignin() {
  signinErr.value = null;

  // bail early if fields are blank — no point hitting the server
  const e = emailAddr.value?.trim();
  const p = pwd.value?.trim();
  if (!e || !p) {
    signinErr.value = "Need both email and password to continue";
    return;
  }

  // basic email check before sending — catches typos early
  if (!e.includes("@") || !e.includes(".")) {
    signinErr.value = "That doesn't look like a real email address";
    return;
  }

  const res = await post("/gateway/login", {
    email: e,
    password: p,
  });

  if (res) {
    // storing these in localStorage — not the safest but works for this project
    localStorage.setItem("token", res.access_token);
    localStorage.setItem("role", res.role);

    const targetRoute = routeMap[res.role];
    if (targetRoute) {
      router.push({ name: targetRoute });
    } else {
      // this shouldn't happen unless backend adds a new role we don't know about
      signinErr.value = `Unknown role "${res.role}" — contact admin`;
    }
  } else {
    // backend didn't return data — usually wrong creds or server down
    signinErr.value = "Sign in failed — check your credentials";
  }
}

// helper for debugging — can be removed later
function _dumpState() {
  console.log({ email: emailAddr.value, role: localStorage.getItem("role") });
}
</script>

<template>
  <div class="login-container">
    <div class="login-card">
      <h2 class="login-title">Sign In</h2>
      <p class="login-subtitle">Access your portal account</p>

      <form @submit.prevent="doSignin" class="login-form">
        <div class="form-field">
          <label for="login-email" class="form-label">Email Address</label>
          <input
            type="email"
            v-model="emailAddr"
            placeholder="name@domain.com"
            id="login-email"
            class="form-input"
            required
          />
        </div>
        <div class="form-field">
          <label for="login-pwd" class="form-label">Password</label>
          <input
            :type="pwdVisible ? 'text' : 'password'"
            v-model="pwd"
            placeholder="••••••••"
            id="login-pwd"
            class="form-input"
            required
          />
          <small class="field-hint" @click="pwdVisible = !pwdVisible">
            {{ pwdVisible ? "Hide" : "Show" }} password
          </small>
        </div>
        <div class="form-actions mt-4">
          <button type="submit" class="btn btn-login">Sign In</button>
          <button
            type="button"
            class="btn btn-back"
            @click="router.push({ name: 'home' })"
          >
            Back
          </button>
        </div>
      </form>

      <p v-if="signinErr" class="error-text">{{ signinErr }}</p>
    </div>
  </div>
</template>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: radial-gradient(circle at top right, #1e293b 0%, #0f172a 100%);
  padding: 20px;
}
.login-card {
  background: rgba(30, 41, 59, 0.7);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 20px;
  padding: 40px;
  max-width: 440px;
  width: 100%;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
}
.login-title {
  font-size: 2.2rem;
  font-weight: 700;
  color: #ffffff;
  margin-bottom: 5px;
  letter-spacing: -0.5px;
}
.login-subtitle {
  color: #94a3b8;
  font-size: 0.95rem;
  margin-bottom: 30px;
}
.login-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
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
}
.form-input:focus {
  outline: none;
  border-color: #38bdf8;
  box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.15);
}
.field-hint {
  color: #64748b;
  font-size: 0.75rem;
  cursor: pointer;
  text-align: right;
  margin-top: 2px;
}
.field-hint:hover {
  color: #94a3b8;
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
.btn-login {
  background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%);
  color: #ffffff;
}
.btn-login:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(14, 165, 233, 0.35);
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
</style>
