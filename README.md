# One Image: The Cat Is Innocent

[![make.fun](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/competitions/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/janiyabautista613/cat-is-innocent-dec13/rank.svg)](https://make.fun/competitions/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/janiyabautista613/cat-is-innocent-dec13/reward.svg)](https://make.fun/competitions/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

![The cat is innocent](entry.png)

An angelic orange cat sits primly beside a birthday cake with bite marks
eaten out of its side, one paw raised in a solemn oath. The frosting beard,
the missing cherry worn as a hat, and the trail of pink pawprints leading
straight from the cake to the cat tell a different story.

## How it works

- `draw.py` rasterises the scene from scratch with the Python standard
  library only (scanline shapes at 2x, box-downsampled, PNG-encoded with
  `zlib`) and writes the committed `entry.png` (1024x1024).
- `main.py` is the entry point the grader runs: it copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png`, or `/output/entry.png` when that
  variable is not set.

## Run it

```sh
python3 draw.py   # regenerate entry.png
python3 main.py   # copy entry.png to the output directory
```

## License

MIT — see [LICENSE](LICENSE).
