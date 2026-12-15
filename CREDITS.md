# Credits

## Bundled libraries and fonts

| Component | Upstream | Licence | Files |
|---|---|---|---|
| Three.js r175 | [three.js](https://github.com/mrdoob/three.js/tree/r175) | [MIT](assets/vendor/Three-MIT.txt) | `assets/vendor/three.js` and the adapted `assets/vendor/exporter.js` |
| Manrope | [Manrope](https://github.com/googlefonts/manrope) | [SIL OFL 1.1](assets/vendor/Manrope-OFL.txt) | `assets/vendor/Manrope600.woff2`, `assets/vendor/Manrope800.woff2` |
| Literata | [Literata](https://github.com/googlefonts/literata) | [SIL OFL 1.1](assets/vendor/Literata-OFL.txt) | `assets/vendor/Literata600i.woff2` |

The HTML builder includes the Flightdeck MIT notice, the bundled notices, and each project's declared asset rights. The README captures were rendered from the public Flightdeck demos. The method for reproducing the GIF, video and stills is in [Contributing](CONTRIBUTING.md#record-the-showcase).

The components above retain their own licences. For documentary photographs and map data, see the [Almaty demo credits](demo/almaty/credits.html). The lighthouse bundles include notices for their original illustrations.

## Inspiration

[*The Last Boring Slide* by @fluxxrider](https://claude.ai/artifact/Cy2d8Vn63CnzCtonA1LSah) was an early reference for camera choreography and presenter-controlled 3D transitions. [Satyajit Ghana's technical write-up](https://ai.satyajit.si/articles/the-last-boring-slide) documents the original deck.

## Design references

The reference libraries adapt and operationalise principles from these open projects.

| Library here | Adapted from | Licence | What was taken |
|---|---|---|---|
| `library/composition.json` | [ItsssssJack/power-design](https://github.com/ItsssssJack/power-design) | MIT | Checkable thresholds: safe zone, whitespace share, type scale and floors, the 8-point spacing scale, proximity ratios, the 60-30-10 colour split, one accent per deck, contrast floors, word budgets, data-ink. Numbers were re-expressed for a 1600 × 900 stage, and the project's own internal contradictions were resolved rather than copied. |
| `library/diagrams.json` | [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | MIT | The catalogue of diagram types with "use when" and "not for", the discipline that a list is not a diagram, the connector and label-mask rules, the node and edge budget, and a set of diagram anti-patterns. Condensed from a larger catalogue to the types this skill can actually draw. |
| `library/knowledge-types.json` | [edu-ai-builders/visual-cognition-slides](https://github.com/edu-ai-builders/visual-cognition-slides) | MIT | The idea of diagnosing the *kind* of knowledge before choosing a treatment, the six types with their forbidden pattern, one cognitive unit per beat, and the remove-the-text test for whether a picture is carrying its weight. Translated and mapped onto this skill's semantic patterns. |
| `references/design-systems.md` | [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | MIT | The nine-section shape of an agent-readable design document, and the practice of handing an agent a written visual language instead of a screenshot. The collection's own files are brand descriptions and are not reproduced here. |
| Field survey | [ToseaAI/awesome-html-slide-skills](https://github.com/ToseaAI/awesome-html-slide-skills) | CC BY 4.0 | Used only to see what this field converges on: a self-contained skill package, a style-discovery step before production, anti-slop checks, and a presenter runtime. No content reproduced. |

Trademarks and brand identities named in any of the above belong to their owners. A permissive licence on a description of a visual language is not permission to present yourself as that company.

If you adapt something from here, this repository is MIT. Keeping this file intact is the easiest way to pass the chain along.
