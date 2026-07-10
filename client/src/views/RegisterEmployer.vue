<script setup>
    import { ref } from 'vue'
    import { useRouter } from 'vue-router'
    import { useApi } from '../composables/useApi'

    const router = useRouter()
    const { post } = useApi()

    // form fields for employer registration — matches backend model
    const firmReg = ref({
        name: '', email: '', password: '',
        contact_email: '', industry: '', about: ''
    })
    const regErr = ref(null)
    const regOk = ref(null)

    // minimal password check — backend does the real validation
    const MIN_PWD_LEN = 6

    // submits the employer registration for admin approval
    // admin needs to approve before they can log in
    async function submitFirmReg() {
        regErr.value = null

        // front-end sanity checks before sending to server
        const f = firmReg.value
        if (!f.name?.trim()) {
            regErr.value = 'Please enter the employer/recruiter name'
            return
        }
        if (!f.email?.includes('@')) {
            regErr.value = 'Enter a valid corporate email address'
            return
        }
        if (!f.password || f.password.length < MIN_PWD_LEN) {
            regErr.value = `Password must be at least ${MIN_PWD_LEN} characters`
            return
        }
        if (!f.contact_email?.includes('@')) {
            regErr.value = 'HR/contact email seems invalid'
            return
        }

        const res = await post('/gateway/register/employer', {
            name: f.name.trim(),
            email: f.email.trim().toLowerCase(),
            password: f.password,
            contact_email: f.contact_email.trim().toLowerCase(),
            industry: f.industry?.trim() || '',
            about: f.about?.trim() || ''
        })

        if (res) {
            regOk.value = 'Registration submitted! Wait for admin approval before signing in.'
            // redirect after delay so user sees the success message
            setTimeout(() => router.push({ name: 'signin' }), 3500)
        } else {
            regErr.value = 'Registration failed — maybe this email is already registered?'
        }
    }
</script>

<template>
    <div class="register-container">
        <div class="register-card">
            <h2 class="register-title">Employer Register</h2>
            <p class="register-subtitle">Register your organization to hire top candidates</p>

            <form @submit.prevent="submitFirmReg" class="register-form">
                <div class="form-row">
                    <div class="form-field">
                        <label class="form-label">Employer / Recruiter Name</label>
                        <input v-model="firmReg.name" type="text" placeholder="Acme Inc." class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Corporate Email (Login)</label>
                        <input v-model="firmReg.email" type="email" placeholder="hr@acme.com" class="form-input" required/>
                    </div>
                </div>
                <div class="form-row">
                    <div class="form-field">
                        <label class="form-label">Password</label>
                        <input v-model="firmReg.password" type="password" placeholder="••••••••" class="form-input" required/>
                    </div>
                    <div class="form-field">
                        <label class="form-label">Contact / HR Email</label>
                        <input v-model="firmReg.contact_email" type="email" placeholder="contact@acme.com" class="form-input" required/>
                    </div>
                </div>
                <div class="form-field">
                    <label class="form-label">Industry Sector</label>
                    <input v-model="firmReg.industry" type="text" placeholder="Technology, Healthcare, Finance, etc." class="form-input" required/>
                </div>
                <div class="form-field">
                    <label class="form-label">About the Employer</label>
                    <textarea v-model="firmReg.about" placeholder="Describe your employer's mission, values, and work culture..." class="form-input" rows="4" required></textarea>
                </div>
                <div class="form-actions mt-4">
                    <button type="submit" class="btn btn-register">Request Registration</button>
                    <button type="button" class="btn btn-back" @click="router.push({name: 'home'})">Back</button>
                </div>
            </form>

            <p v-if="regErr" class="error-text">{{ regErr }}</p>
            <p v-if="regOk" class="success-text">{{ regOk }}</p>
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
.btn-register { background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%); color: #ffffff; }
.btn-register:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(245, 158, 11, 0.35); }
.btn-back { background: rgba(255, 255, 255, 0.05); color: #cbd5e1; border: 1px solid rgba(255, 255, 255, 0.1); }
.btn-back:hover { background: rgba(255, 255, 255, 0.1); color: #ffffff; }
.error-text { color: #f87171; font-size: 0.85rem; margin-top: 20px; text-align: center; background: rgba(248, 113, 113, 0.1); border: 1px solid rgba(248, 113, 113, 0.2); padding: 10px; border-radius: 8px; }
.success-text { color: #34d399; font-size: 0.85rem; margin-top: 20px; text-align: center; background: rgba(52, 211, 153, 0.1); border: 1px solid rgba(52, 211, 153, 0.2); padding: 10px; border-radius: 8px; }
</style>
