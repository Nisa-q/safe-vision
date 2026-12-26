# M1-WP02 — CPU Colab synthetic smoke: kullanıcı adımları

**Gerçek kullanıcı CPU-Colab koşusu PASS ve kanıt doğrulandı.** Python3.13.18, temiz pinned source ve7/7 GitHub kaynak hash eşleşmesi: [orijinal JSON](../reports/evidence/M1-WP02-COLAB-SYNTHETIC.json), [kabul kaydı](../reports/M1-WP02-COLAB-EVIDENCE-ACCEPTANCE.md). Sentetik/Colab teknik hazırlık COMPLETE; bütünsel WP02 PARTIAL, PR57 DRAFT/unmerged. Yerel3.13 hâlâ yok; Drive ve gerçek dataset ingestion yetkisi yok. Aşağıdaki adımlar gerektiğinde tekrar koşu içindir; mevcut kanıt için yeniden çalıştırma gerekmiyor.

## Kullanıcının yapacağı adımlar

1. [Kaynak notebook'u](../../ml/notebooks/01_synthetic_ingestion_smoke.ipynb) açın.
   GitHub'da PR57 → Files changed üzerinden aynı dosyayı bulabilirsiniz. M0'nun
   `00_environment_check.ipynb` dosyasını bu test için kullanmayın; o değişmedi.
2. Colab'da **File → Open notebook → GitHub** ile `Nisa-q/safe-vision` reposunun
   `codex/m1-wp02-safe-ingestion` branch'inden
   `ml/notebooks/01_synthetic_ingestion_smoke.ipynb` dosyasını seçin. Son teslimdeki
   full notebook-head SHA linki varsa onu tercih edin; branch zamanla değişebilir.
3. `SOURCE_COMMIT` değerini kontrol edin:
   `45d8bb5fc122656cf5d8a6362baba501c469fa96`.
   Notebook yalnız bu test edilmiş script revision'ını getirir ve checkout SHA'sını
   doğrular. Erişilemiyorsa durur; `main` veya başka revision ile değiştirmeyin.
4. **Runtime → Change runtime type**: Python3 ve **Hardware accelerator: None**
   (CPU). Ücretsiz standart ortam yeterli; GPU veya ücretli kaynak seçmeyin.
   Google girişini gerekiyorsa siz tamamlayın. Drive bağlamayın.
5. **Run all** çalıştırın. Notebook sadece public proje kodunu getirir; paket/model/
   dataset indirmez. Kendi tiny geometrik fixture'ını geçici alanda üretip staging'i
   iki kere doğrular; işlem bittiğinde fixture temizlenir. GPU/ML kurulum hücresi yoktur.
6. Aşağıdaki başarı alanlarını kontrol edin. Son hücre sadece güvenli
   `synthetic-ingestion-report.json` dosyasını tarayıcıdan indirir; Drive upload değildir.

## Beklenen gerçek çıktı

| Alan | Beklenen |
|---|---|
| Source commit / repository.commit | Tam45d8bb5fc122656cf5d8a6362baba501c469fa96 |
| repository.tracked_changes | false |
| execution_environment | colab |
| python | Gerçek gözlenen sürüm;3.13 CI'da doğrulanmış,3.14 local/CI runtime'dır |
| checks.source / syntax / synthetic_repeat | Her biri PASS |
| synthetic_artifact.file_count |2 (üretilmiş geometrik görüntü + sentetik etiket; gerçek dataset değil) |
| real_data_accessed / drive_accessed / training_ready | Hepsi false |
| Synthetic ingestion exit code |0 |

PASS yalnız script syntax ve sentetik ingestion hazırlığını gösterir. Veri kullanım
izni, gerçek medya kalitesi, Drive erişimi, eğitim hazırlığı veya koruma başarısı değildir.
Report v1 yalnız allowlisted alanları içerir: source hash'leri, revision/dirty durumu,
Python sürümü, sabit check durumları ve sentetik hash/count. Ham dosya adları/paths,
credential, hostname, env dump veya raw exception içermez.

## Hata olursa

Pinned checkout/JSON/source revision hatasında durun; raw stderr veya notebook
outputs'unu public GitHub'a koymayın.3.13/3.14 dışında ortam görülürse otomatik
downgrade/upgrade/ML install yapmayın; manager'a gerçek sürümü bildirin. Syntax/smoke
FAIL, eksik rapor veya exit0 dışı sonuç başarı değildir. İndirilmiş allowlisted JSON'u
bu sohbet üzerinden paylaşabilirsiniz; ham medya/Drive linki gerekmez.

Çalıştırılmış notebook'u repo'ya commit etmeyin: kaynak çıktısız, execution_count=null,
attachments/özel metadata olmadan kalır. Artık gerçek kullanıcı JSON'u validator/source/hash kontrollerinden geçti ve arşivlendi; bu kanıt yalnız sentetik CPU koşusuna aittir, Drive veya gerçek veri izni değildir.
Sağlayıcı/etik/danışman ve Drive izinleri [ayrı kontrol listesinde](M1-WP02-INGESTION-PLAN.md)
PENDING. WP03/M2/model eğitimi veya sağlayıcı mesajı bu testin parçası değildir.
