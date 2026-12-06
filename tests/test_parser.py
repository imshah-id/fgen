import unittest
from lexer import tokenize
from parser import Parser


class TestParser(unittest.TestCase):

    def test_content_parameter_reference(self):

        source = '''
component Stage(name):
    heading name
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(
            ast[0]["children"][0]["value"],
            ("PARAMETER", "name")
        )

    def test_numeric_parameter_reference(self):

        source = '''
component Stage(space):
    column:
        padding space
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(
            ast[0]["children"][0]["properties"]["padding"],
            ("PARAMETER", "space")
        )

    def test_color_parameter_reference(self):

        source = '''
component Stage(shade):
    column:
        background shade
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(
            ast[0]["children"][0]["properties"]["background"],
            ("PARAMETER", "shade")
        )

    def test_alignment_parameter_reference(self):

        source = '''
component Stage(direction):
    column:
        align direction
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(
            ast[0]["children"][0]["properties"]["align"],
            ("PARAMETER", "direction")
        )

    def test_parameter_forwarding(self):

        source = '''
component Header(title):
    use Title(title)
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(
            ast[0]["children"][0]["arguments"],
            [("PARAMETER", "title")]
        )

    def test_parameter_scope_isolation(self):

        source = '''
component Stage(name):
    heading name

page Home:
    heading name
'''

        with self.assertRaises(SyntaxError):
            Parser(tokenize(source)).parse()

    def test_literal_not_parameter(self):

        source = '''
component Stage(name):
    heading "name"
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(
            ast[0]["children"][0]["value"],
            "name"
        )


    def test_single_argument(self):

        ast = Parser(tokenize(
            'use Stage("Lexer")'
        )).parse()

        self.assertEqual(
            ast[0]["arguments"],
            [("STRING", "Lexer")]
        )

    def test_multiple_arguments(self):

        ast = Parser(tokenize(
            'use Stage("Lexer", navy, 20)'
        )).parse()

        self.assertEqual(
            ast[0]["arguments"],
            [
                ("STRING", "Lexer"),
                ("IDENTIFIER", "navy"),
                ("NUMBER", 20)
            ]
        )

    def test_argumentless_usage(self):

        ast = Parser(tokenize(
            "use Arrow"
        )).parse()

        self.assertEqual(ast[0]["arguments"], [])

    def test_empty_argument_list(self):

        ast = Parser(tokenize(
            "use Arrow()"
        )).parse()

        self.assertEqual(ast[0]["arguments"], [])

    def test_missing_argument_comma(self):

        with self.assertRaises(SyntaxError):

            Parser(tokenize(
                'use Stage("Lexer" navy)'
            )).parse()

    def test_trailing_argument_comma(self):

        with self.assertRaises(SyntaxError):

            Parser(tokenize(
                'use Stage("Lexer",)'
            )).parse()

    def test_unclosed_argument_list(self):

        with self.assertRaises(SyntaxError):

            Parser(tokenize(
                'use Stage("Lexer"'
            )).parse()

    def test_single_parameter(self):

        source = '''
component Stage(name):
    text "Stage"
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(
            ast[0]["parameters"], ["name"]
        )

    def test_multiple_parameters(self):

        source = '''
component Stage(name, shade, space):
    text "Stage"
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(
            ast[0]["parameters"],
            ["name", "shade", "space"]
        )

    def test_parameterless_component(self):

        source = '''
component Arrow:
    text "Down"
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(ast[0]["parameters"], [])

    def test_empty_parameter_list(self):

        source = '''
component Arrow():
    text "Down"
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(ast[0]["parameters"], [])

    def test_duplicate_parameter(self):

        source = '''
component Stage(name, name):
    text "Stage"
'''

        with self.assertRaisesRegex(
            SyntaxError, "Duplicate parameter: name"
        ):
            Parser(tokenize(source)).parse()

    def test_missing_parameter_comma(self):

        source = '''
component Stage(name shade):
    text "Stage"
'''

        with self.assertRaises(SyntaxError):
            Parser(tokenize(source)).parse()

    def test_invalid_parameter_type(self):

        source = '''
component Stage(20):
    text "Stage"
'''

        with self.assertRaises(SyntaxError):
            Parser(tokenize(source)).parse()

    def test_heading(self):

        ast = Parser(
            tokenize('heading "Hello"')
        ).parse()

        self.assertEqual(ast[0]["type"], "heading")
        self.assertEqual(ast[0]["value"], "Hello")

    def test_nested_elements(self):

        source = """
column:
    heading "Hello"
    text "Welcome"
"""

        ast = Parser(tokenize(source)).parse()

        column = ast[0]

        self.assertEqual(column["type"], "column")
        self.assertEqual(len(column["children"]), 2)

        self.assertEqual(
            column["children"][0]["type"],
            "heading"
        )

    def test_properties(self):

        source = """
heading "Hello":
    size 32
    color blue
"""

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(
            ast[0]["properties"],
            {"size": 32, "color": "blue"}
        )

    def test_invalid_property_type(self):

        source = """
heading "Hello":
    size blue
"""

        with self.assertRaises(SyntaxError):
            Parser(tokenize(source)).parse()

    def test_invalid_alignment(self):

        source = """
column:
    align banana
"""

        with self.assertRaises(SyntaxError):
            Parser(tokenize(source)).parse()

    def test_duplicate_property(self):

        source = """
heading "Hello":
    size 32
    size 40
"""

        with self.assertRaises(SyntaxError):
            Parser(tokenize(source)).parse()

    def test_invalid_child(self):

        source = """
heading "Hello":
    text "Invalid child"
"""

        with self.assertRaises(SyntaxError):
            Parser(tokenize(source)).parse()

    def test_component_definition(self):

        source = '''
component Arrow:
    text "↓"
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(ast[0]["type"], "component")
        self.assertEqual(ast[0]["value"], "Arrow")
        self.assertEqual(
            ast[0]["children"][0]["type"], "text"
        )

    def test_component_usage(self):

        source = '''
page Home:
    use Arrow
'''

        ast = Parser(tokenize(source)).parse()

        usage = ast[0]["children"][0]

        self.assertEqual(usage["type"], "use")
        self.assertEqual(usage["value"], "Arrow")

    def test_forward_reference(self):

        source = '''
page Home:
    use Arrow

component Arrow:
    text "↓"
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(ast[0]["type"], "page")
        self.assertEqual(ast[1]["type"], "component")

    def test_component_using_component(self):

        source = '''
component Header:
    use Logo
    text "Welcome"
'''

        ast = Parser(tokenize(source)).parse()

        self.assertEqual(
            ast[0]["children"][0]["type"], "use"
        )

    def test_nested_component(self):

        source = '''
page Home:
    component Arrow:
        text "↓"
'''

        with self.assertRaises(SyntaxError):
            Parser(tokenize(source)).parse()

    def test_invalid_component_property(self):

        source = '''
component Arrow:
    color blue
    text "↓"
'''

        with self.assertRaises(SyntaxError):
            Parser(tokenize(source)).parse()

    def test_invalid_usage_block(self):

        source = '''
use Arrow:
    size 24
'''

        with self.assertRaises(SyntaxError):
            Parser(tokenize(source)).parse()



    def test_component_without_body(self):

        source = "component Arrow:"

        with self.assertRaises(SyntaxError):
            Parser(tokenize(source)).parse()