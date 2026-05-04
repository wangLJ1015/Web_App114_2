// 目前只是假資料API，等後端搞出來之後，這裡會改
export async function askQuestion(question) {
  console.log('使用者問題：', question)

  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        question,
        answer: '答案就在你心中。',
        explanation: '這個答案提醒你先冷靜思考，真正的方向通常已經在你的想法裡。',
        category: '人生'
      })
    }, 1000)
  })
}