<template>
  <div class="page home-page">
    <h1>The Book of Answer</h1>

    <div class="home-layout">
      <aside class="sidebar">
        <section class="panel">
          <h2>熱門詢問</h2>
          <button
            v-for="topic in hotTopics"
            :key="topic"
            class="topic-button"
            @click="question = topic"
          >
            {{ topic }}
          </button>
        </section>

        <section class="panel">
          <h2>歷史紀錄</h2>
          <p v-if="historyList.length === 0">尚無紀錄</p>
          <button
            v-for="item in historyList"
            :key="item"
            class="history-button"
            @click="question = item"
          >
            {{ item }}
          </button>
        </section>
      </aside>

      <main class="question-area">
        <h2>請寫下你的問題</h2>

        <textarea
          v-model="question"
          placeholder="例如：我今天適合開始新計畫嗎？"
        ></textarea>

        <button :disabled="loading" @click="submitQuestion">
          {{ loading ? '尋找答案中...' : '尋求解答' }}
        </button>

        <p v-if="error" class="error-text">{{ error }}</p>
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
  '期末專案會順利嗎？'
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