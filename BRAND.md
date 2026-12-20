# Fynes Forge — brand and editorial guide

This repository is part of the Fynes Forge engineering and education ecosystem. Its presentation should feel like the rest of the work: considered, practical and built around the details that matter.

## Design system

| Token | Value | Use |
|---|---|---|
| Charcoal blue | `#252E36` | Main dark background |
| Deep charcoal | `#1C2329` | Deep surfaces and code areas |
| Dark blue | `#404E5C` | Primary brand surface |
| Steel blue | `#4F6272` | Muted labels, borders and secondary text |
| Lavender | `#B7C3F3` | Primary light text and mark |
| Gold | `#ECDA90` | Key accents and emphasis |
| Pink | `#DD7596` | Secondary accent |
| Light blue | `#83AFDF` | Supporting accent |
| Cyan | `#63C5EA` | Technical highlights |
| Pale blue | `#AED6F1` | Supporting text accent |
| Deep lavender | `#9F7EBE` | Supporting accent |
| Deep pink | `#D05786` | Light-surface pink accent |

Typography: **Cinzel** for display headings and the wordmark; **Rajdhani** for body copy, navigation and labels; **JetBrains Mono** for code, paths, metadata and technical values. Use sensible system fallbacks where fonts cannot be loaded. Do not make a repository unusable because a font CDN is unavailable.

The reusable geometric mark lives in `assets/fynes-forge-mark.svg`; the horizontal wordmark is in `assets/fynes-forge-wordmark.svg`. Prefer these assets over emoji, generic robot imagery or improvised logo treatments. Keep contrast readable and use accents with restraint.

## Voice

Write for working software and data engineers. Be direct, technically specific and comfortable explaining a trade-off.

- Lead with the problem or decision, then show the implementation.
- Explain why a choice was made, not only which command to run.
- Prefer concrete examples, reproducible commands and observable evidence.
- Use first person when describing a project decision or experience; do not invent personal anecdotes.
- State limitations plainly. Distinguish what is tested from what has only been described.
- Keep headings useful and descriptive. Avoid sales language, hype, grand claims and filler.
- Do not call a prototype production-ready without evidence. Do not imply a model's output is verification.

The guiding principle is **precision over cleverness**. A small, understandable tool is preferable to an abstraction that needs its own explanation.

## Documentation pattern

For a lesson or technical note, use this order where it fits:

1. The problem and the constraint.
2. The decision and the reason for it.
3. A small implementation or command sequence.
4. How to verify the result.
5. The limitation or next thing to consider.

Keep the teaching material useful on its own. The Fynes Forge identity should support the engineering content, not compete with it.
