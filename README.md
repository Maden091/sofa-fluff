[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/Maden091/sofa-fluff/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/Maden091/sofa-fluff/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# Sofa Fluff Denial

Original 1024×1024 editorial-cartoon illustration rendered in pure Python stdlib (no Pillow, no NumPy): a golden retriever sitting proudly amidst an exploded teal sofa and piles of cushion fluff, pretending nothing happened.

## Usage

```bash
python3 main.py
```

- Renders deterministically via a 2× supersampled (`2048×2048` → `1024×1024`) planar scanline rasterizer and custom PNG encoder (`zlib` + `struct`).
- Writes `sofa-fluff.png` locally next to `main.py` and validates the PNG signature, IHDR CRC32, and exact `1024×1024` dimensions.
- Also writes `/output/entry.png` and `/output/entry.txt` when `/output` is writable.

## License

MIT — see `LICENSE`.
