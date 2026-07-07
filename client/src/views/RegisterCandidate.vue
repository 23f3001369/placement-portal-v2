<script setup>
    import { ref } from 'vue'
    import { useRouter } from 'vue-router'
    import { useApi } from '../composables/useApi'

    const router = useRouter()
    const { post } = useApi()

    const form = ref({ name: '', email: '', password: '', gpa: '', department: '', grad_year: '' })
    const error = ref(null)
    const success = ref(null)

    async function register() {
        error.value = null
        const res = await post('/gateway/register/candidate', {
            ...form.value,
            gpa: parseFloat(form.value.gpa),
            grad_year: parseInt(form.value.grad_year)
        })
        if (res) {
            success.value = 'Registration successful! Redirecting to login...'
            setTimeout(() => router.push({ name: 'signin' }), 2000)
        } else {
            error.value = 'Registration failed'
        }
    }
</script>

<template>
    <div class="register-container">
        <div class="register-card">
            <h2 class="register-title">Candidate Register</h2>
            <p class="register-subtitle">Create a candidate profile to get started</p>

            <form @submit.prevent="register" class="register-form">
                <div class="form-row">
                    <div class="form-field">
                        <label class="form-label">Full Name</label>
                        <input v-model="form.name" type="text" placeholder="John Doe" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Email Address</label>
                        <input v-model="form.email" type="email" placeholder="john.doe@mail.com" class="form-input" required/>
                    </div>
                </div>
                <div class="form-row">
                    <div class="form-field">
                        <label class="form-label">Password</label>
                        <input v-model="form.password" type="password" placeholder="••••••••" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">GPA (e.g. 8.5)</label>
                        <input v-model="form.gpa" type="number" step="0.01" placeholder="0.0 - 10.0" class="form-input" required/>
                    </div>
                </div>
                <div class="form-row">
                    <div class="form-field">
                        <label class="form-label">Department</label>
                        <input v-model="form.department" type="text" placeholder="Computer Science" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Graduation Year</label>
                        <input v-model="form.grad_year" type="number" placeholder="2026" class="form-input" required/>
                    </div>
                </div>
                <div class="form-actions mt-4">
                    <button type="submit" class="btn btn-register">Sign Up</button>
                    <button type="button" class="btn btn-back" @click="router.push({name: 'home'})">Back</button>
                </div>
            </form>

            <p v-if="error" class="error-text">{{ error }}</p>
            <p v-if="success" class="success-text">{{ success }}</p>
        </div>
    </div>
</template>

<style scoped>
.register-container { display: flex; justify-content: center; align-items: center; min-height: 100vh; background: radial-gradient(circle at top right, #1e293b 0%, #0f172a 100%); padding: 40px 20px; }
.register-card { background: rgba(30, 41, 59, 0.7); backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 20px; padding: 40px; max-width: 600px; width: 100%; box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3); }
.register-title { font-size: 2.2rem; font-weight: 700; color: #ffffff; margin-bottom: 5px; letter-spacing: -0.5px; }
.register-subtitle { color: #94a3b8; font-size: 0.95rem; margin-bottom: 30px; }
.register-form { display: flex; flex-direction: column; gap: 20px; }
.form-row { display: flex; flex-direction: column; gap: 20px; }
@media (min-width: 576px) { .form-row { flex-direction: row; } .form-row > * { flex: 1; } }
.form-field { display: flex; flex-direction: column; gap: 8px; }
.form-label { color: #cbd5e1; font-size: 0.85rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }
.form-input { background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 10px; padding: 12px 16px; color: #ffffff; font-size: 0.95rem; transition: all 0.3s ease; width: 100%; }
.form-input:focus { outline: none; border-color: #38bdf8; box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.15); }
.form-actions { display: flex; gap: 12px; }
.btn { flex: 1; padding: 12px; font-size: 0.95rem; font-weight: 600; border-radius: 10px; border: none; cursor: pointer; transition: all 0.2s ease; }
.btn-register { background: linear-gradient(135deg, #10b981 0%, #059669 100%); color: #ffffff; }
.btn-register:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(16, 185, 129, 0.35); }
.btn-back { background: rgba(255, 255, 255, 0.05); color: #cbd5e1; border: 1px solid rgba(255, 255, 255, 0.1); }
.btn-back:hover { background: rgba(255, 255, 255, 0.1); color: #ffffff; }
.error-text { color: #f87171; font-size: 0.85rem; margin-top: 20px; text-align: center; background: rgba(248, 113, 113, 0.1); border: 1px solid rgba(248, 113, 113, 0.2); padding: 10px; border-radius: 8px; }
.success-text { color: #34d399; font-size: 0.85rem; margin-top: 20px; text-align: center; background: rgba(52, 211, 153, 0.1); border: 1px solid rgba(52, 211, 153, 0.2); padding: 10px; border-radius: 8px; }
</style>
