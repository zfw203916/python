# 第 2 步：定义 Node（干活函数）
# 每个 Node 就是一个普通 Python 函数：接收当前 State，返回你想更新的 key。

from langchain import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
import json

model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
# ---------- 节点 1：意图识别 ----------
def understand_intent(state:CSState):
    """让 LLM 输出结构化意图"""
    last_msg = state["messages"][-1]["content"]
    prompt = """分析用户消息的意图。只输出 JSON，不要其他文字。
    可选意图：query（查订单）、refund（退款）、complaint（投诉）。
    用户消息：{last_msg}
    输出格式：{{"intent":"query|refund|complaint"}}"""

    resp=model.invoke([HumanMessage(content=prompt)])


