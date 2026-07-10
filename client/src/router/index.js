import { createRouter, createWebHistory } from 'vue-router'
import { setupGuard } from './guard'

// route config + role requirements
// meta.role is checked by the nav guard in guard.js
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        { path: '/', name: 'home', component: () => import('../views/WelcomeView.vue') },
        { path: '/auth/signin', name: 'signin', component: () => import('../views/GatewayLogin.vue') },
      { path: '/auth/signup/student', name: 'student-signup', component: () => import('../views/RegisterCandidate.vue') },
      { path: '/auth/signup/company', name: 'company-signup', component: () => import('../views/RegisterEmployer.vue') },
        { path: '/admin/overview', name: 'admin-home', component: () => import('../views/SuperAdminDashboard.vue'),
            meta: { requiresAuth: true, role: 'admin' } },
        { path: '/student/dashboard', name: 'student-home', component: () => import('../views/CandidateDashboard.vue'),
            meta: { requiresAuth: true, role: 'student' } },
        { path: '/company/dashboard', name: 'company-home', component: () => import('../views/EmployerDashboard.vue'),
            meta: { requiresAuth: true, role: 'company' } },
      { path: '/admin/firm/:id', name: 'admin-companies', component: () => import('../views/AdminEmployerView.vue'),
            meta: { requiresAuth: true, role: 'admin' } },
      { path: '/admin/opportunity/:id', name: 'admin-jobs', component: () => import('../views/AdminJobView.vue'),
            meta: { requiresAuth: true, role: 'admin' } },
        { path: '/admin/seeker/:id', name: 'admin-students', component: () => import('../views/AdminCandidateView.vue'),
            meta: { requiresAuth: true, role: 'admin' } },
        { path: '/admin/application/:id', name: 'admin-apps', component: () => import('../views/AdminApplicationView.vue'),
            meta: { requiresAuth: true, role: 'admin' } },
        { path: '/company/opportunity/:id', name: 'company-job', component: () => import('../views/EmployerJobView.vue'),
            meta: { requiresAuth: true, role: 'company' } },
      { path: '/company/applications', name: 'company-apps', component: () => import('../views/EmployerApplicationView.vue'),
            meta: { requiresAuth: true, role: 'company' } },
        { path: '/company/application/:id', name: 'company-application', component: () => import('../views/EmployerApplicationView.vue'),
            meta: { requiresAuth: true, role: 'company' } },
        { path: '/company/placement/:id', name: 'company-hire', component: () => import('../views/EmployerPlacementView.vue'),
            meta: { requiresAuth: true, role: 'company' } },
      { path: '/student/opportunity/:id', name: 'student-job', component: () => import('../views/CandidateJobView.vue'),
            meta: { requiresAuth: true, role: 'student' } },
        { path: '/student/applications', name: 'student-apps', component: () => import('../views/CandidateApplicationView.vue'),
            meta: { requiresAuth: true, role: 'student' } },
        { path: '/student/application/:id', name: 'student-application', component: () => import('../views/CandidateApplicationView.vue'),
            meta: { requiresAuth: true, role: 'student' } }
    ]
})

setupGuard(router)

export default router
