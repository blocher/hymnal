import { reactive } from 'vue'
import api from './api'

export const authState = reactive({
  user: null,
  isAuthenticated: false,
  loading: true,
})

export async function checkAuth() {
  authState.loading = true
  try {
    const res = await api.get('/users/me')
    if (res.data && !res.data.error) {
      authState.user = res.data
      authState.isAuthenticated = true
    } else {
      authState.user = null
      authState.isAuthenticated = false
    }
  } catch (err) {
    authState.user = null
    authState.isAuthenticated = false
  } finally {
    authState.loading = false
  }
}

export async function login(email, password) {
  const res = await api.post('/users/login', { email, password })
  if (res.data && !res.data.error) {
    authState.user = res.data
    authState.isAuthenticated = true
    return { success: true }
  }
  return { success: false, error: res.data.error || 'Login failed' }
}

export async function logout() {
  await api.post('/users/logout')
  authState.user = null
  authState.isAuthenticated = false
}
