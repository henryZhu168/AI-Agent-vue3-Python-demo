import { createApp } from 'vue'
import { createPinia } from 'pinia'
import '@/css/reset.scss'
import App from './App.vue'
import router from './router'
// 全局引入全部element-plus样式
import 'element-plus/dist/index.css'
import { registerElementPlus } from '@/elementPlus/register'
// unocss全局样式
import 'virtual:uno.css'
import hljs from 'highlight.js'
import 'highlight.js/styles/github.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'


const app = createApp(App)

app.directive('highlight', {
    mounted(el) {
      const blocks = el.querySelectorAll('pre code')
      blocks.forEach((block) => {
        hljs.highlightElement(block as HTMLElement)
      })
    },
    updated(el) {
      const blocks = el.querySelectorAll('pre code')
      blocks.forEach((block) => {
        hljs.highlightElement(block as HTMLElement)
      })
    }
  })
// 循环注册所有图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}
app.use(createPinia())
app.use(router)
registerElementPlus(app)
app.mount('#app')
