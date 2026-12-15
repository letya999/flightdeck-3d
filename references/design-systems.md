# Borrowing a visual language

A deck often has to look like something that already exists: a product, a brand, a publication. The fastest honest route is a written design document rather than a screenshot the agent guesses from.

## What to ask the user for

In order of usefulness: a `DESIGN.md` or brand guide; a live URL plus permission to take frames from it; screenshots with anonymised data; a palette and two font names. Anything is better than inventing the appearance of a system the user already has — and inventing the look of *their* product is the one case where a mock must be labelled as a mock on screen.

## The DESIGN.md shape

A design document written for agents, as the format has settled, carries nine sections:

1. Visual theme and atmosphere — mood, density, the philosophy in a sentence
2. Colour palette and roles — semantic name, hex, and what the role is for
3. Typography — families and the full hierarchy with sizes
4. Component styling — buttons, cards, inputs, navigation, with their states
5. Layout principles — spacing scale, grid, how whitespace is used
6. Depth and elevation — shadows, surface hierarchy
7. Do's and don'ts — the guardrails, and the anti-patterns of this language
8. Responsive behaviour — breakpoints, touch targets, what collapses
9. Agent prompt guide — a quick reference and ready phrasings

Public collections of such documents exist; `VoltAgent/awesome-design-md` (MIT) holds well over a hundred, including several that are useful as *editorial* references for presentations rather than as brands to imitate: Gamma, WIRED, The Verge, Runway, OpenAI, Sanity, Svelte, Notion, Al Jazeera, Oura. Read one for its structure and its reasoning, not to copy a company's identity. Those marks belong to their owners; MIT on the collection does not grant you a brand.

## Turning one into deck direction

A design document describes a product surface. A deck is not a product surface, so translate rather than transplant:

- Keep the colour **roles** and the semantic discipline. Drop the component library.
- Keep the type **relationships** — the ratio between display and body — and raise the absolute sizes: a deck is read at four metres, a page at forty centimetres. `library/composition.json` holds the floors.
- Keep the spacing scale. A deck that snaps to the same grid as the product reads as the same family.
- Discard shadows and elevation almost entirely. Depth on a projector turns to mud.
- Record what you took and what you changed in `direction.json` under `palette` and `continuity`, so the next person can tell the brand from your choices.

Then run the three style frames anyway. A borrowed language still has to survive your subject.
