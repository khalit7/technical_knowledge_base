"""The same finch as a graph. The page prints its three parts one by one, and the whole between the two marks."""
from keyed import open_calls

# shown
import operator, sqlite3
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

# 1. state and nodes
class State(TypedDict):
    messages: Annotated[list, operator.add]

def model(state):
    reply = ask_model(state["messages"])
    return {"messages": [{"role": "assistant",
                          "content": reply}]}

def tool(state):
    name, args = open_calls(state["messages"])[0]
    key = f"closing-time-{len(state['messages'])}"
    return {"messages": [{"role": "tool",
                          "content": act(name, args, key)}]}

# 2. edges
def next_node(state):
    if open_calls(state["messages"]):
        return "tool"
    if state["messages"][-1]["role"] == "assistant":
        return END
    return "model"

graph = StateGraph(State)
graph.add_node(model)
graph.add_node(tool)
graph.add_edge(START, "model")
graph.add_conditional_edges("model", next_node)
graph.add_conditional_edges("tool", next_node)

# 3. saving, the name, going on
# False: may be used from several threads
database = sqlite3.connect("runs.db", check_same_thread=False)
saver = SqliteSaver(database)
app = graph.compile(checkpointer=saver)

def work(task, durability="sync"):
    name = {"configurable": {"thread_id": "closing-time"}}
    if saver.get(name):
        start = None
    else:
        start = {"messages": first_messages(task)}
    end = app.invoke(start, name, durability=durability)
    return end["messages"][-1]["content"]
# end
