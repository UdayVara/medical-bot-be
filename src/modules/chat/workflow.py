from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langchain_ollama import ChatOllama


llm = ChatOllama(
    model="qwen2.5-coder:7b",      # Change to your local model
    temperature=0
)


class ChatState(TypedDict):
    question: str
    answer: str


def chat_node(state: ChatState):

    response = llm.invoke(state["question"])

    return {
        "answer": response.content
    }


graph = StateGraph(ChatState)

graph.add_node("chat", chat_node)

graph.add_edge(START, "chat")
graph.add_edge("chat", END)

chat_workflow = graph.compile()