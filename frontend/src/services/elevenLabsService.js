import api from './api'

const elevenLabsService = {
  async getConversationToken() {
    return api.get('/elevenlabs/conversation-token')
  },
}

export default elevenLabsService
