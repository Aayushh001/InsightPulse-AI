
import axios from 'axios'

export const api = axios.create({
  baseURL: '',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const checkApiHealth = async () => {
  const response = await api.get('/health/db')
  return response.data
}
