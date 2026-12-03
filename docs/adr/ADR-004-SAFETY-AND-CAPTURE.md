# ADR-004 — Local-first capture and fail-closed policy

Date: 2026-12-03.

Status: PROPOSED baseline. Canvas/HTML5 first, permitted tabCapture fallback, separate controlled output; no DRM bypass. Unknown/unprocessed/timeout -> BLOCK, verified interval -> SKIP, localized valid mask -> REMOVE, approved clean -> PASS. Alternatives blur-only comparison and remote GPU require explicit tradeoff. Future frame access uncertain; no blind seek. Security software invariant not perfect ML. M2 spike before costly training, M8/M9 test. See 02/03/11.
