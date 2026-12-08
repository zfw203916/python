"""
0-1 LangGraph 入门项目：智能客服工单分诊助手
运行：在项目根目录执行 `uv run python tests/langgraph/triage_bot/app.py`
或在本目录执行 `python app.py`（需已安装 langgraph）
"""

from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


# 1) 定义状态：节点之间共享的数据结构
class TicketState(TypedDict):
    question: str          # 用户输入的问题
    category: str          # 分类结果：billing / tech / general
    priority: str          # 优先级：high / medium / low
    reply: str             # 生成的回复
    steps: list[str]       # 记录流转步骤（便于学习观察）


# 2) 节点函数：读取 state，返回要更新的字段
def classify(state: TicketState) -> dict:
    """根据关键词做意图分类（教学示例用规则，实际可替换为 LLM）。"""
    q = state["question"].lower()
    if any(k in q for k in ["退款", "扣费", "账单", "发票", "支付", "充值", "价格"]):
        category = "billing"
    elif any(k in q for k in ["报错", "bug", "崩溃", "打不开", "登录失败", "接口", "超时", "500"]):
        category = "tech"
    else:
        category = "general"

    return {
        "category": category,
        "steps": state["steps"] + [f"classify -> {category}"],
    }


def handle_billing(state: TicketState) -> dict:
    reply = (
        "【账务支持】已收到你的账务问题。\n"
        f"问题：{state['question']}\n"
        "处理建议：请提供订单号/支付时间/截图，我们将在 1 个工作日内核查。"
    )
    return {
        "priority": "high",
        "reply": reply,
        "steps": state["steps"] + ["handle_billing"],
    }


def handle_tech(state: TicketState) -> dict:
    reply = (
        "【技术支持】已识别为技术问题。\n"
        f"问题：{state['question']}\n"
        "排查建议：1) 复现步骤 2) 报错截图/日志 3) 系统与版本信息。"
    )
    return {
        "priority": "high",
        "reply": reply,
        "steps": state["steps"] + ["handle_tech"],
    }


def handle_general(state: TicketState) -> dict:
    reply = (
        "【咨询支持】已收到你的咨询。\n"
        f"问题：{state['question']}\n"
        "回复：我们已记录问题，如需人工协助可补充更多细节。"
    )
    return {
        "priority": "medium",
        "reply": reply,
        "steps": state["steps"] + ["handle_general"],
    }


def finalize(state: TicketState) -> dict:
    """统一收尾：给回复加上元信息。"""
    final_reply = (
        f"[分类:{state['category']} | 优先级:{state['priority']}]\n"
        f"{state['reply']}\n"
        f"[流转步骤:{' > '.join(state['steps'] + ['finalize'])}]"
    )
    return {
        "reply": final_reply,
        "steps": state["steps"] + ["finalize"],
    }


# 3) 条件路由：根据 state 决定下一个节点
def route_by_category(state: TicketState) -> Literal["billing", "tech", "general"]:
    return state["category"]  # type: ignore[return-value]


# 4) 构建图：节点 + 边 + 条件边
def build_app():
    graph = StateGraph(TicketState)

    # 注册节点
    graph.add_node("classify", classify)
    graph.add_node("billing", handle_billing)
    graph.add_node("tech", handle_tech)
    graph.add_node("general", handle_general)
    graph.add_node("finalize", finalize)

    # 固定边
    graph.add_edge(START, "classify")

    # 条件边：classify 之后按 category 路由
    graph.add_conditional_edges(
        "classify",
        route_by_category,
        {
            "billing": "billing",
            "tech": "tech",
            "general": "general",
        },
    )

    # 各分支汇合到 finalize，再结束
    graph.add_edge("billing", "finalize")
    graph.add_edge("tech", "finalize")
    graph.add_edge("general", "finalize")
    graph.add_edge("finalize", END)

    return graph.compile()


def run_demo():
    app = build_app()

    questions = [
        "我昨天充值扣费了但是账单没更新，能退款吗？",
        "登录时报错500，而且页面一直崩溃打不开",
        "请问你们的服务时间是怎样的？",
    ]

    for q in questions:
        print("=" * 60)
        result = app.invoke(
            {
                "question": q,
                "category": "",
                "priority": "",
                "reply": "",
                "steps": [],
            }
        )
        print(result["reply"])
        print()


if __name__ == "__main__":
    run_demo()
