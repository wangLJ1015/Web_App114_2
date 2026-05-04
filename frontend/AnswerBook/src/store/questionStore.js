import { reactive } from 'vue'

export const questionStore = reactive({
  question: '',
  answer: '',
  explanation: '',
  category: '',
  loading: false,
  error: ''
})