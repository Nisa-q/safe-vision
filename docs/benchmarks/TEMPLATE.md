# Benchmark <id> — <date>

WP/commit/release/model hashes; dataset/clip IDs and input conditions; OS CPU GPU RAM/VRAM, threads/power mode, runtime/provider/versions, resolution/source FPS/codec, queue/config, warmup/cold, repetitions/duration, exact command. Baseline and variant identical input/hardware unless explicit hardware comparison.

| Metric | Baseline | Variant | Unit / n |
|---|---|---|---|
| capture/encode/transport/decode | TBD | TBD | ms P50/P95 |
| detect/segment/scene/inpaint/validate | TBD | TBD | ms P50/P95 |
| queue/render/end-to-end | TBD | TBD | ms P50/P95 |
| incoming/processed/displayed | TBD | TBD | fps |
| peak/steady RAM/VRAM | TBD | TBD | MB |
| exposure/overblock/stalls/AV drift | TBD | TBD | define per protocol |
| precision/recall/quality | TBD | TBD | same eval split |

Mean/std/median, distribution/thermal load, errors/limitations, result interpretation and next decision. Evidence paths and hashes, no actual viewer URLs/media or secrets. NOT RUN explicit. Safety regressions block optimization acceptance even if speed improves.
