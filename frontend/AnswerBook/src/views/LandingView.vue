<template>
  <div class="page">
    <h1>The Book of Answers</h1>
    <h1>解答之書</h1>
    
    <div class="instructions-container">
      <h3>使用說明：</h3>
      <p>閉上雙眼，慢慢在心中思考您的問題，然後進入首頁開始啟示之旅，</p>
      <p>您可以詢問課業、感情、人際關係、未來選擇，或任何您正在猶豫的事情，</p>
      <p>讓解答之書指引您到達某一頁，翻開它，看看答案與 AI 為您做的解析...</p>
      <br></br>
      <h3>注意事項：</h3>
      <ul class="notes-list">
        <li>本網頁僅單純作為占卜工具，因此解答與解析僅供參考</li>
        <li>Gemini AI 提供之解析不代表法律、醫療或專業建議</li>
        <li>請避免輸入過於私人的敏感資訊</li>
        <li>請保持心境平和，專注於當下的問題</li>
      </ul>
    </div>

    <button @click="$router.push('/home')">
      進入首頁
    </button>
  </div>
</template>

<style scoped>
.page {
  max-width: 600px;
  margin: 0 auto;
  padding: 2rem;
  text-align: center;
}

.instructions-container {
  text-align: left;
  background: rgba(43, 33, 26, 0.65) !important; 
  backdrop-filter: blur(0.1px); 
  -webkit-backdrop-filter: blur(0.1px);
  border: 1px solid rgba(185, 155, 107, 0.6); 
  border-radius: 18px;
  padding: 22px;
  margin: 18px 10px;
  box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
  color: #FFFAF0;
}

.notes-list {
  line-height: 2.5;
}
</style>