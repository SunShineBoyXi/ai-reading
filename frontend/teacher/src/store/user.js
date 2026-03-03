import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userId = ref(parseInt(localStorage.getItem('userId') || '0'))
  const name = ref(localStorage.getItem('name') || '')
  const role = ref(parseInt(localStorage.getItem('role') || '2'))

  function setUser(data) {
    token.value = data.access_token
    userId.value = data.user_id
    name.value = data.name
    role.value = data.role
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('userId', data.user_id)
    localStorage.setItem('name', data.name)
    localStorage.setItem('role', data.role)
  }

  function logout() {
    token.value = ''
    userId.value = 0
    name.value = ''
    role.value = 2
    localStorage.removeItem('token')
    localStorage.removeItem('userId')
    localStorage.removeItem('name')
    localStorage.removeItem('role')
  }

  const isAdmin = () => role.value <= 1
  const isSuperAdmin = () => role.value === 0

  return { token, userId, name, role, setUser, logout, isAdmin, isSuperAdmin }
})
