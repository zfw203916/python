import json
import re
from typing import TypedDict, Literal, Optional, Annotated

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

import os
from dotenv import load_dotenv
load_dotenv()

# ========== 第 1 步：State ==========
class CSState(TypedDict):
    messages: Annotated[list, add_messages] # 关键：加 reducer，消息才是追加
    intent: Optional[Literal["query", "refund", "complaint"]]
    order_id: Optional[str]
    collect_count: int
    # fuck_you: Optional[str]

# ========== 模型（需要 OPENAI_API_KEY） ==========
api_key = os.environ["OPENAI_API_KEY"] =  os.environ.get("OPENAI_API_KEY")
model = ChatOpenAI(
    model="gpt-4o-mini", 
    temperature=0,
    api_key=api_key
)

# ========== 第 2 步：Node ==========
def understand_intent(state: CSState):
    last_msg = state["messages"][-1].content          # 注意：用 .content，不是 ["content"]
    prompt = f"""分析用户消息的意图。只输出 JSON，不要其他文字。
可选意图：query（查订单）、refund（退款）、complaint（投诉）。
用户消息：{last_msg}
输出格式：{{"intent": "query|refund|complaint"}}"""
    resp = model.invoke([HumanMessage(content=prompt)])
    try:
        intent = json.loads(resp.content)["intent"]
    except Exception:
        intent = "query"
    return {"intent": intent}

def collect_info(state: CSState):
    last_msg =  state["messages"][-1].content
    if state.get("collect_count", 0) >= 2:
        return {"intent": "complaint", "collect_count": state.get("collect_count", 0) + 1}
    match = re.search(r"[A-Z]-\d+", last_msg)
    if match:
        return {"order_id": match.group(), "collect_count": state.get("collect_count", 0) + 1}
    reply = "请提供您的订单号，格式如 A-1001，方便我为您处理。"
    return {
        "messages": [AIMessage(content=reply)],
        "collect_count": state.get("collect_count", 0) + 1,
    }

def execute_action(state: CSState):
    intent = state.get("intent")
    order_id = state.get("order_id", "未知")
    if intent == "query":
        result = f"订单 {order_id} 状态：已发货，预计明天送达。"
    elif intent == "refund":
        result = f"订单 {order_id} 已为您提交退款申请，3–5 个工作日到账。"
    else:
        result = "已为您转接人工客服，请稍候。"
    return {"messages": [AIMessage(content=result)]}

# ========== 第 3 步：图 ==========
graph = StateGraph(CSState)
graph.add_node("understand", understand_intent)
graph.add_node("collect", collect_info)
graph.add_node("action", execute_action)

graph.add_edge(START, "understand")

def route_by_intent(state: CSState):
    if state["intent"] == "complaint":
        return "action"
    if not state.get("order_id"):
        return "collect"
    return "action"

graph.add_conditional_edges(
    "understand", 
    route_by_intent,
    {"collect": "collect", "action": "action"}
)

def after_collect(state: CSState):
    if state.get("order_id"):
        return "understand"
    return END

graph.add_conditional_edges(
    "collect",
    after_collect,
    {"understand": "understand", END: END}
)
graph.add_edge("action", END)
# ========== 编译 + 持久化 ==========
app = graph.compile(checkpointer=MemorySaver())


# ========== 运行 ==========
if __name__=="__main__":
    config = {"configurable":{"thread_id":"user-001"}}
    print("=== 第 1 轮：我要退款 ===")
    r1 = app.invoke(
        {"messages": [HumanMessage(content="我要退款")], "collect_count": 0},
        config = config,
    )
    print("回复：",r1["messages"][-1].content)

    print("\n=== 第 2 轮：补订单号 ===")
    r2 = app.invoke(
         {"messages": [HumanMessage(content="订单号是 A-1001")]},
         config=config,
    )
    print("回复：", r2["messages"][-1].content)
