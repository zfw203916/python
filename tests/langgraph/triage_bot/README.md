# 0-1 LangGraph 入门项目：智能客服工单分诊助手

## 1. 项目目标（你将学到什么）
用 LangGraph 从 0 搭一个**可运行**的小项目：输入用户问题 → 自动分类 → 按类别路由到不同处理节点 → 生成回复并统一收尾输出。

你会掌握 LangGraph 最核心的 5 个概念：
1. **State（状态）**：节点间共享的数据“黑板”。
2. **Node（节点）**：一个个处理函数，读 state、返回更新。
3. **Edge（边）**：固定流转，A 执行完去 B。
4. **Conditional Edge（条件边）**：根据 state 动态选择下一跳（分支/路由）。
5. **Graph 编译与执行**：`StateGraph(...).compile()` → `app.invoke(input)`。

## 2. 项目结构
```text
tests/langgraph/triage_bot/
├── README.md   # 手把手教程（本文件）
└── app.py      # 完整可运行代码
```

## 3. 前置准备（第 0 步）
- Python 3.11+（本仓库环境已满足）
- 已安装 `langgraph`（本仓库 `pyproject.toml` 已包含 `langgraph>=1.2.11`）
- 无需 API Key：示例使用**规则分类**，保证离线可跑通；学会图结构后可把节点替换为 LLM 调用。

## 4. 手把手落地步骤

### Step 1：理解“状态 State”
在 `app.py` 中先定义 `TicketState`（TypedDict）：
- `question`：用户输入
- `category`：分类结果（billing/tech/general）
- `priority`：优先级
- `reply`：回复内容
- `steps`：流转轨迹（学习观察用）

> 要点：State 是图的“共享内存”。节点不直接互相传参，而是通过读写 state 协作。

### Step 2：写节点函数（Node）
每个节点是普通 Python 函数：`def node(state) -> dict`，返回**部分字段更新**。
- `classify`：根据关键词判断类别，写入 `category` 和 `steps`
- `handle_billing / handle_tech / handle_general`：按类别生成 `reply`、`priority`
- `finalize`：汇总格式化最终输出

> 要点：节点职责单一，便于测试和替换（比如把 `classify` 换成 LLM 分类）。

### Step 3：写路由函数（Conditional Edge 的决策器）
`route_by_category(state)` 读取 `state["category"]` 并返回下一节点名。返回值必须与条件边映射里的 key 对应。

### Step 4：把节点“连成图”
在 `build_app()` 中：
1. `graph = StateGraph(TicketState)`
2. `add_node(...)` 注册 5 个节点
3. `add_edge(START, "classify")` 入口
4. `add_conditional_edges("classify", route_by_category, {...})` 分支路由
5. 三个处理分支都 `add_edge(..., "finalize")` 汇合
6. `add_edge("finalize", END)` 结束
7. `return graph.compile()` 编译成可执行应用

图的逻辑：
```text
START -> classify --(billing)--> handle_billing --\
                 --(tech)-----> handle_tech    ----> finalize -> END
                 --(general)--> handle_general --/
```

### Step 5：运行与验证
在仓库根目录执行：
```bash
cd /Users/frank/Desktop/workspace/my-test-framework
uv run python tests/langgraph/triage_bot/app.py
```
或在本目录执行：
```bash
cd /Users/frank/Desktop/workspace/my-test-framework/tests/langgraph/triage_bot
uv run python app.py
```

预期：输出 3 条示例问题的分诊结果，分别路由到 `billing / tech / general`，并打印 `[流转步骤: ...]` 轨迹。

### Step 6：动手改一改（从“会跑”到“会改”）
按顺序尝试，每次改完就运行验证：
1. **加类别**：在 `classify` 增加 `account`（账号类）关键词；新增 `handle_account` 节点；在条件边映射和汇合边中接入。
2. **改优先级规则**：如包含“紧急/马上”则 priority 提升为 high。
3. **扩展 State**：增加 `ticket_id` 字段，在 `classify` 或 `finalize` 生成并输出。
4. **换成 LLM（进阶）**：把 `classify`/某个 handler 内部改为调用模型生成结构化结果，State/图结构不变。

## 5. 核心代码对照（理解用）
- State：`class TicketState(TypedDict)` —— 定义共享字段
- 节点：`def classify(state) -> dict` —— 返回增量更新
- 路由：`def route_by_category(state)` + `add_conditional_edges(...)`
- 执行：`app = build_app(); app.invoke({...初始state...})`

## 6. 常见问题
- **`KeyError`/字段缺失**：`invoke` 的初始输入需包含 State 用到的字段（示例已给全）。
- **条件边路由不到**：路由函数返回值必须是 `add_conditional_edges` 映射中的 key，且对应节点已 `add_node`。
- **状态没更新**：节点必须 `return {...}` 要更新的字段；未返回的字段保持原值（本示例对列表用拼接生成新值）。
- **想可视化图**：可在安装绘图依赖后调用 `app.get_graph().draw_mermaid()` 输出 Mermaid 文本（可选）。

## 7. 下一步学习路线
1. 多轮对话/循环边（节点可指回自身或前序节点，需终止条件）
2. 工具调用与 Agent（LLM 决策 + tool 节点）
3. 持久化与 Checkpointer（断点/记忆）
4. 并行分支与子图（复杂工作流拆分）

对应本目录最小示例：`../langgraph_01.py`（线性两节点），本项目在其基础上增加了**条件路由与分支汇合**，是从 0 到 1 的关键一步。
