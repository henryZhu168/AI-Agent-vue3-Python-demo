import type { App } from 'vue'
import * as components from './index'

export function registerElementPlus(app: App) {
  for (const [name, comp] of Object.entries(components)) {
    // element-plus组件本身就是vue组件，直接注册
    app.component(name, comp)
  }
}