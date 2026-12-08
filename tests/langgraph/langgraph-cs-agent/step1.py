# 第 1 步：定义 State（共享状态）
# State 是贯穿整张图的“共享内存”。每个节点读它、改它，改完自动传给下一个节点。
from typing import TypedDict, Literal, Optional

class CSState(TypedDict):
    # 对话历史：add_messages 是 reducer，新消息追加而不是覆盖
    messages: list
    # 当前意图
    intent: Optional[Literal["query", "refund", "complaint"]]
    # 订单号（用户提供后填入）
    order_id: Optional[str]
    # 追问计数：防止无限追问
    collect_count: int
