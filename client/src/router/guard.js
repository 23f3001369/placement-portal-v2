export function setupGuard(router) {
    router.beforeEach((to, from, next) => {
        const token = localStorage.getItem('token')
            const role = localStorage.getItem('role')

        if (to.meta.requiresAuth) {
            if (!token) {
                next({ name: 'signin' })
                return
            }
            if (to.meta.role !== role) {
                next({ name: 'signin' })
                return
            }
        }
        next()
    })
}
