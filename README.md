# A Cat Secretly Running a Christmas Bakery

[![make.fun · u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)
[![rank](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/glenbergk-commits/cat-christmas-bakery/rank.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)
[![reward](https://make.fun/badge/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf/glenbergk-commits/cat-christmas-bakery/reward.svg)](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf)

An entry for the make.fun bounty
[A Cat Secretly Running a Christmas Bakery: Picture Contest](https://make.fun/bounty/u-kiencx-a-cat-secretly-running-a-christmas-bakery-6a7331bf).

## The picture

The bakery is closed. The cat is not.

Snow is falling past the dark window and the street is empty,
but inside, the wood oven is lit and the string lights are on.
An orange tabby in a tall chef's hat, a white apron and a red
neckerchief stands at the counter in the warm glow, piping
white icing onto a gingerbread man with total professional
focus -- one paw on the tray, tail up, mince pies cooling on
the oven and on a plate, a frosted gingerbread house already
finished, flour dusted everywhere and one floury paw print
left on the counter front. Its green eyes have just slid
sideways, and its mouth has just opened.

It has been caught. It is going to finish the cookie anyway.
Nothing in the picture needs a word.

## How it is made

- `artwork.py` paints the scene with Pillow from fixed
  coordinates only -- the one pseudo-random source, the snow
  outside the window, runs on a fixed seed -- so every run
  produces a byte-identical PNG that can be regenerated and
  compared at any time. The scene is painted at three times
  its final size and downscaled once, which keeps the edges
  smooth. Translucent work (the string-light glow, the oven
  warmth, the flour, the vignette) is painted on its own
  layers and composited, so it blends instead of overwriting.
- `entry.png` is the finished picture, 1024 by 1024 pixels.
- `main.py` is the program the grader runs. Using nothing but
  the standard library, it copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`) and
  verifies the copy byte for byte.

## Regenerating the picture

```sh
pip install pillow
python3 artwork.py entry.png
```

## License

MIT — see `LICENSE`.
