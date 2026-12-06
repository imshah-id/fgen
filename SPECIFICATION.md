# Fgen Language Specification — v0.1.0

## 1. Source files

Source files conventionally use the `.ui` extension and UTF-8 encoding.

## 2. Indentation

- Each indentation level consists of four spaces.
- Tabs are prohibited in indentation.
- A colon introduces a nested block.
- Empty lines and comment-only lines are ignored.
- Indentation determines element ownership.

### Single-line comments

`//` starts a comment outside a quoted string. Comments run to the end of
the line and can appear on their own or after an instruction. Comment-only
lines do not start or end indentation blocks.

```text
column: // Profile details
    // This line does not add an element.
    text "https://example.com" // The URL is preserved.
```

## 3. Elements

| Element | Value | Children |
|---|---|---|
| page | Unquoted identifier | Yes |
| column | None | Yes |
| row | None | Yes |
| heading | Quoted string | No |
| text | Quoted string | No |
| button | Quoted string | No |

Containers require a nested block. Content elements may optionally contain styling properties.

Page elements cannot be nested.

## 4. Properties

| Property | Value type |
|---|---|
| size | Integer |
| width | Integer |
| height | Integer |
| padding | Integer |
| spacing | Integer |
| rounded | Integer |
| color | Identifier |
| background | Identifier |
| align | Identifier |
| justify | Identifier |

Numerical styling values represent nonnegative integer pixel measurements.

Color values are currently passed to the browser as CSS color identifiers.

## 5. Layout semantics

- Page: vertical layout with a minimum height of 100vh.
- Column: vertical layout.
- Row: horizontal layout.
- Align: positions children along the cross-axis.
- Justify: positions children along the main axis.
- Spacing: establishes gaps between children.

Valid alignment values are start, center, end and stretch.

Valid justification values are start, center, end and between.

Layout properties may only be applied to containers.

## 6. Validation

The compiler rejects:

- Unknown elements and properties.
- Invalid indentation.
- Unclosed strings.
- Incorrect property value types.
- Duplicate properties.
- Invalid alignment and justification values.
- Child elements inside content elements.

## 7. Compilation

The compiler converts source files into self-contained HTML documents with generated CSS.

## 8. Current limitations

The language does not yet support variables, functions, events, escaped quotation marks, hexadecimal colors, responsive breakpoints or reusable components.

Multiple top-level page declarations are not yet strictly validated.

The specification is experimental and may evolve through community discussion.



## Reusable Components

Introduced in Fgen v0.2.0.

Components allow developers to define interface structures once and reuse them throughout a program.

### Component declarations

A component is declared using the `component` keyword, followed by a unique identifier and an indented body.

```text
component Arrow:
    text "↓":
        size 24
        color slategray
```

### Component invocation

Components are instantiated using the `use` keyword.

```text
page Home:
    text "Source code"
    use Arrow
    text "Compiler"
```

Component declarations do not directly generate HTML. Each invocation expands the component's contents into the surrounding structure at compile time.

### Parameterized components

Components may declare positional parameters.

```text
component Card(title, shade, space):
    column:
        background shade
        padding space
        rounded 12

        heading title:
            color white
```

Arguments are supplied during invocation:

```text
page Home:
    use Card("Dashboard", navy, 20)
    use Card("Analytics", darkgreen, 30)
```

Supported argument types:

- Quoted strings
- Integer numbers
- Identifiers

Argument types must satisfy the requirements of the elements and properties in which they are used.

### Parameter scope

Parameters are local to their component. Each component instance receives independent parameter bindings.

Quoted strings remain literal values, even when their contents match a parameter name.

### Nested components and parameter forwarding

Components may invoke other components and forward parameters.

```text
component Title(name):
    heading name

component Header(title):
    use Title(title)

page Home:
    use Header("Welcome")
```

### Semantic rules

- Components must be declared at the top level.
- Component names must be unique and case-sensitive.
- Parameter names must be unique within their declaration.
- Components must contain at least one element.
- Forward references are permitted.
- Circular dependencies are prohibited.
- Undefined component references are prohibited.
- Argument counts must match parameter counts, including invocations inside unused component definitions.
- Substituted values must satisfy existing element and property constraints during expansion.
- Component instances are independent.
- Component expansion does not require a browser runtime.

### Compiler architecture

The compilation pipeline consists of:

1. Lexical analysis
2. Parsing
3. Component definition collection
4. Semantic validation
5. Argument binding and parameter substitution
6. Component expansion
7. HTML and CSS generation

The component resolver transforms reusable abstractions into ordinary AST elements before code generation.

### Current limitations

Default arguments, named arguments, explicit parameter types, component imports, expressions and global variables are not currently supported.

Complete static type inference for unused components is not implemented.