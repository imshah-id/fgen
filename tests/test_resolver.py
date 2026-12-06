import unittest

from lexer import tokenize
from parser import Parser
from resolver import (
    collect_components,
    validate_components,
    build_dependency_graph,
    bind_arguments,
    resolve_components,
    resolve_value,
    resolve_properties
)


class TestResolver(unittest.TestCase):

    def test_string_substitution(self):

        result = resolve_value(
            ("PARAMETER", "name"),
            {"name": ("STRING", "Lexer")},
            "STRING"
        )

        self.assertEqual(result, "Lexer")

    def test_number_substitution(self):

        result = resolve_value(
            ("PARAMETER", "space"),
            {"space": ("NUMBER", 20)},
            "NUMBER"
        )

        self.assertEqual(result, 20)

    def test_identifier_substitution(self):

        result = resolve_value(
            ("PARAMETER", "shade"),
            {"shade": ("IDENTIFIER", "navy")},
            "IDENTIFIER"
        )

        self.assertEqual(result, "navy")

    def test_invalid_substitution_type(self):

        with self.assertRaisesRegex(
            SyntaxError, "Invalid parameter type"
        ):
            resolve_value(
                ("PARAMETER", "space"),
                {"space": ("STRING", "Hello")},
                "NUMBER"
            )

    def test_literal_preservation(self):

        result = resolve_value(
            "name",
            {"name": ("STRING", "Lexer")},
            "STRING"
        )

        self.assertEqual(result, "name")

    def test_valid_alignment_substitution(self):

        result = resolve_properties(
            {"align": ("PARAMETER", "direction")},
            {"direction": ("IDENTIFIER", "center")}
        )

        self.assertEqual(result, {"align": "center"})

    def test_invalid_alignment_substitution(self):

        with self.assertRaisesRegex(
            SyntaxError, "Invalid alignment"
        ):
            resolve_properties(
                {"align": ("PARAMETER", "direction")},
                {"direction": ("IDENTIFIER", "banana")}
            )

    def test_invalid_justification_substitution(self):

        with self.assertRaisesRegex(
            SyntaxError, "Invalid justification"
        ):
            resolve_properties(
                {"justify": ("PARAMETER", "direction")},
                {"direction": ("IDENTIFIER", "banana")}
            )


    def test_argument_binding(self):

        component = {
            "value": "Stage",
            "parameters": ["name", "shade", "space"]
        }

        arguments = [
            ("STRING", "Lexer"),
            ("IDENTIFIER", "navy"),
            ("NUMBER", 20)
        ]

        bindings = bind_arguments(
            component, arguments
        )

        self.assertEqual(
            bindings,
            {
                "name": ("STRING", "Lexer"),
                "shade": ("IDENTIFIER", "navy"),
                "space": ("NUMBER", 20)
            }
        )

    def test_missing_arguments(self):

        component = {
            "value": "Stage",
            "parameters": ["name"]
        }

        with self.assertRaisesRegex(
            SyntaxError,
            "Component Stage expects 1 arguments, got 0"
        ):
            bind_arguments(component, [])

    def test_excess_arguments(self):

        component = {
            "value": "Arrow",
            "parameters": []
        }

        with self.assertRaises(SyntaxError):
            bind_arguments(
                component,
                [("STRING", "Extra")]
            )

    def test_parameterless_binding(self):

        component = {
            "value": "Arrow",
            "parameters": []
        }

        self.assertEqual(
            bind_arguments(component, []),
            {}
        )

    def test_forwarded_argument_binding(self):

        component = {
            "value": "Title",
            "parameters": ["name"]
        }

        parent_bindings = {
            "title": ("STRING", "Welcome")
        }

        bindings = bind_arguments(
            component,
            [("PARAMETER", "title")],
            parent_bindings
        )

        self.assertEqual(
            bindings,
            {"name": ("STRING", "Welcome")}
        )

    def test_undefined_forwarded_parameter(self):

        component = {
            "value": "Title",
            "parameters": ["name"]
        }

        with self.assertRaisesRegex(
            SyntaxError, "Undefined parameter: title"
        ):
            bind_arguments(
                component,
                [("PARAMETER", "title")]
            )

    def test_independent_bindings(self):

        component = {
            "value": "Stage",
            "parameters": ["name"]
        }

        first = bind_arguments(
            component,
            [("STRING", "Lexer")]
        )

        second = bind_arguments(
            component,
            [("STRING", "Parser")]
        )

        self.assertEqual(
            first["name"], ("STRING", "Lexer")
        )

        self.assertEqual(
            second["name"], ("STRING", "Parser")
        )

        self.assertIsNot(first, second)

    def test_independent_component_instances(self):

        source = '''
component Arrow:
    text "Down":
        color blue

page Home:
    use Arrow
    use Arrow
'''

        ast = Parser(tokenize(source)).parse()

        resolved = resolve_components(ast)

        first = resolved[0]["children"][0]
        second = resolved[0]["children"][1]

        first["properties"]["color"] = "red"

        self.assertEqual(
            first["properties"]["color"], "red"
        )

        self.assertEqual(
            second["properties"]["color"], "blue"
        )

        self.assertIsNot(first, second)

        self.assertIsNot(
            first["properties"],
            second["properties"]
        )

    def validate_source(self, source):

        ast = Parser(tokenize(source)).parse()

        components, render_nodes = collect_components(ast)

        validate_components(components, render_nodes)

    def test_valid_dependency(self):

        source = '''
component Header:
    use Logo

component Logo:
    heading "Fgen"

page Home:
    use Header
'''

        self.validate_source(source)

    def test_undefined_component(self):

        source = '''
page Home:
    use Missing
'''

        with self.assertRaisesRegex(
            SyntaxError, "Undefined component: Missing"
        ):
            self.validate_source(source)

    def test_undefined_nested_reference(self):

        source = '''
component Header:
    column:
        use Missing
'''

        with self.assertRaisesRegex(
            SyntaxError, "Undefined component: Missing"
        ):
            self.validate_source(source)

    def test_self_reference(self):

        source = '''
component A:
    use A
'''

        with self.assertRaisesRegex(
            SyntaxError, "A -> A"
        ):
            self.validate_source(source)

    def test_circular_dependency(self):

        source = '''
component A:
    use B

component B:
    use C

component C:
    use A
'''

        with self.assertRaisesRegex(
            SyntaxError, "A -> B -> C -> A"
        ):
            self.validate_source(source)

    def test_shared_dependency(self):

        source = '''
component A:
    use B
    use C

component B:
    use D

component C:
    use D

component D:
    text "Shared component"

page Home:
    use A
'''

        self.validate_source(source)

    def test_case_sensitive_reference(self):

        source = '''
component Arrow:
    text "Down"

page Home:
    use arrow
'''

        with self.assertRaisesRegex(
            SyntaxError, "Undefined component: arrow"
        ):
            self.validate_source(source)

    def test_dependency_graph(self):

        source = '''
component A:
    use B
    use B

component B:
    text "Hello"
'''

        ast = Parser(tokenize(source)).parse()

        components, _ = collect_components(ast)

        graph = build_dependency_graph(components)

        self.assertEqual(
            graph,
            {"A": ["B"], "B": []}
        )

    def test_collect_component(self):

        source = '''
component Arrow:
    text "↓"
'''

        ast = Parser(tokenize(source)).parse()

        components, render_nodes = collect_components(ast)

        self.assertIn("Arrow", components)
        self.assertEqual(render_nodes, [])

    def test_separate_renderable_nodes(self):

        source = '''
component Arrow:
    text "↓"

page Home:
    use Arrow
'''

        ast = Parser(tokenize(source)).parse()

        components, render_nodes = collect_components(ast)

        self.assertEqual(len(components), 1)
        self.assertEqual(len(render_nodes), 1)
        self.assertEqual(render_nodes[0]["type"], "page")

    def test_duplicate_component(self):

        source = '''
component Arrow:
    text "↓"

component Arrow:
    text "↑"
'''

        ast = Parser(tokenize(source)).parse()

        with self.assertRaises(SyntaxError):
            collect_components(ast)

    def test_case_sensitive_names(self):

        source = '''
component Arrow:
    text "↓"

component arrow:
    text "↑"
'''

        ast = Parser(tokenize(source)).parse()

        components, _ = collect_components(ast)

        self.assertEqual(len(components), 2)

    def test_forward_reference_collection(self):

        source = '''
page Home:
    use Arrow

component Arrow:
    text "↓"
'''

        ast = Parser(tokenize(source)).parse()

        components, render_nodes = collect_components(ast)

        self.assertIn("Arrow", components)
        self.assertEqual(render_nodes[0]["type"], "page")