import { ref } from 'vue'
import api from '../services/api'

// common composable for all api calls
// handles loading/error/success state for any component
export function useApi() {
    const error = ref(null)
    const successMsg = ref(null)
    const loading = ref(false)
    const pending = ref(false)

    function clearMessages() {
        error.value = null
        successMsg.value = null
    }

    async function get(path, extractor) {
        loading.value = true
        error.value = null
        try {
            const res = await api.get(path)
            return extractor ? extractor(res.data) : res.data
        } catch (err) {
            error.value = err.response?.data?.error || 'Request failed'
            return null
        } finally {
            loading.value = false
        }
    }

    async function post(path, payload, extractor) {
        pending.value = true
        error.value = null
        try {
            const res = await api.post(path, payload)
            successMsg.value = extractor ? extractor(res.data) : res.data?.message || 'Success'
            return res.data
        } catch (err) {
            error.value = err.response?.data?.error || 'Request failed'
            return null
        } finally {
            pending.value = false
        }
    }

    async function patch(path, payload, extractor) {
        pending.value = true
        error.value = null
        try {
            const res = await api.patch(path, payload)
            successMsg.value = extractor ? extractor(res.data) : res.data?.message || 'Updated'
            return res.data
        } catch (err) {
            error.value = err.response?.data?.error || 'Request failed'
            return null
        } finally {
            pending.value = false
        }
    }

    async function getBlob(path) {
        loading.value = true
        error.value = null
        try {
            const res = await api.get(path, { responseType: 'blob' })
            return res.data
        } catch (err) {
            error.value = 'Failed to load file'
            return null
        } finally {
            loading.value = false
        }
    }

    function autoDismiss(timeout = 3000) {
        setTimeout(() => { successMsg.value = null }, timeout)
    }

    return { error, successMsg, loading, pending, clearMessages, get, post, patch, getBlob, autoDismiss }
}
