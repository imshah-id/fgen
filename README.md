
# Fgen — Frontend Generator

**Build websites without writing HTML or CSS.**

![Version](https://img.shields.io/badge/version-0.2.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Tests](https://img.shields.io/badge/tests-automated-blue)
![Dependencies](https://img.shields.io/badge/runtime%20dependencies-0-blue)

Fgen is an experimental, open-source, declarative frontend language that compiles human-readable instructions into native HTML and CSS.

## Why Fgen?

Frontend development should be about expressing ideas, not navigating implementation complexity.

Fgen aims to unify structure, styling, layout, reusable components and eventually interactive behaviour into one natural and intuitive language.

The goal is not simply to write less code. It is to reduce the cognitive effort required to build user interfaces.

## See the difference

### Traditional HTML and CSS

```html
<div style="
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 20px;
">
    <h1 style="font-size: 40px; color: navy;">
        Hello World
    </h1>

    <button style="
        background-color: navy;
        color: white;
        padding: 12px;
        border-radius: 8px;
    ">
        Get started
    </button>
</div>
```

### Fgen

```text
column:
    align center
    justify center
    spacing 20

    heading "Hello World":
        size 40
        color navy

    button "Get started":
        background navy
        color white
        padding 12
        rounded 8
```

No closing tags. No CSS selectors. No frontend framework required.

## Reusable and parameterized components

Introduced in Fgen v0.2.0.

Define interface structures once and reuse them with different content, colors and dimensions.

```text
component Card(title, shade, space):
    column:
        background shade
        padding space
        rounded 12
        align center

        heading title:
            color white

page Home:
    spacing 16

    use Card("Dashboard", navy, 20)
    use Card("Analytics", darkgreen, 30)
    use Card("Settings", purple, 40)
```

Each component instance receives its own arguments while maintaining the structure defined by the original component.

### Supported capabilities

- Reusable components
- Positional parameters
- Local parameter scope
- Nested parameter forwarding
- Forward references
- Compile-time component expansion
- Circular dependency detection
- Argument count validation
- Argument type validation

Components are expanded at compile time. No additional browser runtime is required.

### Try it yourself

```bash
python3 compiler.py examples/parameterized.ui
```

Open the generated `index.html` in your browser.

## Getting started

### Requirements

- Python 3 (tested with Python 3.14)
- Git
- A web browser

No third-party runtime dependencies are required.

### Installation

```bash
git clone https://github.com/Mughees0/fgen.git
cd fgen
```

### Compile your first website

```bash
python3 compiler.py examples/hello.ui
```

Open the generated `index.html` in your browser.

### Compile a website with reusable components

```bash
python3 compiler.py examples/parameterized.ui
```

### Specify an output file

```bash
python3 compiler.py examples/hello.ui -o website.html
```

### Check the version

```bash
python3 compiler.py --version
```

## Current features

### Language

- Human-readable declarative syntax
- Indentation-based hierarchy
- Nested UI elements
- Automatic horizontal and vertical layouts
- Declarative styling
- Reusable components
- Parameterized components
- Local parameter scope
- Nested component composition
- Forward component references

### Compiler

- Lexical analysis
- Recursive-descent parsing
- Abstract syntax tree generation
- Component resolution
- Compile-time component expansion
- Circular dependency detection
- Argument count and type validation
- Native HTML and CSS generation
- Command-line interface
- Programmatic compiler interface

### Developer experience

- Minimal syntax
- Automated testing
- Example programs
- Language specification
- Zero third-party runtime dependencies
- No additional browser runtime

## Compiler architecture

Fgen uses a multi-stage compilation pipeline that transforms declarative source code into native web documents.

```text
Fgen source (.ui)
        |
        v
      Lexer
        |
        v
      Parser
        |
        v
Abstract Syntax Tree
        |
        v
     Resolver
        |
        v
  Resolved Syntax Tree
        |
        v
   Code Generator
        |
        v
    HTML + CSS
```

### Lexer

Transforms Fgen source code into a sequence of tokens that represent the structural and lexical elements of the language.

### Parser

Processes the tokens and constructs an abstract syntax tree representing the structure of the program.

### Abstract Syntax Tree

Provides an intermediate representation of pages, UI elements, properties, component definitions and component invocations.

### Resolver

Resolves component references, binds arguments to parameters, manages local parameter scope, validates component usage and expands reusable components.

The resolver also detects circular component dependencies.

### Code Generator

Transforms the resolved syntax tree into native HTML and CSS that can be rendered directly by a web browser.

All component resolution and expansion take place during compilation.

## Design philosophy

Fgen is built around six principles:

1. **Human readability**

   Source code should communicate its purpose clearly.

2. **Minimal syntax**

   Unnecessary syntactic complexity should be avoided.

3. **Intention-driven development**

   Developers should describe what they want to build rather than repeatedly specifying how it must be implemented.

4. **Intelligent defaults**

   Common interface structures and layouts should require minimal configuration.

5. **Predictable behaviour**

   Language constructs should produce consistent and understandable results.

6. **Open-source collaboration**

   The language should evolve through experimentation, constructive criticism and community contributions.

## Roadmap

### Core language and compiler

- [x] Core compiler
- [x] Lexer and parser
- [x] Abstract syntax tree
- [x] HTML and CSS generation
- [x] Automatic layouts
- [x] Automated tests
- [x] Reusable components
- [x] Parameterized components
- [x] Component resolution
- [x] Compile-time component expansion
- [x] Circular dependency detection
- [x] Component argument validation

### Frontend capabilities

- [ ] Images and hyperlinks
- [ ] Forms and inputs
- [ ] Responsive layouts
- [ ] Variables and constants
- [ ] Conditional rendering
- [ ] Iterative rendering
- [ ] Reactive state
- [ ] Interactive events
- [ ] Animations and transitions
- [ ] Backend integration

### Developer tooling and ecosystem

- [ ] Package distribution
- [ ] Component library
- [ ] Module and import system
- [ ] Syntax highlighting
- [ ] VS Code extension
- [ ] Language server
- [ ] Online playground

The roadmap represents the intended direction of the language and may evolve as the project develops.

## Testing

Fgen includes automated tests for its compiler and language features.

Run the complete test suite using:

```bash
python3 -m unittest discover -s tests -v
```

The test suite covers compiler behaviour, component resolution, parameter substitution and validation.

Contributors are encouraged to include automated tests when introducing new language features or modifying existing compiler behaviour.

## Documentation

- [Language specification](SPECIFICATION.md)
- [Contribution guidelines](CONTRIBUTING.md)
- [Example programs](examples/)
- [Report an issue](https://github.com/Mughees0/fgen/issues)

## Version history

### v0.2.0 — Reusable and parameterized components

- Introduced reusable component definitions
- Introduced positional component parameters
- Added local parameter scope
- Added nested parameter forwarding
- Added forward component references
- Introduced component resolution
- Added compile-time component expansion
- Added circular dependency detection
- Added argument count and type validation
- Expanded automated testing

### v0.1.0 — Initial release

- Introduced the core Fgen compiler
- Implemented lexical analysis and parsing
- Introduced the abstract syntax tree
- Implemented HTML and CSS generation
- Added declarative styling
- Added automatic horizontal and vertical layouts
- Introduced the command-line interface
- Added automated compiler testing

## Contributing

Fgen is intended to evolve through open-source collaboration.

Developers interested in programming language design, compiler engineering, frontend development and developer experience are welcome to contribute.

Contributions may include:

- Language design proposals
- Compiler improvements
- New language features
- Automated tests
- Documentation improvements
- Example programs
- Developer tooling
- Bug reports and fixes

Ideas, criticism, feature proposals and pull requests are encouraged.

See the [contribution guidelines](CONTRIBUTING.md) for more information.

## Project status

**Experimental — v0.2.0**

Fgen currently supports static user interfaces, declarative styling, automatic layouts and reusable parameterized components.

Interactive behaviour, reactive state, advanced responsive layouts and backend integration are planned for future releases.

Fgen is currently under early development. Its syntax, compiler architecture and language specification may evolve as the project develops.

## Vision

Fgen aims to explore a different approach to frontend development: one in which developers express interface structure, appearance and behaviour through a unified, readable language.

Rather than introducing additional layers of abstraction on top of existing frontend frameworks, Fgen aims to compile its language directly into native web technologies.

The long-term objective is to make frontend development more accessible, expressive and cognitively efficient without sacrificing flexibility or control.

## License

Fgen is released under the [MIT License](LICENSE).
