[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/Maden091/sofa-fluff/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/Maden091/sofa-fluff/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# Sofa Fluff Denial (v2)

A 1024×1024 editorial illustration entry for the Sofa Fluff Denial pairwise image judging competition (`u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1`).

## Concept

A golden retriever sits bolt upright and unbothered in front of an exploded deep-teal sofa, wearing a smug half-lidded side-eye expression while a tuft of white cotton stuffing sits squarely on its head and another clings to one lifted front paw. Burst upholstery seams, three sprung brass coil springs, a slumped fallen cushion, drifting fluff across a muted woven rug, and a single crooked frame on the warm plaster wall sell the joke in one second at thumbnail size.

## Art Direction & Honesty

- **Generation tool**: The artwork in `sofa-fluff.png` was generated with Nano Banana (Gemini image generation) at native 1024×1024 resolution and saved losslessly as an RGB PNG.
- **Editorial unslop direction**: Styled as a matte watercolor, gouache, and sepia-ink editorial illustration on textured warm cotton rag paper with a deliberate limited palette (petrol teal, honey gold, warm cream, terracotta-walnut, brass). No glossy 3D rendering, no generic gradients, no text, logos, or watermarks.
- **Improvements over v1**: Authentic medium-length feathered golden retriever ears, fibrous cotton-batting stuffing instead of boxy foam shapes, expressive hand-drawn linework, and strong center-figure contrast.

## How `main.py` Works

`main.py` uses only the Python standard library (no Pillow, no network, deterministic):

1. Resolves `sofa-fluff.png` relative to `main.py` so it works regardless of current working directory (including `cwd /`).
2. Validates the PNG signature, chunk structure, CRC checksums, and exact `1024x1024` `IHDR` dimensions.
3. When `/output` exists, writes `/output/entry.png` and `/output/sofa-fluff.png`.
4. Wraps filesystem writes in `try/except OSError` so it exits `0` cleanly on a read-only filesystem.

## Usage

```bash
python3 main.py
```

## License

MIT — see `LICENSE`.
