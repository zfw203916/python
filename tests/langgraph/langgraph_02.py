from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    text : str
    count : int

def node_a(state:State) -> dict:
    return {"text": state["text"] + " -> A"}

def node_b(state:State) -> dict:
    return {
        "text": state["text"] + " -> B",
        "count": state["count"] + 1
    }


def router(state: State):
    return "b" if "go" in state["text"] else END

def should_continue(state: State) -> str:
    return "b" if state["count"] < 3 else END

graph = StateGraph(State)
graph.add_node("a", node_a)
graph.add_node("b", node_b)
graph.add_edge(START, "a")
graph.add_edge("a", "b")
# graph.add_edge("b", END)
# graph.add_conditional_edges("a", router, {"b":"b", END: END})
graph.add_conditional_edges("b", should_continue, {"b": "a", END:END})
app = graph.compile()
# print(f"测试用:{app}")
# print(app.invoke({"text": "start"}))
# print(app.invoke({"text": END}))
# print(app.invoke({"text": "good"}))
print(app.invoke({"text": "start","count":0}))