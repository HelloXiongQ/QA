import { ElMessage } from 'element-plus'

// 定义基础 URL
const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// 定义请求拦截器类型
type RequestInterceptor = (config: RequestConfig) => RequestConfig | Promise<RequestConfig>

// 定义响应拦截器类型
type ResponseInterceptor = (response: Response, config: RequestConfig) => Response | Promise<Response>
type ResponseErrorInterceptor = (error: RequestError, config: RequestConfig) => void | Promise<void>

// 请求配置接口
export interface RequestConfig {
  url: string
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH'
  data?: any
  headers?: Record<string, string>
  loading?: boolean
  loadingText?: string
  [key: string]: any
}

// 请求错误接口
export interface RequestError {
  message: string
  code?: number
  response?: any
}

// 请求实例类
class HttpRequest {
  // 请求拦截器队列
  private requestInterceptors: RequestInterceptor[] = []
  // 响应成功拦截器队列
  private responseInterceptors: ResponseInterceptor[] = []
  // 响应错误拦截器队列
  private responseErrorInterceptors: ResponseErrorInterceptor[] = []

  // 添加请求拦截器
  useRequestInterceptor(interceptor: RequestInterceptor) {
    this.requestInterceptors.push(interceptor)
  }

  // 添加响应成功拦截器
  useResponseInterceptor(interceptor: ResponseInterceptor) {
    this.responseInterceptors.push(interceptor)
  }

  // 添加响应错误拦截器
  useResponseErrorInterceptor(interceptor: ResponseErrorInterceptor) {
    this.responseErrorInterceptors.push(interceptor)
  }

  // 执行请求拦截器链
  private async executeRequestInterceptors(config: RequestConfig): Promise<RequestConfig> {
    let result = config
    for (const interceptor of this.requestInterceptors) {
      result = await interceptor(result)
    }
    return result
  }

  // 执行响应拦截器链
  private async executeResponseInterceptors(response: Response, config: RequestConfig): Promise<Response> {
    let result = response
    for (const interceptor of this.responseInterceptors) {
      result = await interceptor(result, config)
    }
    return result
  }

  // 执行响应错误拦截器链
  private async executeResponseErrorInterceptors(error: RequestError, config: RequestConfig): Promise<void> {
    for (const interceptor of this.responseErrorInterceptors) {
      await interceptor(error, config)
    }
  }

  // 核心请求方法
  async request<T = any>(config: RequestConfig): Promise<T> {
    // 执行请求拦截器
    const finalConfig = await this.executeRequestInterceptors(config)

    const {
      url,
      method = 'GET',
      data,
      headers = {},
      loading = true,
      loadingText = '加载中...',
      ...restConfig
    } = finalConfig

    // 构建完整 URL
    const fullUrl = url.startsWith('http') ? url : `${BASE_URL}${url}`

    // 构建请求选项
    const requestOptions: RequestInit = {
      method,
      headers: {
        'Content-Type': 'application/json',
        ...headers
      },
      ...restConfig
    }

    // 添加请求体
    let finalUrl = fullUrl
    if (data && method !== 'GET') {
      requestOptions.body = JSON.stringify(data)
    } else if (data && method === 'GET') {
      // GET 请求参数拼接
      const params = new URLSearchParams(data)
      const separator = fullUrl.includes('?') ? '&' : '?'
      finalUrl = fullUrl + separator + params.toString()
    }

    try {
      const response = await fetch(finalUrl, requestOptions)

      // 执行响应拦截器
      await this.executeResponseInterceptors(response, finalConfig)

      // 检查响应状态
      if (!response.ok) {
        throw {
          message: `请求失败: ${response.status} ${response.statusText}`,
          code: response.status,
          response
        } as RequestError
      }

      // 解析响应数据
      const result = await response.json()
      return result as T

    } catch (error) {
      const requestError = error as RequestError

      // 执行错误拦截器
      await this.executeResponseErrorInterceptors(requestError, finalConfig)

      throw requestError
    }
  }

  // GET 请求
  get<T = any>(url: string, data?: any, config?: Partial<RequestConfig>): Promise<T> {
    return this.request<T>({
      url,
      method: 'GET',
      data,
      ...config
    })
  }

  // POST 请求
  post<T = any>(url: string, data?: any, config?: Partial<RequestConfig>): Promise<T> {
    return this.request<T>({
      url,
      method: 'POST',
      data,
      ...config
    })
  }

  // PUT 请求
  put<T = any>(url: string, data?: any, config?: Partial<RequestConfig>): Promise<T> {
    return this.request<T>({
      url,
      method: 'PUT',
      data,
      ...config
    })
  }

  // DELETE 请求
  delete<T = any>(url: string, data?: any, config?: Partial<RequestConfig>): Promise<T> {
    return this.request<T>({
      url,
      method: 'DELETE',
      data,
      ...config
    })
  }

  // PATCH 请求
  patch<T = any>(url: string, data?: any, config?: Partial<RequestConfig>): Promise<T> {
    return this.request<T>({
      url,
      method: 'PATCH',
      data,
      ...config
    })
  }
}

// 创建请求实例
const http = new HttpRequest()

// 添加默认请求拦截器
http.useRequestInterceptor(async (config) => {
  // 可以在这里添加 token
  const token = localStorage.getItem('token')
  if (token) {
    config.headers = {
      ...config.headers,
      'Authorization': `Bearer ${token}`
    }
  }
  return config
})

// 添加默认响应成功拦截器
http.useResponseInterceptor((response) => {
  return response
})

// 添加默认响应错误拦截器
http.useResponseErrorInterceptor((error) => {
  // 统一错误提示
  ElMessage.error(error.message || '请求失败')
})

export default http
