import unittest
from lexer import Token, tokenize


class TestLexer(unittest.TestCase):

    def test_heading(self):

        source = 'heading "Hello"'

        expected = [
            Token("KEYWORD", "heading", 1, 1),
            Token("STRING", "Hello", 1, 9),
            Token("NEWLINE", "\n", 1, 16),
            Token("EOF", None, 1, 16)
        ]

        self.assertEqual(tokenize(source), expected)

    def test_number(self):

        tokens = tokenize("size 32")

        self.assertIn(Token("NUMBER", 32, 1, 6), tokens)

    def test_indentation(self):

        source = 'column:\n    heading "Hello"'

        tokens = tokenize(source)

        self.assertIn(Token("INDENT", 4, 2, 5), tokens)
        self.assertIn(Token("DEDENT", 0, 2, 20), tokens)

    def test_invalid_indentation(self):

        source = 'column:\n  heading "Hello"'

        with self.assertRaises(SyntaxError):
            tokenize(source)

    def test_unclosed_string(self):

        with self.assertRaises(SyntaxError):
            tokenize('heading "Hello')

    def test_unexpected_character(self):

        with self.assertRaises(SyntaxError):
            tokenize("@")

    def test_component_parameters(self):

        tokens = tokenize("component Stage(name, shade):")

        expected = [
            ("KEYWORD", "component"),
            ("IDENTIFIER", "Stage"),
            ("LPAREN", "("),
            ("IDENTIFIER", "name"),
            ("COMMA", ","),
            ("IDENTIFIER", "shade"),
            ("RPAREN", ")"),
            ("COLON", ":"),
            ("NEWLINE", "\n"),
            ("EOF", None)
        ]

        self.assertEqual([token[:2] for token in tokens], expected)

    def test_component_arguments(self):

        tokens = tokenize('use Stage("Lexer", navy, 20)')

        expected = [
            ("KEYWORD", "use"),
            ("IDENTIFIER", "Stage"),
            ("LPAREN", "("),
            ("STRING", "Lexer"),
            ("COMMA", ","),
            ("IDENTIFIER", "navy"),
            ("COMMA", ","),
            ("NUMBER", 20),
            ("RPAREN", ")"),
            ("NEWLINE", "\n"),
            ("EOF", None)
        ]

        self.assertEqual([token[:2] for token in tokens], expected)

    def test_empty_argument_list(self):

        tokens = tokenize("use Arrow()")

        expected = [
            ("KEYWORD", "use"),
            ("IDENTIFIER", "Arrow"),
            ("LPAREN", "("),
            ("RPAREN", ")"),
            ("NEWLINE", "\n"),
            ("EOF", None)
        ]

        self.assertEqual([token[:2] for token in tokens], expected)

    def test_punctuation_inside_string(self):

        tokens = tokenize('text "Hello, World (Fgen)"')

        self.assertIn(
            ("STRING", "Hello, World (Fgen)"),
            [token[:2] for token in tokens]
        )

    def test_component_definition(self):

        source = 'component Arrow:\n    text "↓"'

        expected = [
            ("KEYWORD", "component"),
            ("IDENTIFIER", "Arrow"),
            ("COLON", ":"),
            ("NEWLINE", "\n"),
            ("INDENT", 4),
            ("KEYWORD", "text"),
            ("STRING", "↓"),
            ("NEWLINE", "\n"),
            ("DEDENT", 0),
            ("EOF", None)
        ]

        self.assertEqual([token[:2] for token in tokenize(source)], expected)

    def test_component_usage(self):

        expected = [
            ("KEYWORD", "use"),
            ("IDENTIFIER", "Arrow"),
            ("NEWLINE", "\n"),
            ("EOF", None)
        ]

        self.assertEqual([token[:2] for token in tokenize("use Arrow")], expected)

    def test_component_name_case_sensitivity(self):

        tokens = tokenize("use Arrow\nuse arrow")

        self.assertIn(("IDENTIFIER", "Arrow"), [token[:2] for token in tokens])
        self.assertIn(("IDENTIFIER", "arrow"), [token[:2] for token in tokens])
