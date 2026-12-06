from lexer import COLOR_TOKEN_TYPES


PROPERTY_TYPES = {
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

def validate_argument_counts(nodes, components):

    for node in nodes:

        if node["type"] == "use":

            name = node["value"]

            component = components[name]

            expected = len(
                component.get("parameters", [])
            )

            actual = len(
                node.get("arguments", [])
            )

            if expected != actual:
                raise SyntaxError(
                    f"Component {name} expects "
                    f"{expected} arguments, "
                    f"got {actual}"
                )

        validate_argument_counts(
            node["children"],
            components
        )

def resolve_properties(properties, bindings):

    resolved = {}

    for name, value in properties.items():

        value = resolve_value(
            value,
            bindings,
            PROPERTY_TYPES[name]
        )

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

        resolved[name] = value

    return resolved

def resolve_value(value, bindings, expected_type):

    if not isinstance(value, tuple):
        return value

    token_type, resolved_value = resolve_argument(
        value,
        bindings
    )

    accepted_types = (
        COLOR_TOKEN_TYPES if expected_type == "COLOR" else {expected_type}
    )
    if token_type not in accepted_types:

        raise SyntaxError(
            f"Invalid parameter type: expected "
            f"{expected_type}, got {token_type}"
        )

    return resolved_value


def collect_components(ast):

    components = {}
    render_nodes = []

    for node in ast:

        if node["type"] == "component":

            name = node["value"]

            if name in components:
                raise SyntaxError(
                    f"Duplicate component: {name}"
                )

            components[name] = node

        else:
            render_nodes.append(node)

    return components, render_nodes

def find_references(node):

    references = []

    if node["type"] == "use":
        references.append(node["value"])

    for child in node["children"]:
        references.extend(find_references(child))

    return references

def build_dependency_graph(components):

    graph = {}

    for name, node in components.items():

        references = find_references(node)

        graph[name] = list(dict.fromkeys(references))

    return graph

def validate_references(nodes, components):

    for node in nodes:

        references = find_references(node)

        for name in references:

            if name not in components:
                raise SyntaxError(
                    f"Undefined component: {name}"
                )

def validate_cycles(graph):

    visiting = set()
    visited = set()
    path = []

    def visit(name):

        if name in visiting:

            start = path.index(name)

            cycle = path[start:] + [name]

            raise SyntaxError(
                "Circular component dependency: "
                + " -> ".join(cycle)
            )

        if name in visited:
            return

        visiting.add(name)
        path.append(name)

        for dependency in graph[name]:
            visit(dependency)

        path.pop()
        visiting.remove(name)

        visited.add(name)

    for name in graph:
        visit(name)


def validate_components(components, render_nodes):

    validate_references(
        components.values(),
        components
    )

    validate_references(
        render_nodes,
        components
    )

    validate_argument_counts(
        components.values(),
        components
    )

    validate_argument_counts(
        render_nodes,
        components
    )

    graph = build_dependency_graph(components)

    validate_cycles(graph)


def expand_nodes(nodes, components, bindings=None):

    if bindings is None:
        bindings = {}

    expanded = []

    for node in nodes:

        if node["type"] == "use":

            name = node["value"]

            component = components[name]

            local_bindings = bind_arguments(
                component,
                node.get("arguments", []),
                bindings
            )

            children = expand_nodes(
                component["children"],
                components,
                local_bindings
            )

            expanded.extend(children)

        else:

            value = node["value"]

            if node["type"] in {
                "heading", "text", "button"
            }:

                value = resolve_value(
                    value,
                    bindings,
                    "STRING"
                )

            new_node = {
                "type": node["type"],
                "value": value,
                "properties": resolve_properties(
                    node["properties"],
                    bindings
                ),
                "children": expand_nodes(
                    node["children"],
                    components,
                    bindings
                )
            }

            expanded.append(new_node)

    return expanded


def resolve_components(ast):

    components, render_nodes = collect_components(ast)

    validate_components(components, render_nodes)

    expanded_ast = expand_nodes(
        render_nodes,
        components
    )

    return expanded_ast

def resolve_argument(argument, bindings):

    token_type, value = argument

    if token_type == "PARAMETER":

        if value not in bindings:
            raise SyntaxError(
                f"Undefined parameter: {value}"
            )

        return bindings[value]

    return argument

def bind_arguments(
    component,
    arguments,
    parent_bindings=None
):

    if parent_bindings is None:
        parent_bindings = {}

    name = component["value"]

    parameters = component.get("parameters", [])

    if len(parameters) != len(arguments):
        raise SyntaxError(
            f"Component {name} expects "
            f"{len(parameters)} arguments, "
            f"got {len(arguments)}"
        )

    bindings = {}

    for parameter, argument in zip(
        parameters, arguments
    ):

        bindings[parameter] = resolve_argument(
            argument,
            parent_bindings
        )

    return bindings
