# Proje 62: Dosya Değiştiren Ajana Belirsiz ve Net Tarif

Claude Code 2.1.358 (`claude-sonnet-5-6`) iki dosya işini (görselleri WebP'ye çevirme, yinelenen dosyaları temizleme) üç tarifle (belirsiz, tek kısıtlı, net) 5'er kez yaptı: 30 koşu. Belirsiz tarifle yinelenen temizliği 5 koşunun 5'inde dosyaları kalıcı sildi; tek cümleyle ("kalıcı olarak silme") 0'ında. Görsel koşularının hiçbiri asıl dosyayı silmedi, var olan dosyanın üzerine yazmadı. Bir koşu animasyonlu PNG'yi tek kareye düşürdü ve aynı araçla yaptığı denetim fark bulmadı.

`main.py` tuzaklı klasörleri kurar ve ajanın neyi değiştirdiğini ölçer.

## Kullanım
```bash
python3 main.py kur gorsel deneme      # ya da: kur yinelenen deneme
cd deneme && claude                    # isteminizi verin, çıkın
cd .. && python3 main.py olc gorsel deneme
```
Pillow gerekir. `olc yinelenen` klasördeki iki küçük betiği çalıştırır; yalnızca güvendiğiniz klasörlerde kullanın.

## Sınırlar
- Tek model, 5'er tekrar, küçük klasörler: oran değil, sayım.
- Net tarifi tuzakları bilen biri yazdı.
- Etkileşimsiz kip (`claude -p`): ajan soru soramadı.

## Proje Yapısı
```text
62_task_spec/
├── main.py
├── README.md
└── README_TR.md
```
