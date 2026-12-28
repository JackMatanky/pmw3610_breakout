# S8: stacking trials (not routed, not valid)

Layout trials on top of S7. None of them routes with zero errors. Do not use this board.

| Trial | Net area | Router result |
| --- | --- | --- |
| Stack U2 behind J2, move H1 left, cut the top-right corner (`build.py` default) | 212 mm2 | 0 DRC errors, 2 nets open |
| Also stack the six bottom capacitors on both sides and cut both strips (`build.s8-stack.py.txt`) | 188 to 195 mm2 | 4 to 9 nets open |

Findings:

- The U1 pins go through the board. The ball side under the pin ring is not free.
- Stacking only helps where a strip holds a part that is taller than the rest. Here the strips hold J2 (4.8 mm) in the top strip and 2.0 mm capacitors in the bottom strip.
- The charge-pump capacitor C4 must stay near U1 pads 12 and 13. Moving it breaks the charge-pump rules.
- The top-row signals run from pins at x 2.6 to 6.2 to J2 at x -8.3 to -1.8. They need a channel along the whole strip. Cutting the strip short blocks that channel.

Rebuild: `./build.sh` (same tools as S7).
