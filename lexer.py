from __future__ import annotations

from typing import NamedTuple


class Token(NamedTuple):
    kind: str
    value: str | int | None
    line: int
    column: int


def syntax_error(message: str, line: int, column: int) -> SyntaxError:
    return SyntaxError(f"{message} at line {line}, column {column}")


KEYWORDS = {
    "page",
    "heading",
    "text",
    "button",
    "row",
    "column",

    # Components
    "component",
    "use",

    # Appearance
    "size",
    "color",
    "background",
    "rounded",

    # Dimensions
    "width",
    "height",

    # Layout
    "padding",
    "spacing",
    "align",
    "justify"
}


def tokenize(source):
    indent_stack = [0]
    at_line_start = True

    tokens = []
    i = 0
    line = 1
    line_start = 0

    def emit(kind, value, offset):
        tokens.append(Token(kind, value, line, offset - line_start + 1))

    while i < len(source):

        if at_line_start:

            spaces = 0

            # Count leading spaces
            while i < len(source) and source[i] == " ":
                spaces += 1
                i += 1

            # End of source
            if i == len(source):
                break

            # Reject tabs in indentation
            if source[i] == "\t":
                raise syntax_error("Use spaces instead of tabs", line, i - line_start + 1)

            # Ignore empty lines
            if source[i] == "\n":
                i += 1
                line += 1
                line_start = i
                continue

            current_indent = indent_stack[-1]

            # Enter a new indentation level
            if spaces > current_indent:

                if spaces != current_indent + 4:
                    raise syntax_error("Expected four spaces", line, i - line_start + 1)

                indent_stack.append(spaces)
                emit("INDENT", spaces, i)

            # Exit indentation levels
            elif spaces < current_indent:

                if spaces not in indent_stack:
                    raise syntax_error("Invalid indentation", line, i - line_start + 1)

                while spaces < indent_stack[-1]:
                    indent_stack.pop()
                    emit("DEDENT", indent_stack[-1], i)

            at_line_start = False

        char = source[i]

        # Skip spaces and tabs
        if char in " \t":
            i += 1

        # Recognize newlines
        elif char == "\n":
            emit("NEWLINE", "\n", i)
            i += 1
            line += 1
            line_start = i
            at_line_start = True

        # Recognize words
        elif char.isalpha():

            start = i

            while i < len(source) and (
                source[i].isalnum() or source[i] == "_"
            ):
                i += 1

            word = source[start:i]

            if word in KEYWORDS:
                emit("KEYWORD", word, start)
            else:
                emit("IDENTIFIER", word, start)

        # Recognize strings
        elif char == '"':

            i += 1
            start = i

            while i < len(source) and source[i] not in '"\n':
                i += 1

            if i == len(source) or source[i] == "\n":
                raise syntax_error("Unclosed string", line, start - line_start)

            value = source[start:i]
            emit("STRING", value, start - 1)

            i += 1

        # Recognize numbers
        elif char.isdecimal():

            start = i

            while i < len(source) and source[i].isdecimal():
                i += 1

            value = int(source[start:i])
            emit("NUMBER", value, start)

        # Recognize punctuation
        elif char == "(":
            emit("LPAREN", "(", i)
            i += 1

        elif char == ")":
            emit("RPAREN", ")", i)
            i += 1

        elif char == ",":
            emit("COMMA", ",", i)
            i += 1

        elif char == ":":
            emit("COLON", ":", i)
            i += 1

        # Reject unknown characters
        else:
            raise syntax_error(
                f"Unexpected character: {char}", line, i - line_start + 1
            )
    # Ensure the final instruction ends with a newline
    if tokens and tokens[-1].kind != "NEWLINE":
        emit("NEWLINE", "\n", i)

    # Close remaining indentation levels
    while len(indent_stack) > 1:
        indent_stack.pop()
        emit("DEDENT", indent_stack[-1], i)

    emit("EOF", None, i)

    return tokens
