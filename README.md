[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/Maden091/sofa-fluff/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/Maden091/sofa-fluff/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# Sofa Fluff Denial

An original, family-friendly square editorial illustration for the *Sofa Fluff Denial* visual bounty: a proud golden retriever sitting dead-center in a burst deep-teal sofa amid a snowstorm of white pillow fluff, shooting a half-lidded smug side-eye of total "wasn't me" denial.

## Artwork & Craft

- **File:** `sofa-fluff.png`
- **Format:** Square PNG, `1024x1024` pixels, `717,725` bytes (`700.9 KiB`, under 1 MiB)
- **Visual Direction:** Full-bleed close-up in warm gouache and dry-brush ink illustration style with a saturated mid-century palette (deep emerald-teal sofa, honey-gold fur, brick-coral woven rug, ochre-mustard wall, bright white cotton stuffing).
- **Elements Included:** Golden retriever filling ~65% of the frame with half-lidded side-eye and smug closed smile; fluff perched on the head like a hat, a tuft on the nose, and a clump on one raised front paw; airborne fluff and rug drifts; split sofa seams and protruding coil springs; tumbled rust/marigold throw pillows; crooked framed floral painting; zero text, logos, or recognizable characters.
- **Authorship Disclosure:** The illustration was generated using Google Gemini Nano Banana image generation across three distinct editorial-style candidates, visually inspected at both full `1024x1024` and thumbnail scale, selected for clarity and clean anatomy, and encoded losslessly in dimensions (`1024x1024`) to an adaptive 256-color PNG so it stays crisp and under 1 MiB.

## Running

Requires Python 3 (standard library only, no external dependencies):

```bash
python3 main.py
```

`main.py` locates `sofa-fluff.png` relative to itself (safe from any working directory such as `/`), validates PNG structure and square `1024x1024` dimensions, writes `entry.png` and `sofa-fluff.png` to `MAKEFUN_OUTPUT_DIR` and/or `/output` when present, and exits `0` cleanly even on read-only filesystems.

## License

MIT — see [LICENSE](LICENSE).
