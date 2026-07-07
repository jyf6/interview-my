# 采访执行引擎 MVP 落地方案

## 1. MVP 目标

本阶段只实现采访执行引擎，不实现规划引擎、模拟对谈、长期全局最优推演。

MVP 需要验证：

1. 受访者可以沿阶段主线自然讲述。
2. 受访者临时跳到其他人生阶段时，系统可以承接、追问，再回到原阶段。
3. 系统可以判断回答是否具体，并决定继续追问、换槽位或收束。
4. 用户抵触、低参与或情绪较重时，系统能降压、换话题或跳过。
5. 每轮对话能沉淀为阶段状态、事实卡片、调试事件，供后台观察。

## 2. 总体架构

```text
Vue3/TS 前端
  |-- 受访者聊天页
  |-- 后台状态流转页
       |
FastAPI API 层
       |
Interview Runtime 执行引擎
  |-- Turn Analyzer 本轮理解
  |-- User State Router 用户状态路由
  |-- Stage Router 阶段路由
  |-- WPA Evaluator 信息满足度判断
  |-- Response Generator 回复生成
  |-- State Writer 状态写入
       |
SQLite MVP 存储
  |-- sessions
  |-- turns
  |-- events
  |-- fact_cards
  |-- conflicts
```

MVP 先采用规则和模板实现，保证无 LLM API Key 也能跑通。后续只需要替换 `TurnAnalyzer`、`UserStateRouter`、`ResponseGenerator` 的实现，即可接入 LLM。

## 3. 技术选型

### 后端

- Python 3.11+
- FastAPI
- Uvicorn
- Pydantic
- SQLite

MVP 暂不强依赖 LangGraph。当前先用明确的状态机代码实现父图/子图思想，后续可迁移到 LangGraph：

- Parent Graph：会话、阶段流转、临时跳转栈。
- Stage Subgraph：阶段槽位、WPA、追问轮数、阶段收束。

### 前端

- Vue 3
- TypeScript
- Vite
- Pinia
- Vue Router
- Element Plus
- @vue-flow/core
- lucide-vue-next

### 本地运行

- Docker Compose 一键启动
- 后端端口：`8000`
- 前端端口：`5173`

## 4. 执行链路

```text
用户输入
 -> 保存用户 turn
 -> Turn Analyzer 抽取人物、地点、时间、跨阶段线索、传记价值
 -> User State Router 判断 normal / mild / strong / resistance / low engagement
 -> Stage Router 判断 stay / temporary_jump / temporary_return / advance / end
 -> WPA Evaluator 判断当前槽位信息满足度
 -> Response Generator 生成下一句采访话术
 -> State Writer 写入状态和调试事件
 -> Fact Extractor 抽取事实卡片
 -> 返回助手回复
```

策略优先级：

```text
抵触 > 重度情绪 > 低参与 > 临时跨阶段跳转 > WPA 追问 > 正常推进
```

## 5. 阶段配置

MVP 阶段：

1. 开场/建立信任
2. 童年往事
3. 求学与青年
4. 职业生涯
5. 家庭与情感
6. 晚年感悟/寄语
7. 收尾

每个阶段包含：

- `stage_id`
- `label`
- `default_rounds`
- `slots`
- `forbidden_topics`
- `handoff_prompt`

每个槽位包含：

- `slot_id`
- `label`
- `weight`
- `max_probe_count`
- `keywords`

## 6. WPA 信息满足度

MVP 使用规则评分：

```text
WPA = 命中关键词、人物、地点、时间、具体事件的加权分
```

评分档位：

```text
WPA >= 0.75：信息基本足够，换槽位或收束
0.45 <= WPA < 0.75：有价值但不够细，追问一轮
WPA < 0.45：回答偏泛，触发低压力记忆锚点追问
```

限制：

- 同一个槽位最多追问 2 轮。
- 超过仍不足则标记 `missing_info`，继续推进。

## 7. 临时跳转与回流

当用户在当前阶段主动提到另一个阶段的强相关记忆时：

```text
if target_stage != current_stage and biographical_value >= 0.7:
  push current_stage/current_slot to focus_stack
  current_stage = target_stage
  temporary_probe_budget = 2
```

回流条件：

```text
temporary_probe_budget <= 0
or temporary WPA >= 0.7
or user returns to original topic
```

回流时：

1. 生成临时阶段事实卡片。
2. pop focus_stack。
3. 回到原阶段和原槽位。

## 8. 用户状态路由

路由类型：

- `normal_interview`
- `mild_emotional_guidance`
- `strong_emotional_guidance`
- `resistance_turn`
- `implicit_low_engagement`

规则：

- 明确不想聊：立即跳过当前话题。
- 重度负面情绪：先安抚，转轻松话题。
- 低参与：降低问题难度，连续两轮后收束。
- 轻度感慨：简短承接后继续。
- 正常：进入阶段追问。

## 9. 前端页面

### 聊天页 `/interview/:sessionId?`

给受访者使用。

模块：

- 顶部阶段进度
- 消息列表
- 输入框
- 跳过当前话题按钮

只展示用户可见信息，不展示内部路由、WPA、栈状态。

### 后台页 `/admin/interviews/:sessionId`

给运营、测试、研发使用。

模块：

- 状态流转图
- turn 时间线
- 当前阶段状态
- 用户路由结果
- focus_stack
- WPA
- fact cards
- debug events

## 10. API 设计

```http
POST /api/interview/sessions
GET  /api/interview/sessions
GET  /api/interview/sessions/{session_id}
POST /api/interview/sessions/{session_id}/turns
POST /api/interview/sessions/{session_id}/skip
GET  /api/admin/interviews/{session_id}/debug-state
```

## 11. 验收标准

- 可以完整创建会话并完成多轮采访。
- 聊天页刷新后可以恢复历史消息。
- 当前阶段和进度显示准确。
- 后台可以看到每轮路由结果、WPA、状态流转事件。
- 临时跳转后可以自动回到原阶段。
- 抵触输入不会被继续追问。
- Docker Compose 可以一键启动。
