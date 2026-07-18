from langchain_core.messages import HumanMessage

from src.modules.chat.workflow import chat_workflow


async def AskService(question: str):
    result = chat_workflow.invoke(
        {
            "messages": [
                HumanMessage(content=question)
            ]
        }
    )

    last_message = result["messages"][-1]

    return last_message.content