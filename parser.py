from lexer import COLOR_TOKEN_TYPES


CONTAINERS = {"page", "column", "row"}

CONTENT = {"heading", "text", "button"}

PROPERTIES = {
    "size": "NUMBER",
    "width": "NUMBER",
    "height": "NUMBER",
    "padding": "NUMBER",
    "spacing": "NUMBER",
    "rounded": "NUMBER",
    "color": "COLOR",
    "background": "COLOR",
    "align": "IDENTIFIER",
    "justify": "IDENTIFIER"
}


class Parser:

    def parse_arguments(self):

        arguments = []

        if self.current()[0] != "LPAREN":
            return arguments

        self.expect("LPAREN")

        if self.current()[0] == "RPAREN":
            self.advance()
            return arguments

        while True:

            token = self.current()

            if token[0] not in {
                "STRING",
                "NUMBER",
                "IDENTIFIER",
                "HEX_COLOR"
            }:
                raise SyntaxError(
                    f"Invalid argument: {token[1]}"
                )

            if (
                token[0] == "IDENTIFIER"
                and token[1] in self.parameters
            ):
                arguments.append(
                    ("PARAMETER", token[1])
                )

            else:
                arguments.append(token)

            self.advance()

            if self.current()[0] != "COMMA":
                break

            self.advance()

        self.expect("RPAREN")

        return arguments

    def parse_parameters(self):

        parameters = []

        if self.current()[0] != "LPAREN":
            return parameters

        self.expect("LPAREN")

        if self.current()[0] == "RPAREN":
            self.advance()
            return parameters

        while True:

            name = self.expect("IDENTIFIER")[1]

            if name in parameters:
                raise SyntaxError(
                    f"Duplicate parameter: {name}"
                )

            parameters.append(name)

            if self.current()[0] != "COMMA":
                break

            self.advance()

        self.expect("RPAREN")

        return parameters

    def __init__(self, tokens):
        self.parameters = set()
        self.tokens = tokens
        self.position = 0
        

    def current(self):
        return self.tokens[self.position]
    

    def advance(self):
        token = self.current()
        self.position += 1
        return token
    

    def expect(self, token_type):

        token = self.current()

        if token[0] != token_type:
            raise SyntaxError(
                f"Expected {token_type}, got {token}"
            )

        return self.advance()


    def parse(self):

        document = []

        while self.current()[0] != "EOF":

            element = self.parse_element(root=True)
            document.append(element)

        return document
    

    def parse_element(self, root=False):

        keyword = self.expect("KEYWORD")[1]

        if keyword == "component":
            return self.parse_component(root)

        if keyword == "use":
            return self.parse_usage()

        if keyword not in CONTAINERS | CONTENT:
            raise SyntaxError(f"Invalid element: {keyword}")

        node = {
            "type": keyword,
            "value": None,
            "properties": {},
            "children": [],
        }

        # Read page name
        if keyword == "page":

            if not root:
                raise SyntaxError("Page cannot be nested")

            node["value"] = self.expect("IDENTIFIER")[1]

        # Read content
        elif keyword in CONTENT:
            node["value"] = self.parse_value("STRING")

        # Check for a nested block
        if self.current()[0] == "COLON":

            self.advance()
            self.expect("NEWLINE")
            self.expect("INDENT")

            self.parse_block(node)

            self.expect("DEDENT")

        else:

            if keyword in CONTAINERS:
                raise SyntaxError(
                    f"{keyword} requires a block"
                )

            self.expect("NEWLINE")

        return node
    

    def parse_block(self, node):

        while self.current()[0] != "DEDENT":

            token = self.current()

            if token[0] == "EOF":
                raise SyntaxError("Unclosed block")

            # Handle properties
            if token[0] == "KEYWORD" and token[1] in PROPERTIES:

                if node["type"] == "component":
                    raise SyntaxError(
                        "Component properties must belong to elements"
                    )

                self.parse_property(node)

            # Handle child elements
            else:

                if node["type"] in CONTENT:
                    raise SyntaxError(
                        "Content elements cannot contain children"
                    )

                child = self.parse_element()
                node["children"].append(child)


    def parse_property(self, node):

        name = self.expect("KEYWORD")[1]
        expected_type = PROPERTIES[name]
        value = self.parse_value(expected_type)

        if name in node["properties"]:
            raise SyntaxError(f"Duplicate property: {name}")

        if name in {"align", "justify", "spacing"}:
            if node["type"] not in CONTAINERS:
                raise SyntaxError(
                    f"{name} requires a layout container"
                )

        if not isinstance(value, tuple):

            if name == "align":
                if value not in {
                    "start", "center", "end", "stretch"
                }:
                    raise SyntaxError(
                        f"Invalid alignment: {value}"
                    )

            if name == "justify":
                if value not in {
                    "start", "center", "end", "between"
                }:
                    raise SyntaxError(
                        f"Invalid justification: {value}"
                    )

        node["properties"][name] = value

        self.expect("NEWLINE")


    def parse_component(self, root):

        if not root:
            raise SyntaxError(
                "Components must be declared at the top level"
            )

        name = self.expect("IDENTIFIER")[1]
        parameters = self.parse_parameters()

        node = {
            "parameters": parameters,
            "type": "component",
            "value": name,
            "properties": {},
            "children": []
        }

        self.expect("COLON")
        self.expect("NEWLINE")
        self.expect("INDENT")

        previous_parameters = self.parameters

        self.parameters = set(parameters)

        try:
            self.parse_block(node)

        finally:
            self.parameters = previous_parameters

        self.expect("DEDENT")

        if not node["children"]:
            raise SyntaxError(
                "Components must contain at least one element"
            )

        return node

    def parse_usage(self):

        name = self.expect("IDENTIFIER")[1]

        arguments = self.parse_arguments()

        self.expect("NEWLINE")

        return {
            "type": "use",
            "value": name,
            "arguments": arguments,
            "properties": {},
            "children": []
        }

    def parse_value(self, expected_type):

        token = self.current()

        if (
            token[0] == "IDENTIFIER"
            and token[1] in self.parameters
        ):
            self.advance()

            return ("PARAMETER", token[1])

        if expected_type == "COLOR":
            if token[0] not in COLOR_TOKEN_TYPES:
                raise SyntaxError(f"Expected color, got {token}")
            return self.advance()[1]

        return self.expect(expected_type)[1]
