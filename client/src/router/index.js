import { createRouter, createWebHistory } from 'vue-router'
import { setupGuard } from './guard'

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        { path: '/', name: 'home', component: () => import('../views/WelcomeView.vue') },
        { path: '/auth/signin', name: 'signin', component: () => import('../views/GatewayLogin.vue') },
        { path: '/auth/signup/seeker', name: 'seeker-signup', component: () => import('../views/RegisterCandidate.vue') },
        { path: '/auth/signup/sponsor', name: 'sponsor-signup', component: () => import('../views/RegisterEmployer.vue') },
        { path: '/root/overview', name: 'root-home', component: () => import('../views/SuperAdminDashboard.vue'),
            meta: { requiresAuth: true, role: 'root' } },
        { path: '/seeker/dashboard', name: 'seeker-home', component: () => import('../views/CandidateDashboard.vue'),
            meta: { requiresAuth: true, role: 'seeker' } },
        { path: '/sponsor/dashboard', name: 'sponsor-home', component: () => import('../views/EmployerDashboard.vue'),
            meta: { requiresAuth: true, role: 'sponsor' } },
        { path: '/root/firm/:id', name: 'root-firms', component: () => import('../views/AdminEmployerView.vue'),
            meta: { requiresAuth: true, role: 'root' } },
        { path: '/root/opportunity/:id', name: 'root-opportunities', component: () => import('../views/AdminJobView.vue'),
            meta: { requiresAuth: true, role: 'root' } },
        { path: '/root/seeker/:id', name: 'root-seekers', component: () => import('../views/AdminCandidateView.vue'),
            meta: { requiresAuth: true, role: 'root' } },
        { path: '/root/application/:id', name: 'root-apps', component: () => import('../views/AdminApplicationView.vue'),
            meta: { requiresAuth: true, role: 'root' } },
        { path: '/sponsor/opportunity/:id', name: 'sponsor-opportunity', component: () => import('../views/EmployerJobView.vue'),
            meta: { requiresAuth: true, role: 'sponsor' } },
        { path: '/sponsor/applications', name: 'sponsor-apps', component: () => import('../views/EmployerApplicationView.vue'),
            meta: { requiresAuth: true, role: 'sponsor' } },
        { path: '/sponsor/application/:id', name: 'sponsor-request', component: () => import('../views/EmployerApplicationView.vue'),
            meta: { requiresAuth: true, role: 'sponsor' } },
        { path: '/sponsor/placement/:id', name: 'sponsor-placement', component: () => import('../views/EmployerPlacementView.vue'),
            meta: { requiresAuth: true, role: 'sponsor' } },
        { path: '/seeker/opportunity/:id', name: 'seeker-opportunity', component: () => import('../views/CandidateJobView.vue'),
            meta: { requiresAuth: true, role: 'seeker' } },
        { path: '/seeker/applications', name: 'seeker-apps', component: () => import('../views/CandidateApplicationView.vue'),
            meta: { requiresAuth: true, role: 'seeker' } },
        { path: '/seeker/application/:id', name: 'seeker-request', component: () => import('../views/CandidateApplicationView.vue'),
            meta: { requiresAuth: true, role: 'seeker' } }
    ]
})

setupGuard(router)

export default router
