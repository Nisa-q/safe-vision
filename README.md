# SafeVision

**Local-first video safety research: detect, remove where feasible, and intervene safely.**

[![CI](https://github.com/Nisa-q/safe-vision/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Nisa-q/safe-vision/actions/workflows/ci.yml)

SafeVision is an academic research and graduation project investigating how AI-assisted
visual analysis, image/video inpainting and adaptive scene intervention could reduce
exposure to age-inappropriate elements in online videos while preserving viewing continuity.
The intended experience operates on a video opened in the browser, without requiring a
viewer to upload a video file.

> **Current capability:** synthetic-only canonical annotation/dedup/grouped split tooling,
> a tested local health service, a Chrome Manifest V3 status popup,
> engineering checks and CI, plus a controlled HTML5 capture research spike.
> **AI filtering, protected playback, trained
> models and scene skipping are not implemented.** This is a research foundation, not a
> validated child-protection product. Repository descriptions and architecture diagrams
> describe research goals, not shipped filtering capabilities.

M2-WP01 is accepted and merged; native HTML5/CORS capture from one explicitly
authorized CC0 Wikimedia source passed. M2-WP02 adds an opt-in loaded-MV3 controlled
HTML5 player experiment with separate monochrome canvas output on an owned loopback
fixture. Versions0.0.3/0.0.4 use only `activeTab` and `scripting`, no broad host permission
or automatic injection. Source concealment and mute are controlled research features;
protection remains unavailable. This does not establish YouTube or other platform
support. See the [WP02 report](docs/reports/M2-WP02.md) and
[Turkish Chrome guide](docs/testing/M2-WP02-MANUAL.md). M2 runs independently alongside
M1; M1 closure is not a prerequisite. M2 remains OPEN.

WP02 targeted technical scope at3353eba is ACCEPTED/MERGED (PR61, main9ff725a,
main CI52093276589 SUCCESS); its whole platform/audio scope remains PARTIAL.
M2-WP03 version0.0.4 now adds explicit owned-fixture binary HTTP/WebSocket
roundtrip to a local CPU OpenCV dummy transform, bounded frame queues and
session/generation/error checks. The default service remains health-only;
research transport requires a private short-lived loopback bootstrap. No broader
Chrome permissions, video-upload workflow, AI or protection capability is added.
[WP03 report](docs/reports/M2-WP03.md),
[ADR013](docs/adr/ADR-013-LOCAL-BINARY-FRAME-TRANSPORT.md) and
[Turkish test steps](docs/testing/M2-WP03-MANUAL.md) separate unit/process/native
evidence and remaining gates. Real platform feasibility, audio routing/A-V sync,
hostile-page concealment and child safety remain unverified.

WP02's technical subset at e69a913 is manager ACCEPTED; the whole package remains
PARTIAL. [Targeted review](docs/reports/M2-WP02-TARGETED-REVIEW.md) adds bounded
stall diagnostics and a playing-event callback retry with the same two-second watchdog.

[WP03 synthetic preparation](docs/reports/M1-WP03.md) remains PARTIAL overall: real
rights/ethics/Drive/ingestion/readiness pending. PR57 technical subset accepted/merged.
No production filtering or model capability added.

PR59's synthetic M1-WP03 technical subset is also ACCEPTED/MERGED; full WP03 remains
PARTIAL. M2-WP01 is COMPLETE/ACCEPTED including the user/manager-verified loaded-MV3
popup smoke. [Integration record](docs/reports/M2-WP01-ACCEPTANCE-INTEGRATION.md).

## Why this project exists

Online videos can contain short-lived objects or broader scenes whose suitability depends
on age, context and policy. A single whole-video classification can lose that context;
blanket visual masking can disrupt useful content and viewing continuity. SafeVision
investigates a more selective approach: identify the relevant region or interval, evaluate
whether it can be removed reliably, and use an explicit alternative when it cannot.

Natural removal introduces its own risks: inaccurate masks, residual content, invented
pixels, temporal flicker and processing delays. These trade-offs must be measured alongside
detection errors and unnecessary blocking. The project does not assume inpainting is always
safer or preferable, and does not replace parental supervision.

## Research objectives and intended contribution

The research asks:

- How accurately and efficiently can lightweight pretrained or fine-tuned models identify
  selected visual objects and scene categories on the target hardware?
- How do classical and learning-based image/video completion methods compare in quality,
  temporal consistency and processing cost?
- How does a combined removal/skip/block policy affect exposure and loss of suitable content?
- Under which browser, media-access, timing and audio/video constraints is this feasible?

The intended contribution is an experimentally evaluated integration of **natural removal,
adaptive intervention and a local-first browser workflow**. Blur-only filtering remains a
comparison baseline. Individual components and scene skipping are established ideas; no
worldwide novelty, universal platform support or guaranteed safety is claimed.
[Research methodology](docs/14-RESEARCH-METHODOLOGY.md) defines the planned comparisons,
held-out evaluation and treatment of negative results.

## Capabilities and development status

| Capability | Status | Evidence or next gate |
|---|---|---|
| Local FastAPI process health | Implemented and tested | GET /health; loopback-only startup |
| Safe runtime exception logging | Implemented and tested | Real Uvicorn stdout/stderr and recovery regression |
| MV3 popup stating protection is unavailable | Implemented; DOM/build and user-loaded Chrome smoke PASS | Manager verified supplied popup evidence; no filtering claim |
| Locked tooling, lint/type/tests, CI gate | Implemented and tested | Linux/Windows backend, extension and documentation CI |
| Colab readiness and ML compatibility | Preflight CLI, sanitized notebook and source-based matrix implemented | Actual Colab Torch CPU/CUDA smoke PASS on T4 (2026-12-11); M0 accepted and formally closed |
| Dataset candidate registry | Implemented metadata/rights/taxonomy validation | [M1-WP01 PARTIAL](docs/reports/M1-WP01.md); no dataset downloaded or rights approved |
| Offline ingestion preparation | Synthetic technical preparation COMPLETE, including verified user CPU-Colab3.13.18 smoke | [M1-WP02 PARTIAL](docs/reports/M1-WP02-COLAB-EVIDENCE-ACCEPTANCE.md); real rights/ethics/Drive/ingestion still pending |
| HTML5 capture research | M2-WP01 COMPLETE/ACCEPTED, controlled/native and one authorized online file PASS | [Acceptance record](docs/reports/M2-WP01-ACCEPTANCE-INTEGRATION.md); M2 milestone remains open |
| Protected playback and online integration | Planned feasibility work | M2 remaining gates, followed by M9 integration |
| Detection, segmentation and tracking | Planned research | Data/rights audit and model evaluation first |
| Inpainting and scene intervention | Planned/experimental | Quality, timing, safety and licensing gates |
| Real-time performance or child-protection efficacy | Unverified | No measured benchmark or efficacy evidence |

The project manager accepted M0-WP01, M0-WP02 and the logging remediation. Acceptance,
merge status and milestone closure are separate records. See
[CURRENT-STATE](docs/CURRENT-STATE.md) for the current branch/PR state and
[the roadmap](docs/08-ROADMAP.md) for the remaining work.

## Intended workflow and architecture — planned

The target design is a **modular Python monolith with an independent TypeScript browser
extension**, maintained in one monorepo and one Python distribution. The following pipeline
is planned; its boxes do not indicate existing implementations.

```mermaid
flowchart LR
  subgraph Browser[Browser extension — planned video workflow]
    Capture[Video capture]
    Playback[Protected playback]
  end
  subgraph Local[Local inference runtime — planned analysis pipeline]
    Detect[Object detection] --> Segment[Segmentation]
    Segment --> Track[Tracking]
    Track --> Policy[Policy engine]
    Scene[Scene analysis] --> Policy
    Policy --> Inpaint[Image or video inpainting]
    Inpaint --> Validate[Output validation]
    Policy --> Validate
  end
  Capture --> Detect
  Capture --> Scene
  Validate --> Playback
```

The implemented runtime currently serves health requests only; the extension popup
shows prototype status. Capture research runs separately. Online capture must respect media rights, browser restrictions
and user consent. The policy and output gate must reject unavailable, incomplete or stale
analysis rather than silently presenting untreated frames as protected.
[Architecture](docs/02-ARCHITECTURE.md), [contracts](docs/03-MODULE-CONTRACTS.md) and
[security](docs/11-SECURITY-PRIVACY.md) describe the target boundaries and unresolved risks.

### Intervention strategies — planned

| Action | Intended meaning | Required evidence |
|---|---|---|
| PASS | Present an analyzed, approved frame or interval | Valid analysis, session and timing coverage |
| REMOVE | Remove a localized element using inpainting | Valid mask, feasible method and acceptable output checks |
| SKIP | Seek past a disallowed scene | Verified interval end and approved resume point |
| BLOCK | Conceal/pause when safe output is unavailable | Explicit neutral output; appropriate audio handling |

Unknown scene boundaries do not justify a blind fixed-duration seek. Fail-closed software
behavior cannot eliminate model false negatives or prove that a video is safe.

## Technology stack and actual repository layout

| Area | Working foundation | Future candidates — not selected dependencies |
|---|---|---|
| Backend | Python 3.14.2, uv, FastAPI, Uvicorn | ONNX Runtime/OpenVINO and model adapters, subject to evidence |
| Extension | Manifest V3, strict TypeScript, esbuild, npm, controlled HTML5 capture | Online capture/transport/player after feasibility |
| Quality | pytest, Ruff, Pyright; Vitest, ESLint, Prettier | Targeted contract/E2E/model tests as implemented |
| CI | GitHub Actions, standard hosted CPU runners, required ci-gate | No GPU training inside public CI |
| Training | Colab-first strategy; preparation is M0-WP03 | PyTorch and task-specific tools after compatibility review |
| Artifacts | Code and sanitized metadata in Git | Private approved data/weights outside Git; Drive not configured |

```text
.github/                 CI, Dependabot and issue/PR templates
apps/extension/          MV3 popup, capture research, source assets, tests and build
src/safevision/          Health-only API and local runtime entry point
tests/                   Backend, runtime-log, CI-gate and documentation tests
scripts/                 Health smoke, environment preflight and notebook/docs validation
ml/notebooks/            Sanitized 00_environment_check.ipynb (no execution outputs)
configs/training/        Inspection-only versioned preflight profile
datasets/registry/       Metadata-only candidates and registry contract
docs/                    Requirements, architecture, research, milestones and reports
pyproject.toml           Single Python src-layout distribution
uv.lock                  Locked lightweight runtime and development dependencies
```

This is the current source layout, not the full future directory proposal. Future training
and detection modules are not created merely as empty placeholders.

## Getting started

### Prerequisites

The foundation has been verified with **Python 3.14.2, uv 0.13.12, Node.js 24.15.0 and
npm 11.12.1**. Install tools from their official sources. Do not disable Windows Application
Control or change security settings to run a blocked interpreter.
[Development guide](docs/04-DEVELOPMENT-GUIDE.md) records the verified commands and
[ADR-006](docs/adr/ADR-006-FOUNDATION-TOOLCHAIN.md) explains the current Python choice.
Future training compatibility is a separate decision; Python 3.14 is not assumed for Colab.

```shell
git clone https://github.com/Nisa-q/safe-vision.git
cd safe-vision
uv sync --locked --group dev
uv run --locked safevision
```

The supported entry point binds to **127.0.0.1:8765**. In another terminal:

```shell
curl http://127.0.0.1:8765/health
```

PowerShell alternative: `Invoke-RestMethod http://127.0.0.1:8765/health`.
The response `{"status":"ok"}` indicates process liveness only, not filtering readiness.
Stop with Ctrl+C. Use `uv sync --locked --no-dev` for a runtime-only installation.
The supported entry point applies the tested exception-log policy; a custom Uvicorn/logging
configuration is outside that verification.

### Build and load the extension

```shell
cd apps/extension
npm ci
npm run build
npm run verify:build
```

In Chrome, open `chrome://extensions`, enable Developer mode and use **Load unpacked** to
select `apps/extension/dist`. Open SafeVision from the extensions menu. The popup should say
**“Protection is unavailable”** and **“AI filtering is not implemented. Videos are not
filtered.”** No Chrome access permissions are declared. The manifest description alone is
not proof that the popup works. The user-loaded popup smoke was verified by the
manager; this was supplied evidence, not a new agent-run browser test.
Do not use this prototype as protection for a child.

## Colab, data and model lifecycle — planned research workflow

Large-model training belongs in an authorized **Google Colab GPU environment**, with
local CPU development and future local inference. Colab GPU availability, type, memory and
quota are not guaranteed. No paid resources are enabled, and this foundation has not trained
or downloaded a model. M0-WP03 provides a [source notebook](ml/notebooks/00_environment_check.ipynb),
[compatibility matrix](docs/ENVIRONMENT-COMPATIBILITY.md) and stdlib preflight before
training. [Actual Colab CPU/CUDA smoke passed on a free T4](docs/reports/M0-WP03.md)
on 2026-12-11; this does not approve a model/training stack. See the
[training bootstrap guide](docs/07-TRAINING-PIPELINE.md).

Dataset availability, media rights, annotation quality and ethical suitability are separate
gates. A public dataset listing or code license does not establish permission to train,
store in a cloud service or redistribute its media. Categories and age policy remain open;
safe synthetic fixtures are preferred for early engineering checks.

Git stores code, approved sanitized registries and aggregate results. Raw media, credentials,
private Drive identifiers, checkpoints and restricted weights stay outside Git. Model
promotion will require provenance, hashes, class/preprocessing contracts, export parity and
target-hardware evaluation; it will not happen automatically when training finishes.
[Data strategy](docs/05-DATA-STRATEGY.md), [model strategy](docs/06-MODEL-STRATEGY.md) and
[training plan](docs/07-TRAINING-PIPELINE.md) define these future processes.

## Testing and CI/CD

From the repository root:

```shell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pyright
uv run --locked pytest
uv run --locked python scripts/smoke_health.py
uv run --locked python scripts/check_docs.py
uv run --locked python scripts/check_notebooks.py
uv run --locked python scripts/environment_check.py --json preflight-reports/local.json
```

From `apps/extension`:

```shell
npm run lint
npm run format:check
npm run typecheck
npm test
npm run build
npm run verify:build
```

This branch has **247 backend tests and 33 extension tests**. The real-process
privacy regression checks a synthetic failure's response, stdout/stderr, recovery and child
cleanup. These are software checks, not AI accuracy or safety-efficacy measurements.

[CI](.github/workflows/ci.yml) runs backend checks on Ubuntu and Windows, extension checks,
and local documentation checks. Its stable `ci-gate` fails if any required job fails, is
cancelled or is unexpectedly skipped. Dependencies are installed from lockfiles; Actions
are pinned to verified commit SHAs. CI uses minimal permissions and safe fixtures, with no
Drive secrets, datasets, model weights or GPU training. See [CI/CD](docs/10-CI-CD.md).

Development follows feature branches and PRs, protected main and squash merge. Release
publishing and Chrome Web Store distribution are not implemented or authorized by default.

## Roadmap

| Milestone | Research/engineering focus |
|---|---|
| M0 | Formally CLOSED; foundation and Colab readiness accepted/merged with actual GPU proof |
| M1–M2 | Data rights/taxonomy and browser video feasibility |
| M3–M5 | Neutral baseline, detection training, segmentation and tracking |
| M6–M8 | Inpainting, scene intelligence and adaptive intervention policy |
| M9–M11 | Browser integration, measured optimization and reliability/security |
| M12–M13 | Independent academic evaluation and a verified research release |

Only work packages explicitly authorized by the project manager are executed. June 2027 is
an unconfirmed planning assumption, not an official academic deadline. No target FPS is a
measured result. [Detailed roadmap](docs/08-ROADMAP.md),
[milestone catalog](docs/milestones/README.md), [issue map](docs/ISSUE-MAP.md).

## Documentation and academic references

Start with [CURRENT-STATE](docs/CURRENT-STATE.md) for actual progress and the
[documentation index](docs/README.md) for the full collection. The primary README is English;
existing detailed engineering/research documents may remain Turkish.

| Topic | Documentation |
|---|---|
| Scope and traceability | [Overview](docs/00-PROJECT-OVERVIEW.md), [requirements](docs/01-REQUIREMENTS.md) |
| Design | [Architecture](docs/02-ARCHITECTURE.md), [contracts](docs/03-MODULE-CONTRACTS.md), [ADRs](docs/adr/README.md) |
| Development and quality | [Development](docs/04-DEVELOPMENT-GUIDE.md), [tests](docs/09-TEST-STRATEGY.md), [CI/CD](docs/10-CI-CD.md) |
| Research planning | [Methodology](docs/14-RESEARCH-METHODOLOGY.md), [benchmarks](docs/12-BENCHMARK-PROTOCOL.md) |
| Evidence | [Foundation report](docs/reports/M0-WP01-WP02.md), [privacy remediation](docs/reports/M0-WP02-REVIEW-REMEDIATION.md) |

Research starting points include LaMa for image inpainting, ProPainter for video inpainting,
and published content-moderation/scene-analysis approaches. They are candidates, not approved
models or dependencies. [Related work](docs/research/RELATED-WORK.md) and
[references](docs/research/REFERENCES.md) record sources and remaining verification work.
The TÜBİTAK methodology is summarized through requirements; unpublished application documents
are not published. Claims in papers or commercial products are not independent SafeVision
benchmark evidence.

## Privacy, security and limitations

Local-first processing is the intended inference strategy. The current API accepts no media;
the extension performs no capture or filtering. Browser permissions, session pairing,
protected playback, CORS/DRM restrictions, false negatives, output quality, temporal consistency
and CPU throughput remain future evaluation concerns. No protection, clinical benefit,
real-time performance or universal platform support is guaranteed.

Report vulnerabilities privately using GitHub's enabled private vulnerability reporting;
do not post secrets or sensitive media in public issues.
[Security policy](SECURITY.md), [threat model](docs/11-SECURITY-PRIVACY.md),
[risk register](docs/RISK-REGISTER.md), [known limitations](docs/KNOWN-LIMITATIONS.md).

## Contributing and license status

Read [CONTRIBUTING](CONTRIBUTING.md), [AGENTS](AGENTS.md) and the relevant work package
before proposing changes. Include actual test evidence, documentation updates and the
privacy/licensing implications in a PR. Preserve negative results and unsupported cases.

**A source-code license has not been approved.** Public repository access does not grant
an open-source license. No MIT/Apache license badge or LICENSE text is supplied.
See [LICENSE-DECISION](LICENSE-DECISION.md) for the pending decision and
[THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES.md) for dependency and candidate licensing.
