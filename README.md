# 采访执行引擎 MVP

这是一个可本地运行的采访执行引擎 MVP，包含：

- FastAPI 后端
- Vue3 + TypeScript 前端
- 受访者聊天页
- 后台状态流转页
- SQLite 本地持久化
- Docker Compose 启动配置

方案文档见：

```text
docs/mvp-execution-engine-plan.md
```

## 本地直接运行

后端：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

前端：

```powershell
cd frontend
npm install
npm run dev
```

访问：

```text
聊天页：http://localhost:5173/interview
后台页：http://localhost:5173/admin/interviews
API 文档：http://localhost:8000/docs
```

## Docker 运行

```powershell
docker compose up --build
```

访问：

```text
聊天页：http://localhost:5173/interview
后台页：http://localhost:5173/admin/interviews
API 文档：http://localhost:8000/docs
```

## MVP 说明

当前版本使用规则和模板实现执行引擎，保证无 LLM API Key 也能跑通完整流程。

后续可替换这些模块接入 LLM：

- `TurnAnalyzer`
- `UserStateRouter`
- `ResponseGenerator`

核心后端文件：

```text
backend/app/services/engine.py
backend/app/services/stages.py
backend/app/services/store.py
```

核心前端页面：

```text
frontend/src/views/ChatPage.vue
frontend/src/views/AdminListPage.vue
frontend/src/views/AdminDebugPage.vue
```
