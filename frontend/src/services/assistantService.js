import api from './api'

const assistantService = {
  chat(message, conversationId = null) {
    return api.post('/assistant/chat', {
      message,
      conversation_id: conversationId,
    })
  },
}

export default assistantService
