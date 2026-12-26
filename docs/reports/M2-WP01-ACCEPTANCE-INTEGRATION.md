# Work package report — M2-WP01

- Status: **COMPLETE / ACCEPTED**. Kullanıcı/proje sahibi/manager kararı önceki
  PARTIAL ve loaded-MV3 NOT RUN kayıtlarını supersede eder. M2 milestone OPEN.
- Scope / requirements: issue8; REQ-07/08/09/11/16/17, HTML5 capture fizibilitesi.
- Branch / commit / PR / CI: accepted head `da622033eb1edca98c34c54a6432f5c9bcac9caa`,
  [CI51967179070](https://github.com/Nisa-q/safe-vision/actions/runs/51967179070)
  5/5 SUCCESS, [PR58](https://github.com/Nisa-q/safe-vision/pull/58).
  Entegrasyon son head CI ve squash/main kanıtı PR açıklamasında/final teslimde.
- Implemented outputs: kabul edilmiş capture kaynakları aynen korunur; main
  `54d2b81ee7685ab68b23c4e5551bafcf201e463a` normal merge ile uzlaştırılır.
  M1 ADR-010 değişmez; M2 HTML5 ADR'si mevcut numaralar kontrol edilerek ADR-011 olur.
- Changed files (önemli olanlar ve gerekçeleri): ortak durum/README/roadmap/test/risk
  belgeleri, ADR dosya adı/index/linkleri ve bu kabul kaydı. Kabul edilmiş runtime
  değişikliği yok; M1 source/tests/CI/kanıtları main ile aynı tutulur.
- Commands and test results:247 backend/33 extension PASS, exit0; Ruff check/format,
  health smoke,98 Markdown/0 hata,2 notebook/0 hata, trusted54d2b81 registry/history,
  indexed payload guard ve extension lint/format/type/build/verify PASS. Standart
  Pyright ve actual3.13 smoke son CI'da ayrıca doğrulanır. Önceki176+33 tarihsel.
- Acceptance criteria: kontrollü/native Chrome capture/lifecycle/CORS/izinli CC0
  online PASS; loaded-MV3 smoke PASS (kullanıcı/manager kanıtı); manager ACCEPTED.
  Genel platform/AI/child-protection iddiası yok.
- Data/model/benchmark versions and artifact paths: eski aggregate browser/source
  artifact'leri değişmedi; [native kanıt](evidence/M2-WP01-NATIVE-REVIEW-2026-12-26.json).
  Veri/model N/A. Yeni benchmark veya ajan tarafından tekrar koşulan popup testi yok.
- Documentation updates: CURRENT-STATE, roadmap, M02, README, CHANGELOG, test/risk/
  limitations ve [ADR-011](../adr/ADR-011-HTML5-CAPTURE-SPIKE.md) bağlantıları.
- Decisions and deviations / ADR: ADR numarası çakışması semantic/doc düzeltmesidir;
  M1 canonical ADR-010 korunur. Yalnız gerekli belge/ADR ve main uzlaştırma farkları
  varsa başarılı exact-head CI sonrası korumalı squash merge kullanıcı tarafından yetkili.
- Security, privacy, licensing checks: kişisel ekran görüntüsü Git'e eklenmedi.
  Yeni medya, izin/dependency veya runtime davranış değişikliği yok. M1 hak/etik/
  Colab/readiness durumları geriye götürülmez; training_ready=false korunur.
- Blockers, known limitations, unresolved risks: WP01 scope kabulü platform-geneli
  destek değildir; M2 milestone exit gate'leri açık. WP02 yalnız bu PR merge ve
  başarılı yeni main push CI sonrasında ayrı branch'te başlayabilir.
- Recommended next package (başlatılmadı): M2-WP02; A entegrasyon gate'i ön koşuldur.

## Kullanıcının sağladığı loaded-MV3 kanıtı

Kullanıcı Chrome'a bu worktree'nin `apps/extension/dist` klasörünü yüklediğini,
manager'ın gerçek popup ekran görüntüsünde “Research prototype”, “Protection is
unavailable.” ve “AI filtering is not implemented. Videos are not filtered.”
metinlerini doğruladığını bildirdi. Evidence origin: **kullanıcı/manager beyanı ve
manager'ın görsel incelemesi**. Ajan bu smoke'u yeniden çalıştırmadı; kişisel
ekran görüntüsünü almadı, yeniden oluşturmadı veya public repo'ya koymadı.
Bu kabul yalnız mevcut popup/build için geçerlidir; ileride WP02 izin/runtime
değişikliği olursa gerçek loaded-MV3 capture ayrı test edilir.

## Paralel M1 kabulü

PR59 accepted `0d831428140621afa7cbba0c902c17c9623bca54` protected squash ile
main54d2b81'e alındı; [main CI51968946428](https://github.com/Nisa-q/safe-vision/actions/runs/51968946428)
5/5 SUCCESS doğrulandı. Synthetic M1-WP03 technical subset ACCEPTED/MERGED;
whole WP03 PARTIAL, training_ready=false, gerçek hak/etik/advisor/Drive/veri gate'leri
açık. Eski draft/review-pending living-document kayıtları bu üst kayıtla supersede
edilir; M1 tarihsel rapor/source/artifact'leri değiştirilmez. Diğer worktree'lere
işlem yapılmaz.
