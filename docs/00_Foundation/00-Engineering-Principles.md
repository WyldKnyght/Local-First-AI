# Engineering Principles

Status: Draft
Evidence basis: agreed working methodology for this repository. No code was read for this document.
Owner: Project maintainer

## Authority statement

This document is the single source for the design principles applied to code and to documents.

It does not own how documents are structured, named or reviewed (see Documentation Governance) or what the code does (see the Prototype Reference).

## Design principles

| Principle | Meaning | Applied to code | Applied to documents |
|---|---|---|---|
| Single Responsibility | A unit has one reason to change | A module or function does one thing | A document has one concern and names what it does not own |
| Separation of Concerns | Different concerns live in different units | Separate API, storage and memory modules | Numbered layers keep architecture, navigation and implementation apart |
| DRY | Each piece of knowledge is represented once | No duplicated logic | One owner per concept. Other documents point to it and do not copy it |
| High cohesion | What is grouped together belongs together | Related behavior sits in one unit | Every section of a document serves its one concern |
| Low coupling | Units depend on little, and on stable things | Units depend on abstractions, not internals | Documents refer to each other by title, never by version, commit or copied text |
| Open/Closed | Open for extension, closed for modification | Add behavior without rewriting working code | Add a document by extending the Concept Dictionary and Document Index only |
| Liskov Substitution | Subtypes can replace their base types | Subtypes keep the base contract | Not applicable |
| Interface Segregation | Many specific interfaces beat one general one | Small, focused interfaces | Small focused documents beat one broad document |
| Dependency Inversion | Depend on abstractions | Depend on interfaces, not implementations | Depend on a document's title and owner, not its location or version |

## Clean code practices

- A function does one thing.
- Keep functions small.
- Do not repeat yourself.
- Use descriptive names.
- Keep argument lists minimal.

## Using the principles

A change to code or to a document is reviewed against four questions:

1. Does each unit have one reason to change?
2. Are the concerns separated?
3. Is anything stated or implemented more than once?
4. Is the unit cohesive, and does it depend on as little as possible?
