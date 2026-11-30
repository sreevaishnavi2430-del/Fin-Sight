import axios from 'axios'

// Route API calls through the same origin in development and production.
const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || '/api' })
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('finsight-token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})
export default api
