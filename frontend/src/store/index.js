import { createStore } from 'vuex'

export default createStore({
  state: {
    user: null,
    token: null,
    refreshToken: null,
    isAuthenticated: false,
    currentExperiment: null,
    circuitElements: [],
    circuitConnections: [],
    calculationResults: null,
    experiments: [
      {
        id: 1,
        title: '搭建串联电路',
        description: '将一个电池、两个电阻和一个灯泡串联起来，观察灯泡的亮度变化。',
        difficulty: '简单',
        requiredElements: ['battery', 'resistor', 'resistor', 'bulb', 'wire', 'wire', 'wire', 'wire'],
        expectedResult: '串联电路中电流处处相等，总电阻等于各电阻之和。'
      },
      {
        id: 2,
        title: '搭建并联电路',
        description: '将一个电池与两个并联的灯泡连接，观察并联电路的特点。',
        difficulty: '中等',
        requiredElements: ['battery', 'bulb', 'bulb', 'wire', 'wire', 'wire', 'wire', 'wire'],
        expectedResult: '并联电路中各支路电压相等，总电流等于各支路电流之和。'
      },
      {
        id: 3,
        title: '探究欧姆定律',
        description: '使用电池、电阻、电流表和电压表，探究电流与电压、电阻的关系。',
        difficulty: '中等',
        requiredElements: ['battery', 'resistor', 'ammeter', 'voltmeter', 'switch', 'wire', 'wire', 'wire', 'wire', 'wire'],
        expectedResult: '当电阻一定时，电流与电压成正比；当电压一定时，电流与电阻成反比。'
      }
    ],
    elementLibrary: [
      { type: 'battery', name: '电池', icon: '🔋', pins: 2, defaultVoltage: 1.5, unit: 'V' },
      { type: 'resistor', name: '电阻', icon: '⚡', pins: 2, defaultResistance: 10, unit: 'Ω' },
      { type: 'bulb', name: '灯泡', icon: '💡', pins: 2, defaultResistance: 20, unit: 'Ω' },
      { type: 'switch', name: '开关', icon: '🔘', pins: 2, isClosed: false },
      { type: 'wire', name: '导线', icon: '➖', pins: 2, resistance: 0 },
      { type: 'ammeter', name: '电流表', icon: '📊', pins: 2, type: 'meter' },
      { type: 'voltmeter', name: '电压表', icon: '📈', pins: 2, type: 'meter' }
    ]
  },
  getters: {
    isTeacher: (state) => state.user?.role === 'teacher',
    isAuthenticated: (state) => state.isAuthenticated,
    user: (state) => state.user,
    token: (state) => state.token,
    currentExperiment: (state) => state.currentExperiment,
    circuitElements: (state) => state.circuitElements,
    circuitConnections: (state) => state.circuitConnections,
    calculationResults: (state) => state.calculationResults,
    experiments: (state) => state.experiments,
    elementLibrary: (state) => state.elementLibrary
  },
  mutations: {
    SET_USER(state, user) {
      state.user = user
    },
    SET_TOKEN(state, token) {
      state.token = token
      state.isAuthenticated = !!token
    },
    SET_REFRESH_TOKEN(state, token) {
      state.refreshToken = token
    },
    LOGOUT(state) {
      state.user = null
      state.token = null
      state.refreshToken = null
      state.isAuthenticated = false
      localStorage.removeItem('token')
      localStorage.removeItem('refreshToken')
      localStorage.removeItem('user')
    },
    SET_USER_ROLE(state, role) {
      if (state.user) {
        state.user.role = role
      }
    },
    SET_CURRENT_EXPERIMENT(state, experiment) {
      state.currentExperiment = experiment
    },
    ADD_CIRCUIT_ELEMENT(state, element) {
      state.circuitElements.push(element)
    },
    REMOVE_CIRCUIT_ELEMENT(state, elementId) {
      state.circuitElements = state.circuitElements.filter(el => el.id !== elementId)
    },
    UPDATE_CIRCUIT_ELEMENT(state, { id, updates }) {
      const index = state.circuitElements.findIndex(el => el.id === id)
      if (index !== -1) {
        state.circuitElements[index] = { ...state.circuitElements[index], ...updates }
      }
    },
    ADD_CONNECTION(state, connection) {
      state.circuitConnections.push(connection)
    },
    REMOVE_CONNECTION(state, connectionId) {
      state.circuitConnections = state.circuitConnections.filter(conn => conn.id !== connectionId)
    },
    SET_CALCULATION_RESULTS(state, results) {
      state.calculationResults = results
    },
    CLEAR_CIRCUIT(state) {
      state.circuitElements = []
      state.circuitConnections = []
      state.calculationResults = null
    }
  },
  actions: {
    async login({ commit }, credentials) {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(credentials)
      })

      const result = await response.json()

      if (result.success) {
        commit('SET_USER', result.data.user)
        commit('SET_TOKEN', result.data.access_token)
        commit('SET_REFRESH_TOKEN', result.data.refresh_token)
      }

      return result
    },

    async register({ commit }, userData) {
      const response = await fetch('/api/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(userData)
      })

      return await response.json()
    },

    async refreshToken({ commit, state }) {
      if (!state.refreshToken) {
        return { success: false, message: '无刷新令牌' }
      }

      const response = await fetch('/api/auth/refresh', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${state.refreshToken}`
        }
      })

      const result = await response.json()

      if (result.success) {
        commit('SET_TOKEN', result.data.access_token)
      }

      return result
    },

    async fetchUserProfile({ commit, state }) {
      if (!state.token) {
        return { success: false, message: '未登录' }
      }

      const response = await fetch('/api/auth/profile', {
        headers: {
          'Authorization': `Bearer ${state.token}`
        }
      })

      const result = await response.json()

      if (result.success) {
        commit('SET_USER', result.data.user)
      }

      return result
    },

    async submitCircuitForAnalysis({ commit, state }) {
      const circuitData = {
        elements: state.circuitElements,
        connections: state.circuitConnections
      }

      try {
        const headers = {
          'Content-Type': 'application/json'
        }
        if (state.token) {
          headers['Authorization'] = `Bearer ${state.token}`
        }

        const response = await fetch('/api/circuit/analyze', {
          method: 'POST',
          headers,
          body: JSON.stringify(circuitData)
        })

        const result = await response.json()
        commit('SET_CALCULATION_RESULTS', result)
        return result
      } catch (error) {
        console.error('电路分析失败:', error)
        throw error
      }
    },

    async saveExperimentReport({ state }, reportData) {
      try {
        const headers = {
          'Content-Type': 'application/json'
        }
        if (state.token) {
          headers['Authorization'] = `Bearer ${state.token}`
        }

        const response = await fetch('/api/reports', {
          method: 'POST',
          headers,
          body: JSON.stringify({
            ...reportData,
            circuitData: {
              elements: state.circuitElements,
              connections: state.circuitConnections,
              results: state.calculationResults
            }
          })
        })

        return await response.json()
      } catch (error) {
        console.error('保存报告失败:', error)
        throw error
      }
    }
  }
})
