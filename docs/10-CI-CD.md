# 10 — CI/CD ve DevSecOps

## WP03 compatibility addition

Docs additionally runs `python scripts/prepare_synthetic_data.py --require-python-313 --output ingestion-runs/wp03-ci`
after actual Python3.13 selection. No new job/permission/dependency/action pin or bypass.
Backend remains3.14 Linux/Windows; old Colab contract intact.


## Uygulanan M0 CI

[ci.yml](../.github/workflows/ci.yml) PR, main push ve manuel dispatch ile çalışır.
Backend Ubuntu 24.04/Windows: `uv sync --locked --group dev`, Ruff lint/format, strict
Pyright ve pytest. Extension Linux: `npm ci`, ESLint, Prettier check, tsc, Vitest,
production build, manifest/asset/sürüm doğrulaması. Docs: gerekli belgeler ve yerel
Markdown dosya/fragment bağlantıları, ağ istemeden denetlenir.

`ci-gate` always çalışır, backend/extension/docs sonuçlarının hepsini `success`
ister. Eksik, cancelled, skipped ve failure başarısızdır. Matrix backend herhangi
bir platformda hata verirse gate geçmez. Script ve pozitif/negatif unit testleri
mevcuttur. Gerçek kasıtlı hata ve düzeltilmiş PR CI kanıtları
[raporda](reports/M0-WP01-WP02.md) tutulur; yerel test uzak CI yerine geçmez.

Python 3.14.2, Node 24.15.0, uv 0.13.12. Ubuntu 26.04 için bu Python paketinin bulunmadığı ilk run ile görüldüğünden Linux runner ubuntu-24.04 olarak pinlendi. Upstream tag API’si ile kontrol edilen
Action commit’leri tam SHA ile pinlidir; Dependabot updates bunları güncelleyebilir.
`contents: read`, checkout persist-credentials false; fork secrets, Drive/GPU,
self-hosted runner veya pull_request_target yok. Job timeout ve PR/ref concurrency
cancellation vardır. uv/npm download cache kullanılır, build veya medya artifacts
yüklenmez. [Dependabot](../.github/dependabot.yml): uv/npm/GitHub Actions weekly.

## Governance

Hedef: GitHub Flow, squash-only, lineer main, PR + required ci-gate, force-push ve
silme koruması, conversation resolution, merge sonrası branch temizliği. Gerçek
CI check oluştuktan sonra kurallar uygulanır. Tek geliştirici için ikinci kişinin
zorunlu onayı yoktur. İlk uygulama PR’ı proje yöneticisi incelemeden merge edilmez.
Gerçek settings/ruleset ve security state raporda API kanıtıyla tutulur.

Repository public, standart GitHub-hosted CPU runner kullanır; ücretli runner veya
özellik açılmaz. [GitHub billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
koşulları genel referanstır; sınırsız kota iddiası yoktur. Release/tag, CodeQL ve
ayrı güvenlik/benchmark/dataset/model/E2E workflow’ları bu teslimde oluşturulmaz.

## İleri aşamalar — uygulanmadı

M2 kontrollü/gerçek capture E2E; M1 dataset validation; M4 model parity;
M3/M10 target CPU benchmark; M13 yetkili release. Colab eğitiminde yalnız test edilmiş
onaylı commit, özel izinli Drive ve hash/provenance kullanılır. Public CI bu verilere
bağlanmaz. [Release süreci](13-RELEASE-PROCESS.md) gelecek tasarımdır.

## Foundation review remediation

Mevcut backend pytest adımı gerçek Uvicorn stdout/stderr privacy ve recovery
regresyonunu da çalıştırır; matrix/gate/permissions/Action pinleri değişmedi.
Önceki deliberate failure deneyi tekrar edilmez. Son review/CI kanıtı
[remediation raporunda](reports/M0-WP02-REVIEW-REMEDIATION.md); ilk rapor tarihsel kayıttır.

## Notebook source validation

Mevcut docs job’ı ayrıca `python scripts/check_notebooks.py` çalıştırır; yeni workflow yok. Backend pytest environment ve notebook validator unit testlerini içerir. Public CI’da GPU framework install, gerçek model/data veya GPU zorunluluğu yoktur; ci-gate aynı backend/extension/docs sonuçlarını zorunlu tutar.

M1-WP01 existing docs job additionally runs `python scripts/check_dataset_registry.py`; synthetic registry tests run in normal backend pytest. No dataset/network/Drive/GPU required. [Contract](../datasets/registry/README.md).


Registry docs job also checks --base-ref from event PR-base/main-before SHA with
fetch-depth0 and persist-credentials=false. When main lacks registry, committed
datasets/registry/history/reviewed-v1.json is checked against the pinned canonical
digest; its source commit9fab149 need not exist after squash/branch deletion.
Missing/malformed/altered seed fails, never skips history. A base with registry uses
that Git snapshot. First main push uses event.before with the same durable seed.
Only Git JSON is read; base code not executed. Manual dispatch compares current
snapshot; no claim it audits earlier history. [Contract](../datasets/registry/README.md).

WP02 adds `python scripts/check_data_git.py` to the same docs job: reject indexed
payload roots/extensions, including force-added ignored files. No new workflow,
secret, network/data/Drive/GPU or permission requirement. Synthetic archive/ingestion
tests run within the existing backend pytest matrix. Guard limitations and real-data
authorization boundaries: [ADR009](adr/ADR-009-OFFLINE-INGESTION.md).

Targeted WP02 compatibility proof: at the end of the SAME docs job, the pinned
setup-python Action selects3.13, then `ingestion_smoke_check.py --require-python-313`
compiles the offline import graph and runs two actual synthetic ingestions; index
guard also runs with3.13. Runtime/backend remains3.14.2, no dependency install needed
for this check. The existing required docs→ci-gate chain enforces failure, not optional.
Source notebook checker now explicitly permits only M0 preflight + CPU ingestion smoke;
both must remain output-free. No actual Colab/Drive execution is claimed by CI.
