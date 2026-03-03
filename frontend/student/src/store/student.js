import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useStudentStore = defineStore('student', () => {
  const id = ref(parseInt(localStorage.getItem('student_id') || '0'))
  const name = ref(localStorage.getItem('student_name') || '')
  const studentNo = ref(localStorage.getItem('student_no') || '')
  const grade = ref(localStorage.getItem('student_grade') || '')
  const className = ref(localStorage.getItem('student_class') || '')
  const token = ref(localStorage.getItem('student_token') || '')

  const isLoggedIn = computed(() => !!id.value)
  // 教师组学生：班级为空
  const isTeacherGroup = computed(() => !className.value)

  function setStudent(data) {
    id.value = data.id
    name.value = data.name
    studentNo.value = data.student_no
    grade.value = data.grade
    className.value = data.class_name
    localStorage.setItem('student_id', data.id)
    localStorage.setItem('student_name', data.name)
    localStorage.setItem('student_no', data.student_no)
    localStorage.setItem('student_grade', data.grade)
    localStorage.setItem('student_class', data.class_name)
    if (data.token) {
      token.value = data.token
      localStorage.setItem('student_token', data.token)
    }
  }

  function logout() {
    id.value = 0
    name.value = ''
    studentNo.value = ''
    grade.value = ''
    className.value = ''
    localStorage.removeItem('student_id')
    localStorage.removeItem('student_name')
    localStorage.removeItem('student_no')
    localStorage.removeItem('student_grade')
    localStorage.removeItem('student_class')
    token.value = ''
    localStorage.removeItem('student_token')
  }

  return { id, name, studentNo, grade, className, token, isLoggedIn, isTeacherGroup, setStudent, logout }
})
