<template>
  <div class="page book-page">
    <h1>{{ loading ? '解答之書正在翻動...' : '解答之書停留在了某一頁' }}</h1>
    
    <div class="book-animation">
      <div class="book-cover"></div>
      <div class="book-page-right" :class="{ turning: loading }">
        <div class="page-front"></div>
        <div class="page-back"></div>
      </div>
    </div>
    
    <p class="book-hint">
      {{ loading ? '即將揭曉謎底...' : '命運的解答已浮現' }}
    </p>
    
    <button :disabled="loading" @click="goToResult">
      {{ loading ? '正在感應...' : '查看解答' }}
    </button>
    
    <p v-if="error" class="error-text" style="color: #ff6b6b; margin-top: 15px;">
      {{ error }}
    </p>
    <button v-if="error" @click="router.push('/home')" style="margin-top: 10px;">
      返回重試
    </button>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { askQuestion } from '../services/api'
import { prependEntry } from '../services/localHistory'
import { questionStore } from '../store/questionStore'

const router = useRouter()
const loading = ref(true)
const error = ref('')

function goToResult() {
  router.push('/result')
}

onMounted(async () => {
  if (!questionStore.question) {
    router.push('/home')
    return
  }

  try {
    loading.value = true
    error.value = ''
    
    const result = await askQuestion(questionStore.question)
    
    questionStore.answer = result.answer
    questionStore.explanation = result.explanation
    questionStore.category = result.category
    
    prependEntry({
      question: questionStore.question,
      answer: result.answer,
      explanation: result.explanation,
      category: result.category
    })
    
  } catch (err) {
    error.value = '感應中斷，無法取得解答，請稍後再試。'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>