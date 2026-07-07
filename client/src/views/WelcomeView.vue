<script setup>
    import { useRouter } from 'vue-router'

    const router = useRouter()
</script>

<template>
    <div class="landing">
        <div class="landing-overlay"></div>
        <div class="landing-content">
            <h1 class="landing-title">Placement Portal</h1>
            <p class="landing-subtitle">Connecting talent with opportunity</p>
            <div class="landing-actions">
                <button class="btn btn-primary" @click="router.push({name: 'signin'})">Sign In</button>
                <button class="btn btn-outline" @click="router.push({name: 'home'})">Learn More</button>
            </div>
            <div class="register-links">
                <span class="register-label">New user?</span>
                <button class="link-btn" @click="router.push({name: 'seeker-signup'})">Candidate Registration</button>
                <button class="link-btn" @click="router.push({name: 'sponsor-signup'})">Employer Registration</button>
            </div>
        </div>
    </div>
</template>

<style scoped>
.landing { position: relative; min-height: 100vh; display: flex; align-items: center; justify-content: center; background: radial-gradient(circle at top right, #1e293b 0%, #0f172a 100%); overflow: hidden; }
.landing-overlay { position: absolute; inset: 0; background: url('data:image/svg+xml,<svg viewBox="0 0 800 800" xmlns="http://www.w3.org/2000/svg"><circle cx="600" cy="200" r="300" fill="%233b82f6" opacity="0.08"/><circle cx="200" cy="600" r="250" fill="%230ea5e9" opacity="0.06"/></svg>') no-repeat center; pointer-events: none; }
.landing-content { position: relative; text-align: center; padding: 40px; }
.landing-title { font-size: 4rem; font-weight: 800; background: linear-gradient(135deg, #f8fafc 0%, #94a3b8 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; letter-spacing: -2px; margin-bottom: 8px; }
.landing-subtitle { color: #64748b; font-size: 1.3rem; margin-bottom: 40px; font-weight: 300; }
.landing-actions { display: flex; gap: 16px; justify-content: center; margin-bottom: 30px; }
.btn { padding: 14px 32px; font-size: 1rem; font-weight: 600; border-radius: 12px; border: none; cursor: pointer; transition: all 0.3s ease; letter-spacing: 0.3px; }
.btn-primary { background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%); color: #ffffff; box-shadow: 0 4px 14px rgba(14, 165, 233, 0.3); }
.btn-primary:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(14, 165, 233, 0.4); }
.btn-outline { background: rgba(255, 255, 255, 0.05); color: #94a3b8; border: 1px solid rgba(255, 255, 255, 0.15); }
.btn-outline:hover { background: rgba(255, 255, 255, 0.1); color: #ffffff; }
.register-links { display: flex; gap: 12px; justify-content: center; align-items: center; flex-wrap: wrap; color: #64748b; font-size: 0.9rem; }
.link-btn { background: none; border: none; color: #38bdf8; cursor: pointer; font-size: 0.9rem; font-weight: 500; padding: 4px 8px; transition: color 0.2s; }
.link-btn:hover { color: #7dd3fc; text-decoration: underline; }
</style>
