/**
 * Axios HTTP client configured for the ncRNA backend API.
 * In dev mode, Vite proxies /api to the backend server.
 */
import axios from 'axios'

const client = axios.create({
  baseURL: '/api',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Response interceptor for error handling
client.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.detail || error.message || 'Unknown error'
    console.error(`API Error: ${message}`)
    return Promise.reject(error)
  },
)

export default client
