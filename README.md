# u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/oxrhein/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/oxrhein/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

Caught at 3 A.M.: the clock says three, the moon is up, and the fridge door
has just opened on the food's secret party -- the milk throws its arms up,
the cheese is still wearing its party hat, an egg partied too hard, and one
slice of cake is already missing, fork still in it.

`main.py` is standard-library only. It renders the scene at 2x with its own
tiny rasterizer (spans, ellipses, polygons, thick lines), box-downsamples to
1024x1024, encodes the PNG by hand (zlib + struct), and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png`, asserting the PNG signature, dimensions,
and the 1 MiB gate before it exits.
