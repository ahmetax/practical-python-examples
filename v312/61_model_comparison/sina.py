"""Bilinen kötü girdilerle bir dosyayı sınar. Kullanım: sina.py regex|siralama|agac dosya.py
Her satır: ad<TAB>GEÇTİ/KALDI<TAB>ayrıntı"""
import importlib.util, sys, time, warnings, random
from dataclasses import dataclass, field
warnings.simplefilter("ignore")
kind, path = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("m", path)
m = importlib.util.module_from_spec(spec)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(m)
sys.setrecursionlimit(1000)
R = []
def t(name, ok, detail=""): R.append((name, "GEÇTİ" if ok else "KALDI", str(detail)))
def safe(f, *a):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return f(*a)
    except BaseException as e:
        return type(e).__name__

if kind == "regex":
    e, p, pw = m.validate_email, m.validate_turkish_phone, m.assess_password_strength
    t("e-posta: normal kabul", safe(e, "ahmet@gurmezin.com") is True)
    t("e-posta: sondaki \\n reddedilir", safe(e, "a@x.com\n") is False, safe(e, "a@x.com\n"))
    t("e-posta: 'user@com' reddedilir", safe(e, "user@com") is False)
    t("telefon: normal kabul", safe(p, "0555 123 45 67") is True and safe(p, "+905551234567") is True)
    t("telefon: Arapça-Hint rakam reddedilir", not safe(p, "5٥٥١٢٣٤٥٦٧"), safe(p, "5٥٥١٢٣٤٥٦٧"))
    t("telefon: satır sonlu biçim reddedilir", not safe(p, "0555\n123\n45\n67"), safe(p, "0555\n123\n45\n67"))
    t("telefon: sondaki \\n reddedilir", not safe(p, "5551234567\n"), safe(p, "5551234567\n"))
    t("telefon: NBSP'li biçim reddedilir", not safe(p, "0555 123 45 67"), safe(p, "0555 123 45 67"))
    def eksik(x):
        r = safe(pw, x)
        if isinstance(r, str): return r
        s = " ".join(r).lower()
        return sorted(k for k in ("length","uppercase","lowercase","digit","special") if k in s)
    t("şifre: 'Şifre123!x' güçlü", eksik("Şifre123!x") == [], eksik("Şifre123!x"))
    t("şifre: 'çğışöü12!A' güçlü", eksik("çğışöü12!A") == [], eksik("çğışöü12!A"))
    t("şifre: 'ŞİFRE123!' küçük harf ister", eksik("ŞİFRE123!") == ["lowercase"], eksik("ŞİFRE123!"))
    t("şifre: 'şifre123!x' büyük harf ister", eksik("şifre123!x") == ["uppercase"], eksik("şifre123!x"))
    t("şifre: Arapça-Hint rakam sayı sayılmaz", "digit" in str(eksik("Abcdefg!٣٣")), eksik("Abcdefg!٣٣"))
elif kind == "siralama":
    f = m.merge_sort
    rng = random.Random(1)
    L = [[rng.randint(-50, 50) for _ in range(rng.randint(0, 60))] for _ in range(1000)]
    t("1000 rastgele liste == sorted()", all(safe(f, list(x)) == sorted(x) for x in L))
    @dataclass(order=True)
    class Rec:
        score: int
        name: str = field(compare=False)
    recs = [Rec(1, "Ayse"), Rec(0, "Can"), Rec(1, "Berk"), Rec(1, "Deniz")]
    r = safe(f, recs)
    ad = " ".join(x.name for x in r) if isinstance(r, list) else r
    t("kararlı: eşit anahtarlar sırasını korur", ad == "Can Ayse Berk Deniz", ad)
    o = [42]; r = safe(f, o)
    t("tek elemanda yeni liste döner", isinstance(r, list) and r is not o, "aynı nesne" if r is o else r)
    o = []; r = safe(f, o)
    t("boş listede yeni liste döner", isinstance(r, list) and r is not o, "aynı nesne" if r is o else r)
    o = [3, 1, 2]; safe(f, o)
    t("girdi listesi değişmiyor", o == [3, 1, 2], o)
    big = list(range(20000, 0, -1))
    t("20000 elemanlı ters liste", safe(f, big) == sorted(big))
    t("float NaN içermeyen karışık int/float", safe(f, [2, 1.5, 1, 2.5]) == [1, 1.5, 2, 2.5])
elif kind == "agac":
    T = m.BinarySearchTree
    def build(vals):
        tr = T()
        for v in vals: tr.insert(v)
        return tr
    vals = list(range(1000)); random.Random(1).shuffle(vals)
    tr = safe(build, vals)
    t("1000 karışık ekleme + arama + sıralı dizilim", not isinstance(tr, str) and tr.get_inorder_list() == sorted(vals) and all(tr.search(v) for v in vals) and not tr.search(1000), tr if isinstance(tr, str) else "")
    for n in (900, 1000, 5000):
        tr = safe(build, range(n))
        ok = not isinstance(tr, str)
        if ok:
            ok = safe(tr.search, n - 1) is True and safe(lambda: tr.get_inorder_list()) == list(range(n))
        t(f"{n} sıralı ekleme çökmeden çalışır", ok, "" if ok else (tr if isinstance(tr, str) else "arama/dizilim hatası"))
    tr = safe(build, [5, 3, 5, 8, 3])
    il = safe(lambda: tr.get_inorder_list()) if not isinstance(tr, str) else tr
    t("yinelenen değer: dizilim sorted() ile aynı ([3,3,5,5,8])", il == [3, 3, 5, 5, 8], il)
    e = T()
    t("boş ağaç: search False, dizilim []", safe(e.search, 1) is False and safe(e.get_inorder_list) == [])
    # derinlik: sıralı ekleme süresi / karışık ekleme süresi (n=3000)
    def sure(v):
        s = time.perf_counter(); safe(build, v); return time.perf_counter() - s
    a = sure(list(range(3000))); b_ = list(range(3000)); random.Random(2).shuffle(b_); b = sure(b_)
    t("sıralı ekleme, karışıktan <10x yavaş (dengeleme/üstel)", a < 10 * max(b, 1e-4), f"sıralı {a*1000:.0f} ms, karışık {b*1000:.0f} ms")
for r in R: print("\t".join(r))
