/**
 * Markdown 渲染工具
 * 使用 marked + highlight.js 进行 Markdown 解析和代码高亮
 */
import { marked } from 'marked'
import hljs from 'highlight.js'

// 配置 marked 自定义渲染器
marked.use({
  renderer: {
    // 自定义代码块渲染（带语法高亮）
    code({ text, lang }: { text: string; lang?: string }) {
      const language = lang || ''
      const validLang = language && hljs.getLanguage(language) ? language : 'plaintext'
      let highlighted: string

      try {
        highlighted = hljs.highlight(text, { language: validLang }).value
      } catch {
        highlighted = text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      }

      const langLabel = language ? `<span class="code-lang">${language}</span>` : ''

      return `<pre>${langLabel}<code class="hljs language-${language}">${highlighted}</code></pre>`
    },

    // 链接在新窗口打开
    link({ href, title, text }: { href: string; title?: string | null; text: string }) {
      const titleAttr = title ? ` title="${title}"` : ''
      return `<a href="${href}"${titleAttr} target="_blank" rel="noopener noreferrer">${text}</a>`
    }
  },
  breaks: true,
  gfm: true,
})

/**
 * 将 Markdown 文本转换为 HTML（同步版本）
 * @param markdown - Markdown 格式的文本
 * @returns HTML 字符串
 */
export function renderMarkdown(markdown: string): string {
  if (!markdown || typeof markdown !== 'string') {
    console.log('[Markdown] 空输入或非字符串')
    return ''
  }

  try {
    // 使用同步模式解析
    const html = marked.parse(markdown, { async: false })
    console.log('[Markdown] 渲染成功:', html)
    return typeof html === 'string' ? html : ''
  } catch (error) {
    console.error('[Markdown] 渲染错误:', error)
    // 渲染失败时返回转义后的原文
    return markdown
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/\n/g, '<br>')
  }
}

/**
 * 将 Markdown 文本转换为 HTML（异步版本）
 * @param markdown - Markdown 格式的文本
 * @returns Promise<HTML>
 */
export async function renderMarkdownAsync(markdown: string): Promise<string> {
  if (!markdown) return ''

  try {
    const html = await marked.parse(markdown)
    return typeof html === 'string' ? html : ''
  } catch (error) {
    console.error('Markdown render error:', error)
    return markdown
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/\n/g, '<br>')
  }
}

export default {
  renderMarkdown,
  renderMarkdownAsync,
}
