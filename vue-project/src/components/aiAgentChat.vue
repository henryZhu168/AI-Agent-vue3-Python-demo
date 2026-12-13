<template>
      <div>
        <div v-if="!list.length" class="empty">
          <p class="empty-title">开始对话</p>
          <p class="empty-hint">输入消息后按 Enter 发送，Shift + Enter 换行</p>
        </div>

        <div
          v-for="item in list"
          :key="item.id"
          class="message-item"
          :class="item.role"
        >
          <div class="avatar" :aria-label="roleLabel(item.role)">
            {{ item.role === 'user' ? '我' : 'AI' }}
          </div>
          <div class="message-main">
            <div class="role-name">{{ roleLabel(item.role) }}</div>
            <div class="bubble" :class="{ streaming: item.status === 'streaming' && item.content }">
              <span v-if="isThinking(item)" class="thinking">
                <i></i><i></i><i></i>
                正在思考
              </span>
              <span v-else v-html="renderContent(item)"></span>
            </div>
          </div>
        </div>
      </div>
  </template>




<script setup lang="ts">
import { marked } from 'marked'
import hljs from 'highlight.js'
import 'highlight.js/styles/github.css'
import DOMPurify from 'dompurify'
import { watch, nextTick } from 'vue'

marked.setOptions({
  highlight: function (code: string, lang: string | undefined) {
    if (lang && hljs.getLanguage(lang)) {
      return hljs.highlight(code, { language: lang }).value
    }
    return hljs.highlightAuto(code).value
  }
})

const props = defineProps<{
  list: Array<{
    id: string
    role: 'user' | 'assistant'
    content: string
    status?: 'streaming' | 'stopped' | 'error'
  }>
}>()

const roleLabel = (role: string) => (role === 'user' ? '我' : 'AI')
const isThinking = (item: typeof props.list[0]) => item.role === 'assistant' && item.status === 'streaming' && !item.content

// 渲染内容：用户纯文本，AI markdown+净化
const renderContent = (item: typeof props.list[0]) => {
  if (!item.content) {
    if (item.status === 'stopped') return '已停止'
    if (item.status === 'error') return '回复失败，请稍后重试'
    return ''
  }
  if (item.role === 'user') {
    // 用户消息：纯文本
    return item.content.replace(/\n/g, '<br/>')
  } else {
    // AI消息：markdown + xss净化
    const rawHtml = marked.parse(item.content) as string
    return DOMPurify.sanitize(rawHtml)
  }
}

// ✅ 重点：监听消息列表变化（流式持续更新也会触发），DOM更新完执行高亮
watch(
  () => props.list,
  async () => {
    await nextTick()
    document.querySelectorAll('.bubble pre code').forEach((el) => {
      hljs.highlightElement(el as HTMLElement)
    })
  },
  { deep: true }
)


</script>

<style scoped lang="scss">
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
.message-main {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.message-item.user .message-main {
  align-items: flex-end;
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
</style>
