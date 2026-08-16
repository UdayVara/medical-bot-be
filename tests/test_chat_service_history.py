import unittest
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from langchain_core.messages import AIMessage
from src.models.base import Base
from src.models.conversation import Conversation
from src.models.messages import Message
from src.models.user import User
from src.modules.chat.chat_controller import ask
from src.modules.chat.chat_service import AskService
from src.modules.chat.Schemas.ChatSchema import AskPayload


class ChatHistoryTestCase(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)

        with Session(self.engine) as db:
            self.user = User(
                id=uuid4(),
                name="Test User",
                email="test@example.com",
                password="secret",
            )
            self.conversation = Conversation(
                id=uuid4(),
                title="Test Conversation",
                user_id=self.user.id,
                is_public=False,
            )
            db.add_all([self.user, self.conversation])
            db.commit()

            self.conversation_id = self.conversation.id
            db.add_all([
                Message(
                    conversation_id=self.conversation_id,
                    role="user",
                    content="Hello",
                ),
                Message(
                    conversation_id=self.conversation_id,
                    role="assistant",
                    content="Hi there",
                ),
            ])
            db.commit()

    async def test_passes_history_to_ai(self):
        with Session(self.engine) as db:
            with patch("src.modules.chat.chat_service.chat_workflow.invoke") as invoke_mock:
                invoke_mock.return_value = {"messages": [AIMessage(content="Sure")]}

                answer = await AskService(
                    question="How are you?",
                    db=db,
                    conversation_id=self.conversation_id,
                )

                invoke_mock.assert_called_once()
                args, kwargs = invoke_mock.call_args
                self.assertIsInstance(args[0], dict)
                passed_messages = args[0]["messages"]
                self.assertEqual(len(passed_messages), 3)
                self.assertEqual(passed_messages[0].content, "Hello")
                self.assertEqual(passed_messages[1].content, "Hi there")
                self.assertEqual(passed_messages[2].content, "How are you?")
                self.assertEqual(answer, "Sure")

    async def test_ask_controller_returns_plain_text_answer(self):
        user_id = str(uuid4())

        with patch("src.modules.chat.chat_controller.AskService", new=AsyncMock(return_value="Hey there!")):
            response = await ask(
                body=AskPayload(query="Hello", conversationId=self.conversation_id),
                user={"id": user_id},
                db=None,
            )

            self.assertEqual(response, "Hey there!")


if __name__ == "__main__":
    unittest.main()
