# 13 — Release ve rollback

Continuous Delivery: versioned installable packages from tested code, not auto deployment to cloud. Public release rights gate. SemVer for software; extension manifest numeric compatible version; protocol version and model version independent, compatibility manifest ties exact versions. Before 1.0 research prototypes; no product safety guarantee.

## Release sequence

1. Milestone acceptance and critical safety tests pass, review known limitations and license/code/model/asset rights. Update docs, changelog Unreleased section into version and date, current-state and roadmap with evidence. Check clean tree and exact main commit; branch rules/CI verified.
2. Authorized tag `vX.Y.Z` on accepted commit; tag protection/ruleset where available. Release workflow verifies tag/commit/version, re-runs relevant tests/build with locked deps. No privileged artifact from untrusted PR. Build extension zip (manifest at its expected root), Python wheel/package or documented installer with target platform deps; no training deps. Test Windows install if target OS. No secret, raw data, personal paths or restricted weights in archives.
3. Generate SHA-256, SBOM (e.g. CycloneDX/SPDX as supported), third-party notices, compatibility manifest, release notes and provenance/attestation if supported. Draft release review before publishing, user approval for actual public upload. Model artifacts only distributed if explicit license; otherwise provide permission-compatible download/local setup instructions and checksum. No fake external links.
4. Clean install on target machine: install engine, load extension developer mode, start local API, model acquisition/validation, protected controlled playback and approved real source; unsupported state clear. Test uninstall/shutdown; no background server left unintentionally. Attach test evidence. Chrome Web Store future separate work; privacy/policy review and permissions. No automatic store submission.

## Compatibility example (schema proposal)

```json
{"release":"0.6.0","engine":"0.6.0","extension":"0.6.0","protocol":1,"policy":"1","models":[{"id":"detector-candidate","version":"pending","sha256":null}],"target_os":"pending","status":"draft"}
```

Missing hash/model in release manifest fails approved release; example is not usable. Versions of model class map/preprocessing/ONNX provider recorded. No model loading via arbitrary network URI. Startup readiness and handshake verify expected compatible set.

## Rollback

Retain previous valid engine/extension/model/config release set and hashes. On regression, stop protected session, block/mute, restore whole compatible set (not incompatible single component), verify hash/readiness and smoke tests. Critical vulnerability in previous release prevents rollback to it; block until corrected. Preserve experimental evidence and change status deprecated/rejected. Document migration and known limitations; never silently downgrade to raw video. Publish corrective patch and changelog after authorized review. Model-only promotion/rollback separate PR but compatible with installed engine/protocol.
