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
            :key="topic.category"
            class="list-button"
            @click="question = `我想問${topic.category}相關的事`"
          >
            {{ topic.category }}
          </button>
        </section>

        <section class="home-panel">
          <h2>歷史紀錄</h2>
          <p v-if="listError" class="empty-text">
            {{ listError }}
          </p>

          <p v-if="historyList.length === 0" class="empty-text">
            尚無紀錄
          </p>

          <button
            v-for="item in historyList"
            :key="item.history_id || item.question"
            class="list-button history-item"
            @click="question = item.question"
          >
            {{ item.question }}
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
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { askQuestion, getHistory, getHotTopics } from '../services/api'
import { questionStore } from '../store/questionStore'

const router = useRouter()

const question = ref('')
const loading = ref(false)
const error = ref('')
const listError = ref('')

const hotTopics = ref([])
const historyList = ref([])

async function loadHomeLists() {
  listError.value = ''
  try {
    const [topicData, historyData] = await Promise.all([
      getHotTopics(5),
      getHistory(10)
    ])
    hotTopics.value = topicData
    historyList.value = historyData
  } catch (err) {
    listError.value = '熱門詢問與歷史紀錄暫時無法載入'
    hotTopics.value = []
    historyList.value = []
  }
}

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

    historyList.value.unshift({
      question: question.value,
      category: result.category
    })
    if (historyList.value.length > 10) {
      historyList.value = historyList.value.slice(0, 10)
    }

    router.push('/book')
  } catch (err) {
    error.value = '目前無法取得解答，請稍後再試'
  } finally {
    loading.value = false
    questionStore.loading = false
  }
}

onMounted(() => {
  loadHomeLists()
})
</script>