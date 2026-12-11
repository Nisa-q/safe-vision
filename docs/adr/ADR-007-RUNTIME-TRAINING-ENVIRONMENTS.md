# ADR-007 — Runtime ve eğitim ortamı sınırı

Date: 2026-12-03. Status: ACCEPTED for M0 preflight; training recipe approval pending.
REQ-14/15/16/17, issue #3.

## Context and evidence

Çalışan runtime Python3.14.2; bazı güncel ML paketlerinde cp314/abi3 wheel var.
Bu, YOLOX/MobileSAM/LaMa/ProPainter bütün adaylarının uyumunu kanıtlamaz. Özellikle
LaMa Python3.6/old scientific stack, ProPainter Python3.8/CUDA tarifi taşır.
[Kaynaklı matris](../ENVIRONMENT-COMPATIBILITY.md) metadata, doküman ve execution
kanıt seviyelerini ayırır. Karar anında gerçek Colab/GPU ortamı henüz doğrulanmamıştı.
2026-12-11 actual preflight: Python3.13.18/Torch2.14.1+cu130/T4 CPU+CUDA PASS;
[kanıt](../reports/M0-WP03.md). Bu >=3.11 inspection script’ini doğrular;3.12 araştırma
baseline önerisini veya bütün model stack’inin uyumluluğunu kanıtlamaz. Karar korunur.

## Decision

A seçeneği: local runtime3.14.2 aynen kalır; eğitim/export aynı repository’de ayrı
ortamda incelenir. Python3.12 başlangıç uyumluluk inceleme önerisidir, tüm adayların
onaylı ortak sürümü değildir. Colab’ın mevcut interpreter/Torch ortamını preflight
ile gözle; zorla downgrade/upgrade veya implicit ML install yapma. Paylaşılan
stdlib preflight scriptleri Python>=3.11 sözdizimiyle tutulur. Root Python dağıtımı
Colab’a pip install edilmek zorunda değildir; script doğrudan pinned checkout’tan
çalışır. Yeni bağımsız dağıtım/mikroservis/lockfile kataloğu oluşturulmaz.

## Alternatives and consequences

B: runtime ve training’i şimdi tek sürüme taşımak mevcut foundation’ı yeniden test
etmeyi ve OS uyumunu gerektirir; legacy aday sorunlarını tek başına çözmez, seçilmedi.
C: model başına şimdiden ayrı büyük ortamlar/dağıtımlar YAGNI; model seçimi sonrası
kanıtlı gerekirse değerlendirilir. CUDA/training runtime dependency olmaz.

Inspection-only JSON profile + full source SHA + gözlenen paket/hardware raporu
bu paketin tekrarlanabilirlik sınırıdır; training graph lock’u değildir. M1/M2
sonrası seçilen recipe için exact framework/build/transitive pins ve gerçek smoke
kanıtı gerekir. Uyumsuzluk çıkarsa migration ayrı etki/geri dönüş planıyla önerilir;
Windows Application Control kapatılmaz veya aşılmaz. GPU readiness actual tensor
execution olmadan PASS olmaz. Kaynak kod/model/veri lisansları ayrı kapılardır.
