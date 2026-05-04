<template>
  <div class="page book-page">
    <h1>答案之書正在翻動...</h1>

    <div class="book-animation">
      <div class="book-cover"></div>
      <div class="book-page-left"></div>
      <div class="book-page-right turning"></div>
    </div>

    <p class="book-hint">
      請稍候，書頁即將揭曉你的答案。
    </p>

    <button @click="goToResult">
      直接查看答案
    </button>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

function goToResult() {
  router.push('/result')
}

onMounted(() => {
  setTimeout(() => {
    router.push('/result')
  }, 2200)
})
</script>