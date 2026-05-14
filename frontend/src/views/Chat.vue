<template>
  <div class="chat-page">
    <div class="page-header">
      <div>
        <h2>健康助手对话</h2>
        <p>上传检查报告或提问健康问题，AI 帮你解读分析</p>
      </div>
      <el-button v-if="messages.length" text type="danger" @click="clearHistory">清空记录</el-button>
    </div>

    <div class="chat-container">
      <div class="chat-messages" ref="messagesRef">
        <div class="welcome-msg" v-if="!messages.length">
          <el-icon size="48" color="#409eff"><ChatDotRound /></el-icon>
          <h3>你好，我是你的家庭健康助手</h3>
          <p>你可以：</p>
          <div class="suggestions">
            <el-tag @click="sendSuggestion('帮我添加一个家庭成员：我爸，男，1960年出生')" class="suggestion">添加家庭成员</el-tag>
            <el-tag @click="sendSuggestion('帮我解读这份体检报告')" class="suggestion">上传报告解读</el-tag>
            <el-tag @click="sendSuggestion('血压140/90是否正常？')" class="suggestion">咨询健康问题</el-tag>
          </div>
        </div>

        <div
          v-for="(msg, idx) in messages"
          :key="idx"
          :class="['message', msg.role]"
        >
          <div class="message-avatar">
            <el-avatar :size="36" v-if="msg.role === 'user'" :style="{ background: '#409eff' }">我</el-avatar>
            <el-avatar :size="36" v-else :style="{ background: '#67c23a' }">AI</el-avatar>
          </div>
          <div class="message-content">
            <div v-if="msg.imagePreviews && msg.imagePreviews.length" class="message-images">
              <img v-for="(img, i) in msg.imagePreviews" :key="i" :src="img" class="message-image" />
            </div>
            <div v-if="msg.docNames && msg.docNames.length" class="message-docs">
              <span v-for="(name, i) in msg.docNames" :key="i" class="doc-badge">📄 {{ name }}</span>
            </div>
            <div class="message-text" v-html="formatMessage(msg.content)"></div>
          </div>
        </div>

        <div v-if="loading" class="message assistant">
          <div class="message-avatar">
            <el-avatar :size="36" :style="{ background: '#67c23a' }">AI</el-avatar>
          </div>
          <div class="message-content">
            <div class="typing-indicator">
              <span></span><span></span><span></span>
            </div>
          </div>
        </div>
      </div>

      <div class="chat-input-area">
        <div v-if="imageFiles.length || docFiles.length" class="image-preview-bar">
          <div v-for="(img, idx) in imageFiles" :key="'img'+idx" class="preview-item">
            <img :src="img.preview" class="preview-thumb" />
            <el-button text size="small" @click="removeImage(idx)" class="remove-btn">
              <el-icon><Close /></el-icon>
            </el-button>
          </div>
          <div v-for="(doc, idx) in docFiles" :key="'doc'+idx" class="preview-item doc-item">
            <span class="doc-icon">{{ doc.ext === '.pdf' ? '📄' : '📝' }}</span>
            <span class="doc-name">{{ doc.name }}</span>
            <el-button text size="small" @click="removeDoc(idx)" class="remove-btn">
              <el-icon><Close /></el-icon>
            </el-button>
          </div>
          <span class="image-count" v-if="imageFiles.length">{{ imageFiles.length }} 张图片</span>
          <span class="image-count" v-if="docFiles.length">{{ docFiles.length }} 个文档</span>
        </div>
        <div class="input-row">
          <el-upload
            :auto-upload="false"
            :show-file-list="false"
            accept="image/*"
            multiple
            :on-change="handleImageSelect"
          >
            <el-button :icon="Picture" circle />
          </el-upload>
          <el-upload
            :auto-upload="false"
            :show-file-list="false"
            accept=".pdf,.docx,.doc"
            :on-change="handleDocSelect"
          >
            <el-button :icon="Document" circle />
          </el-upload>
          <el-input
            v-model="inputText"
            placeholder="输入问题，或上传图片/文档后提问..."
            @keyup.enter="handleSend"
            :disabled="loading"
            size="large"
          />
          <el-button
            type="primary"
            :icon="Promotion"
            @click="handleSend"
            :loading="loading"
            :disabled="!inputText.trim() && !imageFiles.length && !docFiles.length"
            circle
            size="large"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted, watch } from 'vue'
import { Picture, Promotion, Document } from '@element-plus/icons-vue'
import { sendChat, uploadChatImage, uploadChatDocument } from '../api/chat'

const STORAGE_KEY = 'familyhealth_chat_history'

const loadMessages = () => {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) return JSON.parse(saved)
  } catch (e) {}
  return []
}

const saveMessages = () => {
  const toSave = messages.value.map(m => ({
    role: m.role,
    content: m.content,
    has_images: !!m.imagePreviews?.length,
  }))
  localStorage.setItem(STORAGE_KEY, JSON.stringify(toSave))
}

const messages = ref(loadMessages())
const inputText = ref('')
const loading = ref(false)
const messagesRef = ref(null)
const imageFiles = ref([])
const docFiles = ref([])
onMounted(() => {
  scrollToBottom()
})

const scrollToBottom = async () => {
  await nextTick()
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  }
}

const formatMessage = (text) => {
  if (!text) return ''
  return text
    .replace(/\n/g, '<br>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/`(.*?)`/g, '<code>$1</code>')
}

const handleImageSelect = async (uploadFile) => {
  const preview = URL.createObjectURL(uploadFile.raw)
  try {
    const { data } = await uploadChatImage(uploadFile.raw)
    imageFiles.value.push({ file: uploadFile.raw, preview, base64: data.image_base64, serverFilename: data.filename })
  } catch (e) {
    imageFiles.value.push({ file: uploadFile.raw, preview, base64: null, serverFilename: null })
  }
}

const removeImage = (idx) => {
  imageFiles.value.splice(idx, 1)
}

const handleDocSelect = async (uploadFile) => {
  const ext = uploadFile.name.substring(uploadFile.name.lastIndexOf('.')).toLowerCase()
  const docEntry = { name: uploadFile.name, ext, text: null, loading: true, storedFilename: null }
  docFiles.value.push(docEntry)
  try {
    const { data } = await uploadChatDocument(uploadFile.raw)
    if (data.error) {
      docEntry.text = `[文档解析失败: ${data.error}]`
    } else {
      docEntry.text = data.text
      docEntry.storedFilename = data.stored_filename
    }
  } catch (e) {
    docEntry.text = '[文档上传失败]'
  }
  docEntry.loading = false
}

const removeDoc = (idx) => {
  docFiles.value.splice(idx, 1)
}

const clearImages = () => {
  imageFiles.value = []
}

const sendSuggestion = (text) => {
  inputText.value = text
  handleSend()
}

const clearHistory = () => {
  messages.value = []
  localStorage.removeItem(STORAGE_KEY)
}

const handleSend = async () => {
  const text = inputText.value.trim()
  if (!text && !imageFiles.value.length && !docFiles.value.length) return

  const previews = imageFiles.value.map(f => f.preview)
  const base64List = imageFiles.value.map(f => f.base64).filter(Boolean)
  const imageFilenames = imageFiles.value.map(f => f.serverFilename).filter(Boolean)
  const docFilenames = docFiles.value.map(d => d.storedFilename).filter(Boolean)

  const docTexts = docFiles.value
    .filter(d => d.text)
    .map(d => `【文档: ${d.name}】\n${d.text}`)
    .join('\n\n')

  let userContent = text || '请帮我分析'
  if (docTexts) {
    userContent = (text ? text + '\n\n' : '请帮我解读以下文档内容：\n\n') + docTexts
  }

  const userMsg = {
    role: 'user',
    content: userContent,
    imagePreviews: previews.length ? previews : null,
    images: base64List.length ? base64List : null,
    docNames: docFiles.value.length ? docFiles.value.map(d => d.name) : null,
  }
  messages.value.push(userMsg)
  inputText.value = ''

  const currentImages = [...base64List]
  clearImages()
  docFiles.value = []
  scrollToBottom()

  loading.value = true
  try {
    const chatMessages = messages.value
      .filter(m => m.role === 'user' || m.role === 'assistant')
      .map(m => ({
        role: m.role,
        content: m.content,
        has_images: !!m.imagePreviews?.length,
      }))

    const { data } = await sendChat(chatMessages, currentImages.length ? currentImages : null,
      imageFilenames.length ? imageFilenames : null, docFilenames.length ? docFilenames : null)

    if (data.error) {
      messages.value.push({ role: 'assistant', content: `⚠️ ${data.error}` })
    } else {
      let replyContent = data.reply
      if (data.actions_executed && data.actions_executed.length) {
        const actionMsgs = data.actions_executed
          .map(a => `${a.success ? '✓' : '✗'} ${a.message}`)
          .join('\n')
        replyContent = replyContent + (replyContent ? '\n\n' : '') + actionMsgs
      }
      messages.value.push({ role: 'assistant', content: replyContent })
    }
  } catch (e) {
    messages.value.push({
      role: 'assistant',
      content: `⚠️ 请求失败: ${e.response?.data?.detail || e.message}`,
    })
  } finally {
    loading.value = false
    saveMessages()
    scrollToBottom()
  }
}
</script>

<style scoped>
.chat-page {
  height: calc(100vh - 40px);
  display: flex;
  flex-direction: column;
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
}
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}
.welcome-msg {
  text-align: center;
  padding: 60px 20px;
  color: #606266;
}
.welcome-msg h3 {
  margin: 16px 0 8px;
  color: #303133;
}
.suggestions {
  margin-top: 20px;
  display: flex;
  gap: 8px;
  justify-content: center;
  flex-wrap: wrap;
}
.suggestion {
  cursor: pointer;
  transition: transform 0.2s;
}
.suggestion:hover {
  transform: scale(1.05);
}
.message {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  max-width: 80%;
}
.message.user {
  margin-left: auto;
  flex-direction: row-reverse;
}
.message-content {
  background: #f4f4f5;
  padding: 12px 16px;
  border-radius: 12px;
  max-width: 100%;
  word-break: break-word;
}
.message.user .message-content {
  background: #ecf5ff;
}
.message-images {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.message-image {
  max-width: 150px;
  max-height: 120px;
  border-radius: 8px;
  object-fit: cover;
}
.message-text {
  font-size: 14px;
  line-height: 1.6;
}
.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 4px 0;
}
.typing-indicator span {
  width: 8px;
  height: 8px;
  background: #909399;
  border-radius: 50%;
  animation: typing 1.4s infinite;
}
.typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.4s; }
@keyframes typing {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
  30% { transform: translateY(-4px); opacity: 1; }
}
.chat-input-area {
  border-top: 1px solid #ebeef5;
  padding: 16px;
}
.image-preview-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  padding: 8px;
  background: #f5f7fa;
  border-radius: 8px;
  flex-wrap: wrap;
}
.preview-item {
  position: relative;
}
.preview-thumb {
  width: 48px;
  height: 48px;
  object-fit: cover;
  border-radius: 6px;
  border: 1px solid #ebeef5;
}
.remove-btn {
  position: absolute;
  top: -6px;
  right: -6px;
  background: #f56c6c;
  color: #fff;
  border-radius: 50%;
  width: 18px;
  height: 18px;
  padding: 0;
}
.image-count {
  font-size: 12px;
  color: #909399;
}
.input-row {
  display: flex;
  gap: 8px;
  align-items: center;
}
.input-row .el-input {
  flex: 1;
}
.doc-item {
  display: flex;
  align-items: center;
  gap: 4px;
  background: #fff;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  padding: 4px 8px;
  font-size: 12px;
}
.doc-icon {
  font-size: 16px;
}
.doc-name {
  max-width: 100px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.message-docs {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.doc-badge {
  background: #f0f9eb;
  border: 1px solid #e1f3d8;
  border-radius: 4px;
  padding: 2px 8px;
  font-size: 12px;
  color: #67c23a;
}
</style>
