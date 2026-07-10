import { computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api'

// auth helpers — reads token and role from localStorage
export function useAuth() {
    const router = useRouter()

    const token = computed(() => localStorage.getItem('token'))
    const role = computed(() => localStorage.getItem('role'))
    const isLoggedIn = computed(() => !!token.value)

    function logout() {
        localStorage.removeItem('token')
        localStorage.removeItem('role')
        delete api.defaults.headers.common.Authorization
        router.push({ name: 'signin' })
    }

    return { token, role, isLoggedIn, logout }
}
