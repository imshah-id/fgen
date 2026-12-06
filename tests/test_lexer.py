import unittest
from lexer import tokenize


class TestLexer(unittest.TestCase):

    def test_comment_only_lines_do_not_change_indentation(self):
        source = (
            '// Before the block\n'
            'column:\n'
            '       // This indentation does not introduce a block.\n'
            '    heading "Hello"\n'
            '// This comment does not close the block.\n'
            '    text "World"\n'
            '  // Final comment without a newline'
        )
        expected = tokenize('column:\n    heading "Hello"\n    text "World"\n')
        self.assertEqual(tokenize(source), expected)

    def test_inline_comments_preserve_newline_and_quoted_slashes(self):
        source = (
            'column: // Block starts on the next line.\n'
            '    text "https://example.com"// EOF after the comment'
        )
        expected = tokenize('column:\n    text "https://example.com"')
        self.assertEqual(tokenize(source), expected)

    def test_comment_only_source_has_no_statements(self):
        self.assertEqual(tokenize('  // Nothing to compile'), [("EOF", None)])

    def test_single_slash_is_not_a_comment(self):
        with self.assertRaises(SyntaxError):
            tokenize('heading "Hello" / not a comment')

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