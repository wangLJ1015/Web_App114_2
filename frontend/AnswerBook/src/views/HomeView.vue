<template>
  <div class="page">
    <h1>首頁</h1>

    <input
      v-model="question"
      placeholder="請輸入你想問的問題"
    />

    <button @click="goToBook">
      尋求解答
    </button>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const question = ref('')
const router = useRouter()

function goToBook() {
  if (question.value.trim() === '') {
    alert('請先輸入問題')
    return
  }

  router.push('/book')
}
</script>