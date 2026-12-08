# debug.py — 一步步看数据，不建图
import json
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()

# ========== 第 0 步：看看初始数据长什么样 ==========
print("=== Step 0: 初始 State ===")
state = {
    "messages": [HumanMessage(content="我要退款")],
    "intent": None,
    "order_id": None,
    "collect_count": 0,
}
print("state:", state)
print("state['messages']:", state["messages"])
print("state['messages'][0]:", state["messages"][0])
print("state['messages'][0].content:", state["messages"][0].content)
print("type(state['messages'][0]):", type(state["messages"][0]))
print()

# ========== 第 1 步：调 LLM，看它返回什么 ==========
print("=== Step 1: 调 LLM 识别意图 ===")
api_key = os.environ.get("OPENAI_API_KEY")
print("api_key 前10位:", api_key[:10] if api_key else "None")
model = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=api_key)

last_msg = state["messages"][-1].content
print("用户最后一条消息:", last_msg)

prompt = f"""分析用户消息的意图。只输出 JSON，不要其他文字。
可选意图：query（查订单）、refund（退款）、complaint（投诉）。
用户消息：{last_msg}
输出格式：{{"intent": "query|refund|complaint"}}"""
print("发给 LLM 的 prompt:", prompt)

resp = model.invoke([HumanMessage(content=prompt)])
print("LLM 返回对象:", resp)
print("LLM 返回内容:", resp.content)
print("LLM 返回类型:", type(resp))

# 解析 JSON
try:
    intent = json.loads(resp.content)["intent"]
    print("解析出的 intent:", intent)
except Exception as e:
    print("解析失败:", e)
    intent = "query"

# 更新 state
state["intent"] = intent
print("更新后的 state:", state)
print()

# ========== 第 2 步：模拟 collect_info 节点 ==========
print("=== Step 2: 模拟 collect_info 节点 ===")
print("当前 state['messages']:", state["messages"])
print("当前 state['intent']:", state["intent"])
print("当前 state['order_id']:", state["order_id"])
print("当前 state['collect_count']:", state["collect_count"])
# 这里 collect_info 该做什么？比如问用户要订单号
# 教学用：模拟追问
state["collect_count"] += 1
print("collect_count +1 后:", state["collect_count"])

# ------------ha哈哈哈哈哈h

# ========== Step 3: 用户回答订单号 ==========
print("=== Step 3: 用户回答订单号 ===")
state["messages"].append(HumanMessage(content="订单号是 ORD-12345"))
state["order_id"] = "ORD-12345"
print("更新后 state:", state)
print("order_id:", state["order_id"])
print()

# ========== Step 4: 模拟"处理退款"节点 ==========
print("=== Step 4: 模拟 handle_refund 节点 ===")
print("intent:", state["intent"])
print("order_id:", state["order_id"])
# 这里该做什么：生成退款回复
reply = f"您好，已收到您的退款申请。订单号 {state['order_id']}，我们会在 3 个工作日内处理。"
state["messages"].append(AIMessage(content=reply))
print("AI 回复:", reply)
print("最终 state:", state)