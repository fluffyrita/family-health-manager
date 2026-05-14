# Family Health Manager

一个面向家庭的健康管理工具，支持录入和追踪家庭成员的体检指标、用药记录、就医记录，并通过 AI 智能解读检查报告。

## 主要功能

- **健康指标管理**：录入血常规、肝功能、肾功能、血脂、血糖、甲状腺等 12 大类体检指标，自动标注异常值
- **AI 报告解读**：上传检查报告图片或文档，AI 自动识别并录入数据，给出健康建议
- **OCR 识别**：基于 PaddleOCR 的检查报告文字提取
- **影像检查记录**：记录超声、CT、MRI 等影像检查报告
- **用药管理**：记录家庭成员的用药信息，追踪用药状态
- **就医记录**：记录就诊信息，包括医院、科室、诊断、处方等
- **健康趋势**：通过图表查看各项指标的历史变化趋势
- **报告导出**：支持导出 PDF 健康报告
- **局域网访问**：同一网络下的设备均可访问，方便家人共同管理

## 技术栈

- **后端**：Python / FastAPI / SQLAlchemy / SQLite
- **前端**：Vue 3 / Element Plus / ECharts / Vite
- **OCR**：PaddleOCR
- **AI**：兼容 OpenAI 接口的大语言模型（默认 Qwen3-VL）

## 安装依赖

### 后端

```bash
cd backend
pip install -r requirements.txt
```

### 前端

```bash
cd frontend
npm install
```

## 配置

复制环境变量示例文件并填入你的 API Key：

```bash
cp .env.example .env
```

编辑 `.env`，设置以下变量：

```
LLM_API_URL=https://api-inference.modelscope.cn/v1/chat/completions
LLM_API_KEY=your_api_key_here
LLM_MODEL=Qwen/Qwen3-VL-235B-A22B-Instruct
```

> 不配置 API Key 不影响其他功能，仅 AI 聊天和报告解读不可用。

## 启动

一键启动（自动构建前端并启动服务）：

```bash
bash start.sh
```

启动后访问 http://localhost:8001

局域网内其他设备访问 `http://<本机IP>:8001`

## 项目结构

```
├── backend/
│   ├── app/
│   │   ├── main.py          # 应用入口
│   │   ├── config.py        # 配置
│   │   ├── database.py      # 数据库
│   │   ├── models/          # 数据模型
│   │   ├── routers/         # API 路由
│   │   ├── schemas/         # 请求/响应模型
│   │   ├── services/        # 业务逻辑（AI、OCR、解析）
│   │   └── utils/           # 种子数据等工具
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/             # API 调用
│   │   ├── views/           # 页面组件
│   │   ├── router/          # 路由配置
│   │   └── assets/          # 样式
│   └── package.json
├── .env.example
└── start.sh
```

## License

MIT
