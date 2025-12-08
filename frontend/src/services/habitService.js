import api from './api'

export const habitService = {
  async getHabits() {
    const response = await api.get('/habits')
    return response.data
  },

  async getHabit(id) {
    const response = await api.get(`/habits/${id}`)
    return response.data
  },

  async createHabit(habitData) {
    const response = await api.post('/habits', habitData)
    return response.data
  },

  async updateHabit(id, habitData) {
    const response = await api.put(`/habits/${id}`, habitData)
    return response.data
  },

  async deleteHabit(id) {
    const response = await api.delete(`/habits/${id}`)
    return response.data
  },
}
