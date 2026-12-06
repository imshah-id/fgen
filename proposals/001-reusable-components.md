# RFC 001 — Reusable Components

Status: Proposed

Target release: Fgen v0.2.0

## Motivation

Fgen should eliminate unnecessary duplication in frontend development. Developers should be able to define interface structures once and reuse them throughout a program.

## Syntax

Components are declared using the `component` keyword and instantiated using the `use` keyword.

## Semantics

- Components are declared at the top level.
- Component names must be unique and case-sensitive.
- Components contain one or more elements.
- Component declarations do not directly generate visible output.
- Component instances are expanded at compile time.
- Forward references are permitted.
- Components may reference other components.
- Circular references are prohibited.
- Undefined component references produce compilation errors.
- Each component instance is independent.

## Compiler architecture

A component resolution stage will be introduced between parsing and code generation.

This stage will collect definitions, validate references and expand component instances into ordinary AST elements.

The existing HTML and CSS generator should remain independent of component resolution.

## Future extensions

- Component parameters
- Default parameter values
- Reusable styles
- Component imports
- Variables and constants
- Declarative iteration

## Design principle

Anything that can be defined once should not need to be defined repeatedly.