import { reactive } from 'vue'
import api from './api'

export const authState = reactive({
  user: null,
  isAuthenticated: false,
  loading: true,
})

function setUser(payload) {
  authState.user = payload
  authState.isAuthenticated = Boolean(payload)
}

function errorMessage(error, fallback) {
  return error?.response?.data?.detail || error?.response?.data?.error || fallback
}

export async function checkAuth() {
  authState.loading = true
  try {
    const response = await api.get('/users/me')
    if (response.data?.error) {
      setUser(null)
    } else {
      setUser(response.data)
    }
  } catch {
    setUser(null)
  } finally {
    authState.loading = false
  }
}

export async function login(email, password) {
  try {
    const response = await api.post('/users/login', { email, password })
    setUser(response.data)
    return { success: true, user: response.data }
  } catch (error) {
    return { success: false, error: errorMessage(error, 'Login failed') }
  }
}

export async function registerUser(payload) {
  try {
    const response = await api.post('/users/register', payload)
    setUser(response.data)
    return { success: true, user: response.data }
  } catch (error) {
    return { success: false, error: errorMessage(error, 'Registration failed') }
  }
}

export async function requestPasswordReset(email) {
  try {
    const response = await api.post('/users/password-reset/request', { email })
    return { success: true, message: response.data.message }
  } catch (error) {
    return { success: false, error: errorMessage(error, 'Password reset failed') }
  }
}

export async function confirmPasswordReset(uid, token, newPassword) {
  try {
    const response = await api.post('/users/password-reset/confirm', {
      uid,
      token,
      new_password: newPassword,
    })
    return { success: true, message: response.data.message }
  } catch (error) {
    return { success: false, error: errorMessage(error, 'Password reset failed') }
  }
}

export async function logout() {
  try {
    await api.post('/users/logout')
  } finally {
    setUser(null)
  }
}
