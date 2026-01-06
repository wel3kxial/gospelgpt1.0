import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

// Translation resources
const resources = {
  en: {
    translation: {
      // App component
      appTitle: "GospelGPT",
      appSubtitle: "Biblical Sermon Q&A Assistant",
      indexButton: "Index Documents",
      reindexButton: "Re-index Documents",
      indexing: "Indexing...",
      indexed: "Indexed",
      notIndexed: "Not Indexed",
      documentsCount: "{{count}} document chunks",

      // Welcome messages
      welcomeTitle: "Welcome to GospelGPT",
      welcomeSubtitle: "Before getting started, please index the documents:",

      // Setup steps
      setupStep1: "Ensure backend is running (python backend/app.py)",
      setupStep2: "Ensure docs directory contains biblical sermon documents",
      setupStep3: "Click the 'Index Documents' button above",
      setupStep4: "Wait for indexing to complete, then start asking questions",
      startIndexing: "Start Indexing Documents",
      indexingInProgress: "Indexing, please wait...",

      // Chat interface
      chatPlaceholder: "Enter your question...",
      send: "Send",
      sending: "Sending...",
      you: "You",
      ai: "AI",
      welcomeChat: "Welcome to GospelGPT",
      welcomeChatDesc: "AI assistant based on biblical sermons",
      tryTheseQuestions: "Try these questions:",

      // Example questions
      exampleQ1: "What is justification by faith?",
      exampleQ2: "How to understand the way of the cross?",
      exampleQ3: "What are Paul's main teachings in Romans?",

      // Footer
      footerText: "Based on Ollama (qwen2.5:7b) + LangChain + ChromaDB",

      // Error messages
      errorBackendConnection: "Cannot connect to backend, please ensure backend is running",
      errorIndexing: "Failed to index documents, please check backend logs",
      errorNoDocuments: "No documents found to index",

      // Success messages
      successIndexed: "Successfully indexed {{count}} document chunks!",

      // Status
      statusHealthy: "Healthy",
      statusIndexed: "Indexed",
      statusNotIndexed: "Not Indexed",
    }
  },
  zh: {
    translation: {
      // App component
      appTitle: "GospelGPT",
      appSubtitle: "圣经讲道智能问答助手",
      indexButton: "索引文档",
      reindexButton: "重新索引文档",
      indexing: "索引中...",
      indexed: "已索引",
      notIndexed: "未索引",
      documentsCount: "{{count}} 个文档块",

      // Welcome messages
      welcomeTitle: "欢迎使用 GospelGPT",
      welcomeSubtitle: "在开始使用之前，请先索引文档：",

      // Setup steps
      setupStep1: "确保后端服务已启动 (python backend/app.py)",
      setupStep2: "确保 docs 目录中有圣经讲道文档",
      setupStep3: "点击上方\"索引文档\"按钮",
      setupStep4: "等待索引完成后即可开始提问",
      startIndexing: "开始索引文档",
      indexingInProgress: "索引中，请稍候...",

      // Chat interface
      chatPlaceholder: "请输入你的问题...",
      send: "发送",
      sending: "发送中...",
      you: "你",
      ai: "AI",
      welcomeChat: "欢迎使用 GospelGPT",
      welcomeChatDesc: "基于圣经讲道的智能问答助手",
      tryTheseQuestions: "试试这些问题：",

      // Example questions
      exampleQ1: "什么是因信称义？",
      exampleQ2: "如何理解十字架的道路？",
      exampleQ3: "保罗在罗马书中的主要教导是什么？",

      // Footer
      footerText: "基于 Ollama (qwen2.5:7b) + LangChain + ChromaDB",

      // Error messages
      errorBackendConnection: "无法连接到后端服务，请确保后端已启动",
      errorIndexing: "索引文档失败，请检查后端日志",
      errorNoDocuments: "未找到可处理的文档",

      // Success messages
      successIndexed: "成功索引 {{count}} 个文档块！",

      // Status
      statusHealthy: "健康",
      statusIndexed: "已索引",
      statusNotIndexed: "未索引",
    }
  }
};

i18n
  .use(initReactI18next)
  .init({
    resources,
    lng: 'en', // Default language is English
    fallbackLng: 'en',
    interpolation: {
      escapeValue: false
    }
  });

export default i18n;
