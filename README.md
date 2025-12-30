# Ascend - AI 量化助手

AI 驱动的股票 K 线分析工具，智能识别买卖点。

## 🎯 核心功能

- 输入股票代码，自动获取 K 线数据
- AI 智能分析，识别有价值的买卖点
- 可视化展示分析结果和买卖信号

## 📦 技术栈

### 前端
- **框架**: Vue 3 + TypeScript
- **样式**: TailwindCSS
- **图表**: ECharts
- **状态管理**: Pinia
- **路由**: Vue Router

### 后端
- **框架**: FastAPI + Python
- **数据源**: 待配置
- **AI 模型**: 待配置

## 📂 项目结构

详见 [项目结构说明](./docs/PROJECT_STRUCTURE.md)

## 🚀 快速开始

### 前端
```bash
cd frontend
npm install
npm run dev
```

### 后端
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## 📝 开发计划

- [ ] 前端基础框架搭建
- [ ] 后端 API 框架搭建
- [ ] 数据源接入
- [ ] K 线图表展示
- [ ] AI 分析功能
- [ ] 买卖点标注

## 🔧 配置

API 配置将在后续添加。

