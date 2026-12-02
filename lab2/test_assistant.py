from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import Mock
import assistant


class LocalTests(TestCase):
    def setUp(self):
        self.client = Mock()
        self.client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="mock reply"))]
        )

    def test_single_turn_no_history(self):
        assistant.single_turn(self.client, "one")
        assistant.single_turn(self.client, "two")
        sent = self.client.chat.completions.create.call_args.kwargs["messages"]
        self.assertEqual([m["role"] for m in sent], ["system", "user"])
        self.assertEqual(sent[-1]["content"], "two")

    def test_multi_turn_history_and_reset(self):
        chat = assistant.Conversation(self.client, max_turns=1)
        chat.ask("first")
        chat.ask("second")
        sent = self.client.chat.completions.create.call_args.kwargs["messages"]
        self.assertEqual([m["role"] for m in sent], ["system", "user", "assistant", "user"])
        self.assertEqual(len(chat.history), 3)
        chat.reset()
        self.assertEqual(len(chat.history), 1)

    def test_blank_input(self):
        chat = assistant.Conversation(self.client)
        reply, error = chat.ask("  ")
        self.assertIsNone(reply)
        self.assertTrue(error)
        self.client.chat.completions.create.assert_not_called()

    def test_empty_api_reply_does_not_store_history(self):
        self.client.chat.completions.create.return_value.choices[0].message.content = None
        chat = assistant.Conversation(self.client)
        reply, error = chat.ask("test")
        self.assertIsNone(reply)
        self.assertTrue(error)
        self.assertEqual(len(chat.history), 1)


if __name__ == "__main__":
    main()
