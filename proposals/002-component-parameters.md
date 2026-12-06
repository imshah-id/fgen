# RFC 002 — Component Parameters

Status: Proposed

Target release: Fgen v0.2.0

## Motivation

Reusable components should allow developers to reuse interface structures while customizing their content, appearance and dimensions.

## Syntax

Component declarations may contain a comma-separated parameter list enclosed in parentheses.

Component invocations may contain a corresponding argument list.

Existing parameterless component syntax remains supported.

## Semantics

- Parameters are local to each component instance.
- Parameter names must be unique and case-sensitive.
- Arguments are matched positionally.
- Arguments may be strings, identifiers or integers.
- Argument counts must match parameter counts.
- Parameters may be forwarded to nested components.
- Property values must satisfy their existing type and value constraints after substitution.
- Each component instance has independent parameter bindings.
- Parameter substitution occurs at compile time.

## Compiler architecture

The lexer will recognize parentheses and commas.

The parser will record parameter declarations, argument values and parameter references.

The resolver will establish local parameter bindings, substitute references, validate resolved values and expand component instances.

The HTML generator should remain unchanged.

## Future extensions

- Default parameters
- Named arguments
- Explicit parameter types
- Expressions
- Global variables and constants

## Design principle

Structure should be reusable independently of the information and styling it contains.