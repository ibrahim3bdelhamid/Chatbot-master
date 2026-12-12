import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from chatbot import Chat, AI_UNAVAILABLE_MESSAGE
from chatbot.grammar_corrector import GrammarCorrector

PAIRS = {'': {"pairs": [], "defaults": []}}


class TestAIWithoutOllama(unittest.TestCase):
    """These tests mock Ollama, so they run anywhere."""

    def make_chat(self, **kwargs):
        return Chat(pairs=PAIRS, language="en", **kwargs)

    @patch("chatbot.ollama")
    def test_reply_comes_from_the_model(self, mock_ollama):
        mock_ollama.chat.return_value = {"message": {"content": "Paris is the capital of France."}}
        self.assertEqual(self.make_chat().ai_converse("capital of France?"), "Paris is the capital of France.")

    @patch("chatbot.ollama")
    def test_friendly_message_when_ollama_fails(self, mock_ollama):
        mock_ollama.chat.side_effect = ConnectionError("not running")
        self.assertEqual(self.make_chat().ai_converse("hello"), AI_UNAVAILABLE_MESSAGE)

    @patch("chatbot.ollama", None)
    def test_friendly_message_when_package_missing(self):
        self.assertEqual(self.make_chat().ai_converse("hello"), AI_UNAVAILABLE_MESSAGE)

    @patch("chatbot.ollama")
    def test_model_name_is_a_parameter(self, mock_ollama):
        mock_ollama.chat.return_value = {"message": {"content": "ok"}}
        self.make_chat(ai_model="phi3:mini").ai_converse("hi")
        self.assertEqual(mock_ollama.chat.call_args.kwargs["model"], "phi3:mini")

    @patch("chatbot.ollama")
    def test_learned_response_is_returned_without_calling_the_model(self, mock_ollama):
        chat = self.make_chat()
        with redirect_stdout(io.StringIO()) as out:
            chat.learn_response("What is AI?", "Artificial Intelligence")
        self.assertNotIn("Loss", out.getvalue())
        mock_ollama.chat.reset_mock()
        self.assertEqual(chat.ai_converse("what is ai?"), "Artificial Intelligence")
        mock_ollama.chat.assert_not_called()

    @patch("chatbot.ollama")
    def test_grammar_correction_is_off_by_default(self, mock_ollama):
        mock_ollama.chat.return_value = {"message": {"content": "take vitamin d"}}
        self.assertEqual(self.make_chat().ai_converse("x"), "take vitamin d")
        self.assertEqual(self.make_chat(correct_grammar=True).ai_converse("x"), "Take vitamin d.")


class TestGrammarCorrector(unittest.TestCase):
    def setUp(self):
        self.corrector = GrammarCorrector()

    def test_fixes_broken_contractions(self):
        self.assertEqual(self.corrector.correct("it s fine and we ll go"), "It's fine and we'll go.")
        self.assertEqual(self.corrector.correct("don t worry"), "Don't worry.")

    def test_leaves_single_letters_alone(self):
        self.assertEqual(self.corrector.correct("Take vitamin d daily"), "Take vitamin d daily.")

    def test_keeps_well_formed_sentences(self):
        text = "The result is that Paris is the capital of France."
        self.assertEqual(self.corrector.correct(text), text)

    def test_abbreviations_are_not_capitalised(self):
        self.assertEqual(self.corrector.correct("Use e.g. apples"), "Use e.g. apples.")


if __name__ == "__main__":
    unittest.main()
