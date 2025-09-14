import { create } from 'zustand'
import { api } from '../lib/api'

interface User {
  id: string
  username: string
  email: string
  full_name: string
  role: string
  is_active: boolean
  created_at: string
}

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  login: (username: string, password: string) => Promise<void>
  logout: () => void
  setUser: (user: User) => void
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  isAuthenticated: false,

  login: async (username: string, password: string) => {
    try {
      const response = await api.post('/auth/login', {
        username,
        password,
      })

      const { access_token, user } = response.data
      
      set({
        user,
        token: access_token,
        isAuthenticated: true,
      })

      // Set the token for future requests
      api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
      
      // Store in localStorage
      localStorage.setItem('auth-token', access_token)
      localStorage.setItem('auth-user', JSON.stringify(user))
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Login failed')
    }
  },

  logout: () => {
    set({
      user: null,
      token: null,
      isAuthenticated: false,
    })
    
    // Remove token from API defaults
    delete api.defaults.headers.common['Authorization']
    
    // Clear localStorage
    localStorage.removeItem('auth-token')
    localStorage.removeItem('auth-user')
  },

  setUser: (user: User) => {
    set({ user })
  },
}))

// Initialize auth state from localStorage
const initializeAuth = () => {
  const token = localStorage.getItem('auth-token')
  const userStr = localStorage.getItem('auth-user')
  
  if (token && userStr) {
    try {
      const user = JSON.parse(userStr)
      useAuthStore.setState({
        user,
        token,
        isAuthenticated: true,
      })
      api.defaults.headers.common['Authorization'] = `Bearer ${token}`
    } catch (error) {
      console.error('Error parsing stored user data:', error)
      localStorage.removeItem('auth-token')
      localStorage.removeItem('auth-user')
    }
  }
}

// Initialize on module load
initializeAuth()