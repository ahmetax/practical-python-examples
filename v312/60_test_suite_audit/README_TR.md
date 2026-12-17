# Proje 60: Bir Test Takımını Denetlemek — Kapsam, Mutasyon Puanı ve "Bilinen Hata" Denetimi

Claude (Claude Code 2.1.351, `claude-opus-5-5`) 30 kez, her biri bilinen bir hata içeren üç eski proje (31 sıralama, 32 ikili arama ağacı, 38 regex doğrulayıcı) için pytest testi yazdı. 30 takımın hepsinde dal kapsamı %100, mutmut puanı ortalama %97,9 çıktı; ama bilinen hatayı yakalayan 0/30, hatalı davranışı doğru diye sabitleyen 4 takım oldu. Mutasyon testi mevcut koddan sapmayı ölçer; kodda olmayan şeyi (eksik kopya, eksik sınır) göremez.

Bu betik tek bir test takımını denetler: testleri orijinal kodda ve yalnızca bilinen hatası düzeltilmiş kopyada çalıştırır, dal kapsamını ve mutmut puanını bildirir.

## Kullanım
`pytest`, `pytest-cov` ve `mutmut` 3.x PATH'te olmalı.
```bash
python3 main.py <proje_dizini> <duzeltilmis_main.py>
```
`proje_dizini` hatalı `main.py` ve `tests/` içerir. Çıktı JSON'dur: `catches_known_bug` (düzeltilmişte geçip orijinalde kalıyor) ve `pins_buggy_behaviour` (düzeltilmişte kalıp orijinalde geçiyor).

## Sınırlar
- Tek model, tek sürüm, `-p` kipi, hücre başına 5 koşu.
- Düzeltilmiş sürümler elle yazıldı; "hatayı yakaladı" = düzeltilmişte tam geçip orijinalde kalmak.
- 38'in ilk düzeltilmiş sürümü fazla genişti (`\s` yerine `[ ]`) ve bir takımı yanlış sınıflandırdı; düzeltildi ve yeniden ölçüldü.

## Proje Yapısı
```text
60_test_suite_audit/
├── main.py
├── README.md
└── README_TR.md
```
