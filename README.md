# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun competition](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![make.fun rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/liuyue449-spec/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/rank.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![make.fun reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/liuyue449-spec/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/reward.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

An entry for the make.fun competition
[Loaf Achieved: A Flour-Dusted Robot's First Sourdough](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7).

## The picture

A tiny, earnest kitchen robot — apron, cheek and mittens dusted white with
flour, one big glowing eye squinting with pride — strains on tiptoe, one
shoe kicked up with the effort, to hoist a wooden board overhead. On it
sits its first sourdough: a proud fat shoulder on the left, three scoring
slashes sprung open, steam curling up… and a long right side that leans,
sags and droops over the board's low edge, shedding crumbs. Around it, a
warm morning kitchen: arched window, shelf of flour jars, a tipped flour
sack, a dusted rolling pin, flour clouds, footprints and triumph sparkles.

Charm first, comedy second, clarity always: one focal point (robot + loaf),
clean silhouettes, and the joke — total pride in a hilariously lopsided
loaf — reads at a glance.

## How it works

`main.py` is a pure-stdlib procedural illustration: signed-distance shapes
(ellipses, rounded rectangles, capsules, polygons, arcs) filled with
1-pixel antialiasing and row gradients, encoded as PNG with `zlib`.
No assets, no network, fully deterministic.

## Run

```sh
python3 main.py            # writes /output/entry.png (1024x1024)
MAKEFUN_OUTPUT_DIR=./out python3 main.py   # or choose the output folder
```

If `/output` is not writable it falls back to `./output/entry.png`.
Output is a 1024×1024 PNG well under the 1 MiB gate.

## License

MIT — see [LICENSE](LICENSE).
