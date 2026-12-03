# CURRENT STATE — 2026-12-03

M0 **IN_PROGRESS**; PR #35 OPEN ve merge edilmedi. M0-WP03 **NOT STARTED**.

| Paket | Uygulama / düzeltme | Proje yöneticisi kabulü | GitHub |
|---|---|---|---|
| M0-WP01 | COMPLETE | ACCEPTED (fd801c0 incelemesi) | #1 closed; PR merge edilmedi |
| M0-WP02 | Remediation COMPLETE / READY FOR REVIEW; CI PASS | ACCEPTED (9421c49 incelemesi); teknik uygulama COMPLETE | #2 open; doğrulanmış merge sonrası kapatılacak |
| M0-WP03 | NOT STARTED | Henüz değerlendirilmedi | #3 open; M0 açık |

Repository https://github.com/Nisa-q/safe-vision, origin aynı deponun HTTPS .git
adresi. CLI Nisa-q; mevcut branch `feat/m0-engineering-foundation`.
İncelenen başlangıç commit’i `fd801c0624edc440e10b7b4637c1ba30c6de073c` ve
[önceki yeşil CI](https://github.com/Nisa-q/safe-vision/actions/runs/47104588628)
korundu. Güncel PR head/CI: [PR #35 checks](https://github.com/Nisa-q/safe-vision/pull/35/checks).
Remediation commit `1d1f0599e895c27bf2054aaa582d8caf9088bf46`;
[CI 47107862885](https://github.com/Nisa-q/safe-vision/actions/runs/47107862885)
Linux/Windows backend (27 test), extension, docs ve ci-gate success.
Sonraki kanıt/dokümantasyon commit’i aynı PR’da; güncel HEAD `git rev-parse HEAD`.
Ayrıntı [remediation raporunda](reports/M0-WP02-REVIEW-REMEDIATION.md).

P1 log gizliliği bulgusu gerçek Uvicorn 0.55.0 / Starlette 1.10.0 sürecinde
tekrar üretildi: temiz 500 yanıtına karşın exception sentinel stderr’e çıkıyordu.
Default runtime log sink’ine exception sanitization eklendi; response/stdout/stderr
ve hata sonrası health regresyonu artık pytest içinde, mevcut Linux/Windows CI’da.
Loopback ve health sözleşmesi değişmedi. Yerel backend 27, extension 2 test geçti.

Runtime yalnız health-only; popup AI filtrelemenin bulunmadığını gösteriyor.
Model/capture/inpainting/skip/training/Drive/Colab/release yok. Manuel Chrome smoke
NOT RUN: önceki native Chrome denemesi mevcut URL güvenle belirlenemediği için araç politikasıyla durduruldu; manifest açıklaması popup kanıtı sayılmadı. Durdurulan işlem tekrarlanmaz. DOM ve manifest/build testleri geçti.

Main ruleset 28654954 active olarak tekrar okundu; koruma, merge yöntemleri,
workflow/SHA pinleri ve lockfile’lar değiştirilmedi. Önceki negatif gate deneyi
47103480423 korundu, tekrar edilmedi. [Tarihsel ilk uygulama raporu](reports/M0-WP01-WP02.md)
değiştirilmedi; oradaki COMPLETE/kabul öncesi beyanları bu review kaydı günceller.

M0-WP03’e atanan açık işler: Python 3.14 ile PyTorch/OpenCV/ONNX Runtime/OpenVINO
ve aday modellerin uyumluluk matrisi, Colab/runtime ortam kararı; onaylı sanitize
source notebook’ları track edebilmek için global *.ipynb ignore kuralını daraltma,
checkpoint/output/credentials/özel Drive path/hassas veri hariç tutma kontrolleri.
Bu işlerin implementasyonu başlatılmadı. Kaynak kod lisansı/kurum hakları açık;
Project OAuth scope genişletilmedi. Yeni yetki: README ve belge envanteri → yeşil latest-head CI → PR #35 squash merge → main CI doğrulaması → ayrı branch/PR üzerinde M0-WP03. Merge henüz yapılmadı.
