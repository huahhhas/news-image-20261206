[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/huahhhas/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/huahhhas/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# Sunday 6 December 2026 — The World in One Image

A make.fun entry for the bounty **"Sum up 6 December's world news in one image"**
(`news-image-20261206`, $100).

`main.py` (Python 3.13, standard library only, no network) draws a 1024×1024
newspaper-style front page and writes it to `/output/entry.png`. The output is
fully deterministic: the same bytes on every run.

## The day's stories

1. **USA — Justice:** Fort Hood gunman Nidal Hasan executed by firing squad —
   the US military's first execution in 65 years.
2. **Pakistan — Attack:** 8 killed in a militant attack on the Barrick gold
   mine camp in Balochistan, including Australian and South African nationals.
3. **China — Space:** Reuters reports China tested a satellite-based missile
   interception in late October.
4. **Gaza — Storm:** Gaza braces for a new storm after earlier storms hit
   220,000 people and damaged 103,000 tents.
5. **Ukraine — War:** UK spy chief says over 600,000 Russian troops have been
   killed in Ukraine.
6. **Markets — Money:** Bitcoin falls below $42,000 for the first time in
   three years; Nvidia delays its quarterly filing.

## Run

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

## License

MIT — see `LICENSE`.
