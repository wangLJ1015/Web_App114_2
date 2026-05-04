<template>
  <div class="page home-page">
    <header class="home-header">
      <p class="subtitle">The Book of Answer</p>
      <h1>答案之書</h1>
      <p class="description">
        寫下你的問題，讓答案之書替你翻開下一頁。
      </p>
    </header>

    <div class="home-layout">
      <aside class="home-sidebar">
        <section class="home-panel">
          <h2>熱門詢問</h2>

          <button
            v-for="topic in hotTopics"
            :key="topic"
            class="list-button"
            @click="question = topic"
          >
            {{ topic }}
          </button>
        </section>

        <section class="home-panel">
          <h2>歷史紀錄</h2>

          <p v-if="historyList.length === 0" class="empty-text">
            尚無紀錄
          </p>

          <button
            v-for="item in historyList"
            :key="item"
            class="list-button history-item"
            @click="question = item"
          >
            {{ item }}
          </button>
        </section>
      </aside>

      <main class="question-card">
        <div class="question-card-inner">
          <h2>請寫下你的問題</h2>
          <p>
            可以詢問課業、感情、人際關係、未來選擇，或任何你正在猶豫的事情。
          </p>

          <textarea
            v-model="question"
            placeholder="例如：我今天適合開始新計畫嗎？"
          ></textarea>

          <button
            class="primary-button"
            :disabled="loading"
            @click="submitQuestion"
          >
            {{ loading ? '書頁翻動中...' : '尋求解答' }}
          </button>

          <p v-if="error" class="error-text">
            {{ error }}
          </p>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { askQuestion } from '../services/api'
import { questionStore } from '../store/questionStore'

const router = useRouter()

const question = ref('')
const loading = ref(false)
const error = ref('')

const hotTopics = [
  '我今天適合開始新計畫嗎？',
  '這件事值得繼續堅持嗎？',
  '我該主動聯絡對方嗎？',
  '期末專案會順利嗎？',
  '我該相信自己的直覺嗎？'
]

const historyList = ref([])

async function submitQuestion() {
  if (question.value.trim() === '') {
    error.value = '請先輸入問題'
    return
  }

  error.value = ''
  loading.value = true

  try {
    questionStore.loading = true
    questionStore.question = question.value

    const result = await askQuestion(question.value)

    questionStore.answer = result.answer
    questionStore.explanation = result.explanation
    questionStore.category = result.category

    historyList.value.unshift(question.value)

    router.push('/book')
  } catch (err) {
    error.value = '目前無法取得解答，請稍後再試'
  } finally {
    loading.value = false
    questionStore.loading = false
  }
}
</script>