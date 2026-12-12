import os
import unittest

from chatbot import Chat, register_call, _function_call

EXAMPLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples", "Example.template")


class TestRegisterCall(unittest.TestCase):

    def setUp(self):
        self._saved = dict(_function_call.__func__)

    def tearDown(self):
        _function_call.__func__.clear()
        _function_call.__func__.update(self._saved)

    def test_bare_decorator_uses_function_name(self):
        @register_call
        def bare_one(session, query):
            return query
        self.assertIn("bare_one", _function_call.__func__)

    def test_empty_parentheses_use_function_name(self):
        @register_call()
        def paren_one(session, query):
            return query
        self.assertIn("paren_one", _function_call.__func__)

    def test_custom_name(self):
        @register_call("customName")
        def anything(session, query):
            return query
        self.assertIn("customName", _function_call.__func__)
        self.assertNotIn("anything", _function_call.__func__)

    def test_decorator_returns_original_function(self):
        def original(session, query):
            return query
        self.assertIs(register_call("returns_same")(original), original)

    def test_duplicate_name_is_rejected(self):
        register_call("dup")(lambda session, query: query)
        with self.assertRaises(ValueError):
            register_call("dup")(lambda session, query: query)

    def test_non_callable_is_rejected(self):
        with self.assertRaises(TypeError):
            register_call("bad")(42)

    def test_invalid_name_type_is_rejected(self):
        with self.assertRaises(TypeError):
            register_call(42)

    def test_registered_function_is_used_by_a_template(self):
        @register_call("whoIs")
        def who_is(session, query):
            return "called with " + query.strip()
        chat = Chat(EXAMPLE)
        self.assertEqual(chat.respond("who is python"), "called with python")


if __name__ == "__main__":
    unittest.main()
