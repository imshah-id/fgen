import unittest
from compiler import compile_source


class TestCompiler(unittest.TestCase):

    def test_unused_component_missing_argument(self):

        source = '''
component Title(name):
    heading name

component Header:
    use Title

page Home:
    text "Welcome"
'''

        with self.assertRaisesRegex(
            SyntaxError, "expects 1 arguments, got 0"
        ):
            compile_source(source)

    def test_unused_component_excess_arguments(self):

        source = '''
component Arrow:
    text "Down"

component Header:
    use Arrow("Extra")

page Home:
    text "Welcome"
'''

        with self.assertRaisesRegex(
            SyntaxError, "expects 0 arguments, got 1"
        ):
            compile_source(source)

    def test_valid_unused_parameter_forwarding(self):

        source = '''
component Title(name):
    heading name

component Header(title):
    use Title(title)

page Home:
    text "Welcome"
'''

        html = compile_source(source)

        self.assertIn("Welcome", html)


    def test_parameterized_component(self):

        source = '''
component Stage(name, shade, space):
    column:
        background shade
        padding space

        heading name

page Home:
    use Stage("Lexer", navy, 20)
    use Stage("Parser", darkgreen, 30)
'''

        expected = '''
page Home:
    column:
        background navy
        padding 20

        heading "Lexer"

    column:
        background darkgreen
        padding 30

        heading "Parser"
'''

        self.assertEqual(
            compile_source(source),
            compile_source(expected)
        )

    def test_nested_parameter_forwarding(self):

        source = '''
component Title(name):
    heading name

component Header(title):
    use Title(title)

page Home:
    use Header("Welcome")
'''

        expected = '''
page Home:
    heading "Welcome"
'''

        self.assertEqual(
            compile_source(source),
            compile_source(expected)
        )

    def test_parameter_literal_preservation(self):

        source = '''
component Stage(name):
    heading name
    text "name"

page Home:
    use Stage("Lexer")
'''

        expected = '''
page Home:
    heading "Lexer"
    text "name"
'''

        self.assertEqual(
            compile_source(source),
            compile_source(expected)
        )

    def test_parameter_missing_argument(self):

        source = '''
component Stage(name):
    heading name

page Home:
    use Stage
'''

        with self.assertRaisesRegex(
            SyntaxError, "expects 1 arguments, got 0"
        ):
            compile_source(source)

    def test_parameter_excess_argument(self):

        source = '''
component Stage(name):
    heading name

page Home:
    use Stage("Lexer", "Parser")
'''

        with self.assertRaisesRegex(
            SyntaxError, "expects 1 arguments, got 2"
        ):
            compile_source(source)

    def test_invalid_text_parameter_type(self):

        source = '''
component Stage(name):
    heading name

page Home:
    use Stage(20)
'''

        with self.assertRaisesRegex(
            SyntaxError, "Invalid parameter type"
        ):
            compile_source(source)

    def test_invalid_numeric_parameter_type(self):

        source = '''
component Stage(space):
    column:
        padding space

page Home:
    use Stage("Large")
'''

        with self.assertRaisesRegex(
            SyntaxError, "Invalid parameter type"
        ):
            compile_source(source)

    def test_invalid_alignment_parameter(self):

        source = '''
component Stage(direction):
    column:
        align direction

page Home:
    use Stage(banana)
'''

        with self.assertRaisesRegex(
            SyntaxError, "Invalid alignment"
        ):
            compile_source(source)

    def test_invalid_justification_parameter(self):

        source = '''
component Stage(direction):
    row:
        justify direction

page Home:
    use Stage(banana)
'''

        with self.assertRaisesRegex(
            SyntaxError, "Invalid justification"
        ):
            compile_source(source)

    def test_parameter_html_escaping(self):

        source = '''
component Message(content):
    text content

page Home:
    use Message("<script>")
'''

        html = compile_source(source)

        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>", html)


    def test_repeated_component(self):

        source = '''
component Arrow:
    text "Down":
        size 24

page Home:
    use Arrow
    use Arrow
'''

        expected = '''
page Home:
    text "Down":
        size 24
    text "Down":
        size 24
'''

        self.assertEqual(
            compile_source(source),
            compile_source(expected)
        )

    def test_nested_component_expansion(self):

        source = '''
page Home:
    use Header

component Header:
    use Logo
    text "Welcome"

component Logo:
    heading "Fgen"
'''

        expected = '''
page Home:
    heading "Fgen"
    text "Welcome"
'''

        self.assertEqual(
            compile_source(source),
            compile_source(expected)
        )

    def test_unused_component(self):

        source = '''
component Hidden:
    text "Invisible"

page Home:
    heading "Visible"
'''

        html = compile_source(source)

        self.assertNotIn("Invisible", html)
        self.assertIn("Visible", html)

    def test_undefined_component_compilation(self):

        source = '''
page Home:
    use Missing
'''

        with self.assertRaisesRegex(
            SyntaxError, "Undefined component"
        ):
            compile_source(source)

    def test_circular_component_compilation(self):

        source = '''
component A:
    use B

component B:
    use A

page Home:
    use A
'''

        with self.assertRaisesRegex(
            SyntaxError, "Circular component dependency"
        ):
            compile_source(source)

    def test_duplicate_component_compilation(self):

        source = '''
component Arrow:
    text "Down"

component Arrow:
    text "Up"

page Home:
    use Arrow
'''

        with self.assertRaisesRegex(
            SyntaxError, "Duplicate component"
        ):
            compile_source(source)

    def test_complete_page(self):

        source = """
page Home:
    background white

    column:
        spacing 20

        heading "Hello":
            size 32
            color navy

        button "Continue"
"""

        html = compile_source(source)

        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("<title>Home</title>", html)
        self.assertIn("background-color: white;", html)
        self.assertIn("font-size: 32px;", html)
        self.assertIn("color: navy;", html)
        self.assertIn("gap: 20px;", html)
        self.assertIn("<button>Continue</button>", html)

    def test_invalid_program(self):

        source = 'heading 123'

        with self.assertRaises(SyntaxError):
            compile_source(source)

    def test_reports_error_locations(self):
        cases = [
            ('column:\n\n    heading @', 'Unexpected character', 3, 13),
            ('column:\n    heading "Hello', 'Unclosed string', 2, 13),
            ('column:\n  heading "Hello"', 'Expected four spaces', 2, 3),
            ('column:\n\theading "Hello"', 'Use spaces instead of tabs', 2, 1),
            ('column:\n    heading 123', 'Expected STRING', 2, 13),
            ('column:\n    align banana', 'Invalid alignment', 2, 11),
            ('component Item(name, name):\n    text name', 'Duplicate parameter', 1, 22),
            ('use Item(,)', 'Invalid argument', 1, 10),
            ('column:', 'Expected INDENT', 1, 8),
        ]
        for source, message, line, column in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(
                    SyntaxError, f"{message}.*line {line}, column {column}"
                ):
                    compile_source(source)

    def test_empty_program(self):

        html = compile_source("")

        self.assertIn("<body>", html)
        self.assertIn("</body>", html)
