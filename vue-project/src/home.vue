<template>
    <div class="page">
      <div class="changeMode mb-16px flex items-center color-blue">
        <el-icon size="20" class="mr-6px"><InfoFilled /></el-icon>该机器人目前支持数据计算、查询天气。后续准备加入知识库匹配
      </div>
      <div class="chat-box">
        <header class="header">
          <div class="title-block">
            <span class="title">AI 对话</span>
            <span class="subtitle">实时回复</span>
          </div>
          <div class="header-right">
            <label class="mem-check">
              <input v-model="enableMemory" type="checkbox" />
              <span>上下文记忆</span>
            </label>
            <button class="clear-btn" type="button" @click="clearChat">清空对话</button>
          </div>
        </header>
  
        <div ref="msgWrapRef" class="message-wrap">
          <calculatorChat :list="list" />
        </div>
  
        <div class="input-area">
          <textarea
            ref="textareaRef"
            v-model="inputText"
            placeholder="输入消息，Enter 发送，Shift + Enter 换行"
            rows="2"
            @keydown="handleKey"
            @input="autoResize"
          ></textarea>
          <div class="btn-group">
            <button v-if="loading" type="button" class="stop-btn" @click="stopStream">停止</button>
            <button v-else type="button" class="send-btn" :disabled="!inputText.trim()" @click="sendMsg">
              发送
            </button>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script setup lang=ts>
  import { ref, watch, nextTick, onMounted, defineAsyncComponent } from 'vue'
  import { fetchEventSource } from '@microsoft/fetch-event-source'
  import { el } from 'element-plus/es/locales.mjs'
  const calculatorChat = defineAsyncComponent(()=>import('@/components/aiAgentChat.vue'))
  const inputText = ref('')
  const list = ref<any>([])
  const loading = ref(false)
  const msgWrapRef = ref(null)
  const textareaRef = ref(null)
  const enableMemory = ref(true) // 上下文记忆开关
  let abortController:any = null
  let assistantId = 0
  let messageSeq = 0
  const api = ref('/api/chat-stream')
  
  onMounted(()=>{
  
  })
  
  const nextId = () => {
    messageSeq += 1
    return messageSeq
  }
  
  
  const scrollBottom = async () => {
    await nextTick()
    const wrap:any = msgWrapRef.value
    if (wrap) wrap.scrollTop = wrap.scrollHeight
  }
  watch(list, scrollBottom, { deep: true })
  
  const findMessage = (id:any) => list.value.find((item:any) => item.id === id)
  
  // textarea 自动高度
  const autoResize = () => {
    const el:any = textareaRef.value
    if (!el) return
    el.style.height = 'auto'
    el.style.height = Math.min(el.scrollHeight, 140) + 'px'
  }
  onMounted(() => autoResize())
  
  const sendMsg = async () => {
    const text = inputText.value.trim()
    if (!text || loading.value) return
  
    abortController?.abort()
    abortController = new AbortController()
    inputText.value = ''
    nextTick(() => autoResize())
  
    // 先把用户消息存入列表
    list.value.push({
      id: nextId(),
      role: 'user',
      content: text,
      status: 'done'
    })
  
    assistantId = nextId()
    list.value.push({
      id: assistantId,
      role: 'assistant',
      content: '',
      status: 'streaming'
    })
    loading.value = true
    const currentId = assistantId
  
    // 组装请求消息
    let messages = []
    if (enableMemory.value) {
      // 开启记忆：只拿已经完成成功的历史对话
      messages = list.value
        .filter(item => item.status === 'done')
        .map(item => ({
          role: item.role,
          content: item.content
        })).slice(-12)// 只保留最后12条消息，按需调整数字
    } else {
      // 关闭记忆：只传当前这一句
      messages = [{ role: 'user', content: text }]
    }
  
    try {
        await fetchEventSource(api.value, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ messages }),
        signal: abortController.signal,
        onopen(res) {
          if (!res.ok) {
            throw new Error(`http ${res.status}`)
          }
        },
        onmessage(evt) {
          // evt.data 就是后端 yield 出来的内容
          const target = findMessage(currentId)
          if (target) target.content += evt.data
        },
        onerror(err) {
          console.error('sse error', err)
          throw err
        },
        onclose() {
          // 流正常结束
        }
      })
    } catch (err) {
      const target = findMessage(currentId)
      if (err?.name === 'AbortError') {
        if (target?.status === 'streaming') target.status = 'stopped'
      } else {
        console.error('流式请求异常：', err)
        if (target) {
          target.status = 'error'
          if (!target.content) target.content = '回复失败，请稍后重试'
        }
      }
    } finally {
      const target = findMessage(currentId)
      if (target?.status === 'streaming') target.status = 'done'
      loading.value = false
      abortController = null
    }
  }
  
  const stopStream = () => {
    abortController?.abort()
  }
  
  const clearChat = () => {
    abortController?.abort()
    abortController = null
    loading.value = false
    list.value = []
  }
  
  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMsg()
    }
  }
  </script>
  
  
  
  <style scoped lang="scss">
  .page {
    box-sizing: border-box;
    height: 100%;
    padding: 16px;
    background: #eef1f6;
  }
  .chat-box {
    box-sizing: border-box;
    width: min(880px, 100%);
    height: 600px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    background: #fff;
    border: 1px solid #e5e6eb;
    border-radius: 16px;
    box-shadow: 0 8px 28px rgba(29, 33, 41, 0.06);
  }
  .header {
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 18px;
    background: #fff;
    border-bottom: 1px solid #f2f3f5;
  }
  .header-right {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .mem-check {
    font-size: 13px;
    color: #4e5969;
    cursor: pointer;
    display: flex;
    gap: 4px;
    align-items: center;
  }
  .title-block {
    display: flex;
    align-items: baseline;
    gap: 8px;
  }
  .title {
    font-size: 16px;
    font-weight: 650;
  }
  .subtitle {
    font-size: 12px;
    color: #86909c;
  }
  .clear-btn {
    border: 1px solid #e5e6eb;
    background: #fff;
    color: #4e5969;
    padding: 6px 12px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 13px;
  }
  .clear-btn:hover {
    background: #f7f8fa;
  }
  .message-wrap {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    padding: 20px 18px;
    background: #f7f8fa;
  }
  .empty {
    height: 100%;
    min-height: 180px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: #86909c;
    text-align: center;
  }
  .empty-title {
    margin: 0 0 6px;
    font-size: 16px;
    color: #4e5969;
  }
  .empty-hint {
    margin: 0;
    font-size: 13px;
  }
  .message-item {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    width: 100%;
    margin-bottom: 18px;
  }
  .message-item.user {
    flex-direction: row-reverse;
  }
  .avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    font-size: 12px;
    font-weight: 650;
    color: #fff;
  }
  .message-item.user .avatar {
    background: #4080ff;
  }
  .message-item.assistant .avatar {
    background: #23c16b;
  }
  .role-name {
    margin-bottom: 4px;
    font-size: 12px;
    color: #86909c;
  }
  .bubble {
    box-sizing: border-box;
    max-width: 100%;
    padding: 10px 14px;
    border-radius: 12px;
    background: #fff;
    color: #1d2129;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    word-break: break-word;
    box-shadow: 0 1px 2px rgba(29, 33, 41, 0.04);
  }
  .message-item.user .bubble {
    background: #4080ff;
    color: #fff;
    border-top-right-radius: 4px;
  }
  .message-item.assistant .bubble {
    background: #fff;
    border-top-left-radius: 4px;
  }
  .bubble.streaming::after {
    content: "";
    display: inline-block;
    width: 7px;
    height: 1em;
    margin-left: 2px;
    vertical-align: text-bottom;
    background: #4080ff;
    animation: blink 1s steps(1) infinite;
  }
  .thinking {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    color: #86909c;
  }
  .thinking i {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #23c16b;
    animation: bounce 1.2s infinite ease-in-out;
  }
  .thinking i:nth-child(2) {
    animation-delay: 0.15s;
  }
  .thinking i:nth-child(3) {
    animation-delay: 0.3s;
  }
  .input-area {
    flex-shrink: 0;
    display: flex;
    align-items: flex-end;
    gap: 10px;
    padding: 12px 16px 16px;
    background: #fff;
    border-top: 1px solid #f2f3f5;
  }
  textarea {
    flex: 1;
    min-width: 0;
    min-height: 44px;
    max-height: 140px;
    resize: none;
    padding: 10px 12px;
    border: 1px solid #e5e6eb;
    border-radius: 10px;
    outline: none;
    font: inherit;
    color: #1d2129;
    background: #f7f8fa;
  }
  textarea:focus {
    border-color: #4080ff;
    background: #fff;
  }
  .btn-group {
    display: flex;
    flex-shrink: 0;
  }
  .send-btn,
  .stop-btn {
    min-width: 72px;
    height: 40px;
    padding: 0 16px;
    border: none;
    border-radius: 10px;
    cursor: pointer;
    font: inherit;
    font-size: 14px;
  }
  .send-btn {
    background: #4080ff;
    color: #fff;
  }
  .send-btn:disabled {
    background: #c9d8ff;
    cursor: not-allowed;
  }
  .stop-btn {
    background: #f53f3f;
    color: #fff;
  }
  @keyframes blink {
    50% {
      opacity: 0;
    }
  }
  @keyframes bounce {
    0%,
    80%,
    100% {
      transform: translateY(0);
      opacity: 0.4;
    }
    40% {
      transform: translateY(-3px);
      opacity: 1;
    }
  }
  </style>
  