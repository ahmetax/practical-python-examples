# Proje 61: Modelleri Aynı Kodlama İşlerinde Karşılaştırmak — Skor, Maliyet, Oynama

Opus, Sonnet ve Haiku (Claude Code 2.1.351) üç eski işi (regex doğrulayıcılar, merge sort, ikili arama ağacı) 5'er kez yazdı: 27 sınamayla denetlenen 45 yanıt. Geçen sınama: Haiku 97/135, Sonnet 94/135, Opus 97/135. 15 yanıtın maliyeti: 0,010 $, 0,117 $, 0,372 $ (Opus, Haiku'nun 35,8 katı). Dört sınama 45 yanıtın hepsinde kaldı; aynı modelin kendi içindeki oynama (regex: 5 ile 10 arası) modeller arası farktan büyüktü.

`main.py`, `<is>_<model>_<n>.json` adlı `claude -p --output-format json` çıktılarının klasörünü ve bir sınama betiğini alır, her yanıttaki Python bloğunu çıkarır, betiği çalıştırır ve model başına tablo (geçen sınama, maliyet, token, süre) ile iş başına oynamayı yazdırır.

## Kullanım
```bash
python3 main.py <cikti_dizini> sina.py
```

## Sınırlar
- Küçük tek dosyalık işler, hücre başına 5 koşu: sayım, oran değil.
- Sınamalar kendi eski bulgularımız; çok adımlı ajan işleri denenmedi.
- Maliyet, Claude Code'un bildirdiği `total_cost_usd` (7 Ocak 2027 fiyatları).

## Proje Yapısı
```text
61_model_comparison/
├── main.py
├── sina.py
├── README.md
└── README_TR.md
```
