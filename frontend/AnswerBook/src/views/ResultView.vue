<template>
  <div class="page">
    <h1>解答結果</h1>

    <p class="question-text">
      你的問題：{{ questionStore.question }}
    </p>

    <div class="result-book">
      <section>
        <h2>解答</h2>
        <p>{{ questionStore.answer }}</p>
      </section>

      <section>
        <h2>AI 解釋</h2>
        <p>{{ questionStore.explanation }}</p>
      </section>
    </div>

    <button @click="$router.push('/home')">
      回首頁
    </button>
  </div>
</template>

<script setup>
import { questionStore } from '../store/questionStore'
</script>

<style scoped>
.question-text {
  font-size: 20px;
}
</style>