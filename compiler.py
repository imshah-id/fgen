import argparse
from pathlib import Path
from lexer import tokenize
from parser import Parser
from generator import generate_html
from resolver import resolve_components


VERSION = "0.2.0"


def compile_source(source):

    tokens = tokenize(source)

    ast = Parser(tokens).parse()

    resolved_ast = resolve_components(ast)

    html = generate_html(resolved_ast)

    return html


def main():

    parser = argparse.ArgumentParser(
        description="Fgen — Compile frontend source code into HTML and CSS."
    )

    parser.add_argument(
        "source",
        help="Path to the source file"
    )

    parser.add_argument(
        "-o", "--output",
        default="index.html",
        help="Output HTML file"
    )

    parser.add_argument(
        "--version",
        action="version",
        version=VERSION
    )

    args = parser.parse_args()

    source_path = Path(args.source)
    output_path = Path(args.output)

    try:

        if source_path.resolve() == output_path.resolve():
            parser.error("Output cannot overwrite source file")

        source = source_path.read_text(encoding="utf-8")

        html = compile_source(source)

        output_path.write_text(html, encoding="utf-8")

    except (OSError, UnicodeError, SyntaxError) as error:

        parser.exit(1, f"Compilation error: {error}\n")

    print(f"Successfully compiled to {output_path}")


if __name__ == "__main__":
    main()