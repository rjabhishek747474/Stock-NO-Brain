import axios from 'axios'
import { useAuthStore } from '../stores/authStore'

const API_URL = import.meta.env.VITE_API_URL || '/api'

export const api = axios.create({
    baseURL: API_URL,
    headers: {
        'Content-Type': 'application/json',
    },
})

// Add auth token to requests
api.interceptors.request.use((config) => {
    const token = useAuthStore.getState().accessToken
    if (token) {
        config.headers.Authorization = `Bearer ${token}`
        // Extract user ID from JWT token for trading service
        try {
            const payload = JSON.parse(atob(token.split('.')[1]))
            if (payload.sub) {
                config.headers['X-User-ID'] = payload.sub
            }
        } catch (e) {
            // Token decode failed, continue without X-User-ID
        }
    }
    return config
})

// Handle 401 errors
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            useAuthStore.getState().logout()
            window.location.href = '/login'
        }
        return Promise.reject(error)
    }
)

// Auth API
export const authApi = {
    register: (data: { email: string; password: string; full_name?: string }) =>
        api.post('/auth/register', data),
    login: (data: { email: string; password: string }) =>
        api.post('/auth/login', data),
    googleAuth: (token: string) =>
        api.post('/auth/google', { id_token: token }),
    refreshToken: (refreshToken: string) =>
        api.post('/auth/refresh', { refresh_token: refreshToken }),
    me: () => api.get('/auth/me'),
}

// Market Data API
export const marketApi = {
    getStock: (symbol: string) => api.get(`/market/stocks/${symbol}`),
    getQuote: (symbol: string) => api.get(`/market/stocks/${symbol}/quote`),
    getPrices: (symbol: string, period?: string) =>
        api.get(`/market/stocks/${symbol}/prices`, { params: { period } }),
    getFundamentals: (symbol: string) =>
        api.get(`/market/stocks/${symbol}/fundamentals`),
    getNews: (symbol: string) => api.get(`/market/stocks/${symbol}/news`),
    search: (query: string, market?: 'india' | 'us') =>
        api.get('/market/search', { params: { q: query, market } }),
    searchStocks: (query: string) =>
        api.get('/market/search', { params: { q: query } }),
    searchIndia: (query: string) =>
        api.get('/market/search/india', { params: { q: query } }),
    getTrending: () => api.get('/market/trending'),
    // Indian Market
    getIndianIndices: () => api.get('/market/india/indices'),
    getIndianStatus: () => api.get('/market/india/status'),
    getIndianNews: () => api.get('/market/india/news'),
    getNifty50: () => api.get('/market/india/nifty50'),
    getIndianStock: (symbol: string) => api.get(`/market/india/stocks/${symbol}`),
    getIndianQuote: (symbol: string) => api.get(`/market/india/stocks/${symbol}/quote`),
}

// Research API
export const researchApi = {
    getScore: (symbol: string) => api.get(`/ticker/${symbol}/score`),
    getMindmap: (symbol: string) => api.get(`/mindmap/${symbol}`),
    getScreeners: () => api.get('/screener/prebuilt'),
    runScreener: (id: string) => api.get(`/screener/prebuilt/${id}`),
}

// Learning API
export const learningApi = {
    getCourses: () => api.get('/learning/courses'),
    getCourse: (id: string) => api.get(`/learning/courses/${id}`),
    getOldLesson: (id: string) => api.get(`/learning/lessons/${id}`),
    getProgress: () => api.get('/learning/progress'),
    updateProgress: (lessonId: string) =>
        api.post('/learning/progress/lesson', { lesson_id: lessonId }),
    // Content API methods
    getModules: () => api.get('/learning/content/modules'),
    getModule: (id: string) => api.get(`/learning/content/modules/${id}`),
    getLesson: (moduleId: string, chapterId: string, lessonId: string) =>
        api.get(`/learning/content/modules/${moduleId}/chapters/${chapterId}/lessons/${lessonId}`),
    getResources: () => api.get('/learning/content/resources'),
    submitQuiz: (moduleId: string, lessonId: string, questionIndex: number, answer: number) =>
        api.post(`/learning/content/quiz/submit?module_id=${moduleId}&lesson_id=${lessonId}&question_index=${questionIndex}&answer=${answer}`),
}

// Trading API
export const tradingApi = {
    getAccount: () => api.get('/simulator/account'),
    createAccount: () => api.post('/simulator/account', {}),
    placeOrder: (data: {
        symbol: string
        side: 'buy' | 'sell'
        quantity: number
        order_type?: string
    }) => api.post('/simulator/orders', data),
    getOrders: () => api.get('/simulator/orders'),
    getPositions: () => api.get('/simulator/positions'),
    getPnL: () => api.get('/simulator/pnl'),
}

// Thesis API
export const thesisApi = {
    getTheses: () => api.get('/thesis'),
    getThesis: (id: string) => api.get(`/thesis/${id}`),
    createThesis: (data: { symbol: string; auto_generate?: boolean }) =>
        api.post('/thesis', data),
    updateThesis: (id: string, data: Record<string, unknown>) =>
        api.put(`/thesis/${id}`, data),
}

// Backtest API
export const backtestApi = {
    getStrategies: () => api.get('/backtest/strategies'),
    runBacktest: (data: {
        symbol: string
        strategy: string
        initial_capital?: number
    }) => api.post('/backtest/run', data),
    monteCarlo: (data: { symbol: string; years?: number }) =>
        api.post('/forecast/monte-carlo', data),
}
