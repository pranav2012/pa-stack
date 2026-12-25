---
name: pastack-typescript
description: Load before editing, writing, or reviewing any .ts or .tsx file, including React components, Next.js pages, API routes, and tests. TypeScript rules - discriminated unions, branded IDs, no `as` casts, schemas over hand-written guards, exhaustive switches, `satisfies`, parsing at boundaries.
---

# TypeScript

Follow the repo's existing conventions first (tsconfig, lint rules, schema library, sibling files). These rules fill in where the repo is silent. Examples for each rule: `references/patterns.md`.

| Rule | Summary |
|---|---|
| Discriminated unions | Model variants with a literal discriminant (`kind`, or whatever name the repo uses) so impossible states can't be written. No bags of optional fields. |
| Branded types | Brand primitives that mean different things (`UserId`, `OrderId`) with `& { readonly __brand: "X" }` when the repo does this. A brand comes from a verifying type guard, never from `as`. |
| Build the shape so bad values can't exist | `[T, ...T[]]` for non-empty, `start` + `duration` for a range, instead of runtime checks. |
| Simplest total type | Keep `T[]` while every use is total. Strengthen only where the loose type forces `!`, a cast, or a "should never happen" throw. |
| `unknown` over `any` | External data is `unknown` until parsed. |
| Schemas before guards | Use the repo's schema library (zod, valibot, etc.) and infer the type from the schema instead of writing a property-by-property guard. Don't add a schema library for one guard. |
| No `as` casts | Cast only after validation. Every unverified `as` is a runtime crash waiting. |
| Narrowing order | Discriminant switch, then `in`, then `typeof`/`instanceof`, then a type guard, then `as` as a last resort. |
| Honest type guards | A guard must check what it claims. Name them `isX` / `hasX`. |
| Exhaustiveness | `const _exhaustive: never = x;` in default arms so adding a variant fails the build. |
| `satisfies` over `as` | Checks the value without widening literal types. |
| Parse at boundaries | Parse into a named domain type where data enters (API responses, request bodies, env, storage, `postMessage`). `Record<string, unknown>` stops at that parse. Trust types inside. |
| Derive types | Use `Pick`, `Omit`, `Parameters`, `ReturnType`, `Awaited`, `typeof`, and generated types (OpenAPI, GraphQL, DB) before declaring a new interface. |
| Object args | Pass one object instead of several positional args of the same type. Skip on hot paths. |
| Real tests | Don't mock what you can run. Mock only at system boundaries. |
| Structured logging | Use the repo's logger with enough context to debug from an ID. No stray `console.log` in shipped code. |
