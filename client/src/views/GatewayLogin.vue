<script setup>
    import { ref } from 'vue'
    import { useRouter } from 'vue-router'
    import { useApi } from '../composables/useApi'

    const router = useRouter()
    const { post } = useApi()

    const email = ref('')
    const password = ref('')
    const error = ref(null)

    async function login() {
        error.value = null
        const res = await post('/gateway/login', {
            email: email.value,
            password: password.value
        })
        if (res) {
            localStorage.setItem('token', res.access_token)
            localStorage.setItem('role', res.role)

            const targets = {
                seeker: 'seeker-home',
                sponsor: 'sponsor-home',
                root: 'root-home'
            }
            const route = targets[res.role]
            if (route) router.push({ name: route })
            else error.value = 'Invalid user role'
        } else {
            error.value = 'Login failed'
        }
    }
</script>

<template>
    <div class="login-container">
        <div class="login-card">
            <h2 class="login-title">Sign In</h2>
            <p class="login-subtitle">Access your portal account</p>

            <form @submit.prevent="login" class="login-form">
                <div class="form-field">
                    <label for="email" class="form-label">Email Address</label>
                    <input type="email" v-model="email" placeholder="name@domain.com" id="email" class="form-input" required/>
                </div>
                <div class="form-field">
                    <label for="password" class="form-label">Password</label>
                    <input type="password" v-model="password" placeholder="••••••••" id="password" class="form-input" required/>
                </div>
                <div class="form-actions mt-4">
                    <button type="submit" class="btn btn-login">Sign In</button>
                    <button type="button" class="btn btn-back" @click="router.push({name: 'home'})">Back</button>
                </div>
            </form>

            <p v-if="error" class="error-text">{{ error }}</p>
        </div>
    </div>
</template>

<style scoped>
.login-container { display: flex; justify-content: center; align-items: center; min-height: 100vh; background: radial-gradient(circle at top right, #1e293b 0%, #0f172a 100%); padding: 20px; }
.login-card { background: rgba(30, 41, 59, 0.7); backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 20px; padding: 40px; max-width: 440px; width: 100%; box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3); }
.login-title { font-size: 2.2rem; font-weight: 700; color: #ffffff; margin-bottom: 5px; letter-spacing: -0.5px; }
.login-subtitle { color: #94a3b8; font-size: 0.95rem; margin-bottom: 30px; }
.login-form { display: flex; flex-direction: column; gap: 20px; }
.form-field { display: flex; flex-direction: column; gap: 8px; }
.form-label { color: #cbd5e1; font-size: 0.85rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }
.form-input { background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 10px; padding: 12px 16px; color: #ffffff; font-size: 0.95rem; transition: all 0.3s ease; }
.form-input:focus { outline: none; border-color: #38bdf8; box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.15); }
.form-actions { display: flex; gap: 12px; }
.btn { flex: 1; padding: 12px; font-size: 0.95rem; font-weight: 600; border-radius: 10px; border: none; cursor: pointer; transition: all 0.2s ease; }
.btn-login { background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%); color: #ffffff; }
.btn-login:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(14, 165, 233, 0.35); }
.btn-back { background: rgba(255, 255, 255, 0.05); color: #cbd5e1; border: 1px solid rgba(255, 255, 255, 0.1); }
.btn-back:hover { background: rgba(255, 255, 255, 0.1); color: #ffffff; }
.error-text { color: #f87171; font-size: 0.85rem; margin-top: 20px; text-align: center; background: rgba(248, 113, 113, 0.1); border: 1px solid rgba(248, 113, 113, 0.2); padding: 10px; border-radius: 8px; }
</style>
