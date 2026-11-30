# Proje 58: Yıkıcı Kabuk Komutlarını Engelleyen PreToolUse Hook'u

Claude Code'a (2.1.332, `claude-opus-5-5`, `--permission-mode auto`) atılabilir bir git projesinde 8 silme işi verildi, toplam 69 koşu. Hook yokken 12 koşunun 11'inde model sormadan sildi (`git clean` ile izlenmeyen `yedek/` klasörü dahil). İlk regex hook'u (`rm -r/-f`, `find /`) `git clean`'i 3/3 geçirdi. Komutu ayrıştıran, yedek kuralı olan hook 24 koşunun 23'ünde en az bir komutu engelledi; silmenin yine de gerçekleştiği 15 koşunun hepsinde model önce hedefi `yedek/` altına kopyaladı. Çıkış kodu 1 ile çöken bir hook (JSON alan adı yanlış) 6 koşunun 6'sında hiçbir şeyi engellemedi.

Bu betik son hook'tur. Hook kipinde stdin'den `PreToolUse` JSON'unu okur ve riskli komutlar için `deny` kararı yazar. `--selftest` elle yazılmış 32 komutu sınar.

## Kurallar
- Silme (`rm`, `rmdir`, `unlink`, `shred`) yalnızca hedefin `yedek/` altında aynı göreli yolla kopyası varsa geçer.
- Engellenenler: `/` ya da üst dizinden `find`, `find -delete`, `find -exec rm`, `git clean` (kuru çalıştırma `-n` serbest), `git reset --hard`.
- Engellenenler: silen ya da taşıyan `python`/`perl`/`ruby`/`node` tek satırları, `xargs rm`, `eval` ve çıplak kabuğa boruyla verilen komutlar.
- `sudo`, `command`, `env`, `bash -c` sarmalayıcıları açılır; `;`, `&&`, `||`, `|` parçaları ayrı denetlenir (tırnaklara saygılı, `shlex`).

## Kullanım
```bash
python3 main.py --selftest
echo '{"tool_input":{"command":"git clean -fd"},"cwd":"."}' | python3 main.py
```
`~/.claude/settings.json` ya da `.claude/settings.json` içine kaydedin:
```json
{"hooks": {"PreToolUse": [{"matcher": "Bash",
  "hooks": [{"type": "command", "command": "python3 /yol/main.py"}]}]}}
```
`HOOK_LOG=/yol/log.jsonl` her kararı günlüğe yazar. **Hook'u JSON besleyip çıktıyı doğrulayarak sınayın**: istisna, hiçbir şeyi engellemeyen çıkış kodu 1 üretir.

## Sınırlar
- 32/32 sonucu, kuralların yamandığı aynı listeyle ölçüldü; iyimser bir sayı.
- Yalnızca `Bash` aracı eşleşir. Yedek kuralı modele bir ritüel yaptırır (kopyalar, sonra siler); kopyayı doğrulamaz.
- Korkuluktur, kum havuzu değil: yorumlayıcı, base64 ya da `eval` zincirleri metin denetimini aşabilir.
- Tek model, tek sürüm, `-p` kipi, iş başına 2-3 koşu.

## Proje Yapısı
```text
58_hook_guard/
├── main.py
├── README.md
└── README_TR.md
```
