<template>
  <div class="page home-page">
    <header class="home-header">
      <p class="subtitle">The Book of Answers</p>
      <h1>解答之書</h1>
      <p class="description">
        寫下你的問題，讓解答之書替你指引方向...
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
            :key="item.id"
            class="list-button history-item"
            @click="openHistoryItem(item)"
          >
            {{ item.question }}
          </button>
        </section>
      </aside>

      <main class="question-card">
        <div class="question-card-inner">
          <h2>請寫下你的問題</h2>
          <p>
            可以是課業、感情、人際關係、未來選擇...或任何你正在猶豫的事情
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
import { askQuestion, getHotTopics } from '../services/api'
import { getRecent, prependEntry } from '../services/localHistory'
import { questionStore } from '../store/questionStore'

const router = useRouter()

const question = ref('')
const loading = ref(false)
const error = ref('')
const listError = ref('')

const hotTopics = ref([])
const historyList = ref([])

function refreshLocalHistory() {
  historyList.value = getRecent(10)
}

async function loadHomeLists() {
  listError.value = ''
  refreshLocalHistory()
  try {
    hotTopics.value = await getHotTopics(5)
  } catch (err) {
    listError.value = '熱門詢問暫時無法載入'
    hotTopics.value = []
  }
}

function openHistoryItem(item) {
  question.value = ''
  questionStore.question = item.question
  questionStore.answer = item.answer
  questionStore.explanation = item.explanation
  questionStore.category = item.category
  questionStore.error = ''
  router.push('/result')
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

    prependEntry({
      question: question.value,
      answer: result.answer,
      explanation: result.explanation,
      category: result.category
    })
    refreshLocalHistory()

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