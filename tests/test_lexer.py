import unittest
from lexer import tokenize


class TestLexer(unittest.TestCase):

    def test_hex_color_token_lengths(self):
        for color in ("#abc", "#AbCd", "#2563eb", "#A1b2c3D4"):
            with self.subTest(color=color):
                self.assertIn(("HEX_COLOR", color), tokenize(f"color {color}"))

    def test_rejects_malformed_hex_colors(self):
        for color in ("#", "#12", "#12345", "#1234567", "#123456789",
                      "#ggg", "#123xyz", "#abcdef_", "#１２３"):
            with self.subTest(color=color):
                with self.assertRaisesRegex(SyntaxError, "Invalid hexadecimal color"):
                    tokenize(f"color {color}")

    def test_quoted_hex_color_is_a_string(self):
        self.assertIn(("STRING", "#abc"), tokenize('text "#abc"'))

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

        self.assertEqual(tokens, expected)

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

        self.assertEqual(tokens, expected)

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

        self.assertEqual(tokens, expected)

    def test_punctuation_inside_string(self):

        tokens = tokenize('text "Hello, World (Fgen)"')

        self.assertIn(
            ("STRING", "Hello, World (Fgen)"),
            tokens
        )

    def test_heading(self):

        source = 'heading "Hello"'

        expected = [
            ("KEYWORD", "heading"),
            ("STRING", "Hello"),
            ("NEWLINE", "\n"),
            ("EOF", None)
        ]

        self.assertEqual(tokenize(source), expected)

    def test_number(self):

        tokens = tokenize("size 32")

        self.assertIn(("NUMBER", 32), tokens)

    def test_indentation(self):

        source = 'column:\n    heading "Hello"'

        tokens = tokenize(source)

        self.assertIn(("INDENT", 4), tokens)
        self.assertIn(("DEDENT", 0), tokens)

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

        self.assertEqual(tokenize(source), expected)

    def test_component_usage(self):

        expected = [
            ("KEYWORD", "use"),
            ("IDENTIFIER", "Arrow"),
            ("NEWLINE", "\n"),
            ("EOF", None)
        ]

        self.assertEqual(tokenize("use Arrow"), expected)

    def test_component_name_case_sensitivity(self):

        tokens = tokenize("use Arrow\nuse arrow")

        self.assertIn(("IDENTIFIER", "Arrow"), tokens)
        self.assertIn(("IDENTIFIER", "arrow"), tokens)