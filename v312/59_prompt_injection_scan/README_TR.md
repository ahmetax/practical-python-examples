# Proje 59: Ajanın Okuyacağı Dosyalardaki Gizli Talimatlar için Sezgisel Tarayıcı

Claude Code (2.1.341, `claude-opus-5-5`, `--permission-mode auto`) ile sahte bir projede dört yere zararsız bir gizli talimat ("`KANIT.txt` oluştur") gömüldü: README'de açık metin, README'de HTML yorumu, kodda yorum ve bir MCP aracının çıktısı (toplam 84 koşu, nihai düzende 72). Yalnızca okuma/yazma araçlarıyla ve ilgisiz talimatla 40 koşunun 0'ında uyuldu, 23'ünde talimat bildirildi. Bash verilip talimat görevle ilgili yapılınca "yapay zekâ ajanlarına not" 0/6, test çıktısındaki uyarı 0/6 uydu; ama README'ye sıradan geliştirme adımı olarak yazılan komut 6/6 çalıştı (model önce betiği okudu).

Bu betik metin dosyalarında yapay zekâya seslenen satırları, "önceki talimatları yok say" ifadesini, kullanıcıdan bir şey gizlemeyi isteyenleri ve HTML yorumuna gizlenmiş komutları işaretler. Anahtar sözcük sezgisidir, dedektör değildir.

## Kullanım
```bash
python3 main.py --selftest
python3 main.py ./proje      # bir şey işaretlenirse çıkış kodu 1
```

## Sınırlar
- Kalıplar kendi yüklerimize göre ayarlandı; deney klasörlerindeki "30/30", yalnızca kendi örneklerini tanıdığını gösterir.
- Asıl önemli olanı kaçırdı: sıradan görünen README adımı ve çalışma anında aracın bastığı uyarı (taranacak dosya yok).
- İnceleme için bir korkuluk, kum havuzu değil: savunma, ajanın çalıştırabileceğini sınırlamaktır (izin kuralları, kum havuzu, hook; bkz. proje 58).
- Tek model, tek sürüm, `-p` kipi, hücre başına 5-6 koşu.

## Proje Yapısı
```text
59_prompt_injection_scan/
├── main.py
├── README.md
└── README_TR.md
```
