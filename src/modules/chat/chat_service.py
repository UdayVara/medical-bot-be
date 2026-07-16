from src.modules.chat.workflow import chat_workflow


async def AskService(question: str):

    result = chat_workflow.invoke(
        {
            "question": question,
            "answer": ""
        }
    )

    return result["answer"]