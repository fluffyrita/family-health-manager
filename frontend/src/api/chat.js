import api from './index'

export const sendChat = (messages, images = null, imageFilenames = null, docFilenames = null) =>
  api.post('/chat', { messages, images, image_filenames: imageFilenames, doc_filenames: docFilenames }, { timeout: 120000 })

export const uploadChatImage = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/chat/upload-image', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export const uploadChatDocument = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/chat/upload-document', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 60000,
  })
}
