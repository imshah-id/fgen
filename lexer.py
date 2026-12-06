from string import hexdigits


COLOR_TOKEN_TYPES = {"IDENTIFIER", "HEX_COLOR"}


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
                raise SyntaxError("Use spaces instead of tabs")

            # Ignore empty lines
            if source[i] == "\n":
                i += 1
                continue

            current_indent = indent_stack[-1]

            # Enter a new indentation level
            if spaces > current_indent:

                if spaces != current_indent + 4:
                    raise SyntaxError("Expected four spaces")

                indent_stack.append(spaces)
                tokens.append(("INDENT", spaces))

            # Exit indentation levels
            elif spaces < current_indent:

                if spaces not in indent_stack:
                    raise SyntaxError("Invalid indentation")

                while spaces < indent_stack[-1]:
                    indent_stack.pop()
                    tokens.append(("DEDENT", indent_stack[-1]))

            at_line_start = False

        char = source[i]

        # Skip spaces and tabs
        if char in " \t":
            i += 1

        # Recognize newlines
        elif char == "\n":
            tokens.append(("NEWLINE", "\n"))
            i += 1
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
                tokens.append(("KEYWORD", word))
            else:
                tokens.append(("IDENTIFIER", word))

        # Recognize strings
        elif char == '"':

            i += 1
            start = i

            while i < len(source) and source[i] not in '"\n':
                i += 1

            if i == len(source) or source[i] == "\n":
                raise SyntaxError("Unclosed string")

            value = source[start:i]
            tokens.append(("STRING", value))

            i += 1

        # Recognize numbers
        elif char.isdecimal():

            start = i

            while i < len(source) and source[i].isdecimal():
                i += 1

            value = int(source[start:i])
            tokens.append(("NUMBER", value))

        # Recognize CSS hexadecimal colors
        elif char == "#":
            start = i
            i += 1

            while i < len(source) and (
                source[i].isalnum() or source[i] == "_"
            ):
                i += 1

            digits = source[start + 1:i]
            if len(digits) not in {3, 4, 6, 8} or any(
                digit not in hexdigits for digit in digits
            ):
                raise SyntaxError(f"Invalid hexadecimal color: #{digits}")

            tokens.append(("HEX_COLOR", source[start:i]))

        # Recognize punctuation
        elif char == "(":
            tokens.append(("LPAREN", "("))
            i += 1

        elif char == ")":
            tokens.append(("RPAREN", ")"))
            i += 1

        elif char == ",":
            tokens.append(("COMMA", ","))
            i += 1

        elif char == ":":
            tokens.append(("COLON", ":"))
            i += 1

        # Reject unknown characters
        else:
            raise SyntaxError(
                f"Unexpected character: {char}"
            )
    # Ensure the final instruction ends with a newline
    if tokens and tokens[-1][0] != "NEWLINE":
        tokens.append(("NEWLINE", "\n"))

    # Close remaining indentation levels
    while len(indent_stack) > 1:
        indent_stack.pop()
        tokens.append(("DEDENT", indent_stack[-1]))

    tokens.append(("EOF", None))

    return tokens
