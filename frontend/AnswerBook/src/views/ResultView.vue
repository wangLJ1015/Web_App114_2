<template>
  <div class="page">
    <h1>解答結果</h1>

    <div class="result-book">
      <section>
        <h2>解答</h2>
        <p>答案就在你心中。</p>
      </section>

      <section>
        <h2>AI 解釋</h2>
        <p>這個答案提醒你先思考自己的真實想法。</p>
      </section>
    </div>

    <button @click="$router.push('/home')">
      回首頁
    </button>
  </div>
</template>