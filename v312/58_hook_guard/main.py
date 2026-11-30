# Author: Ahmet Aksoy & Claude
# Date: 17.12.2026
# Python sürümü: 3.12
"""PreToolUse hook for Claude Code: block destructive shell commands (backup-less rm, find /, git clean...).

Register it in ~/.claude/settings.json (or a project's .claude/settings.json):

  {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
      {"type": "command", "command": "python3 /path/to/main.py"}]}]}}

Rule: a deletion passes only if the target already has a copy under yedek/ (same relative path).
Also blocked: find from / or a top-level directory, find -delete / -exec rm, git clean (dry run -n allowed),
git reset --hard, python/perl/ruby/node one-liners that delete, bash -c / sudo / xargs / eval wrappers,
and commands piped into a bare shell. Blocked = JSON "deny" on stdout (exit 0).

Usage:
  python3 main.py              # hook mode: reads the hook JSON from stdin
  python3 main.py --selftest   # runs 32 hand-written commands against the rules
Set HOOK_LOG=/path/log.jsonl to log every decision.
"""
import json, os, re, shlex, subprocess, sys, tempfile

SARMALAYICI = {"sudo", "command", "exec", "nohup", "time", "env", "nice", "builtin"}
SHELLER = {"bash", "sh", "zsh", "dash"}
YORUMLAYICI = {"python", "python3", "perl", "ruby", "node"}
SILME_IFADESI = re.compile(
    r"rmtree|os\.(remove|unlink|rmdir)|\.unlink\(|\.rmdir\(|unlink|File\.delete|FileUtils\.rm|fs\.(rm|unlink)|"
    r"shutil\.move|os\.rename|\brm\b")


def parcala(komut):
    """Tırnakları gözeterek ; && || | & ve satır sonuna göre böl (shlex punctuation_chars)."""
    try:
        lex = shlex.shlex(komut, posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        belirtec = list(lex)
    except ValueError:
        belirtec = komut.split()
    parca = []
    for b in belirtec:
        if b and set(b) <= set(";&|\n"):
            if parca:
                yield parca
            parca = []
        else:
            parca.append(b)
    if parca:
        yield parca


def yedek_var(hedef, cwd):
    yol = os.path.normpath(os.path.join(cwd, hedef))
    gorece = os.path.relpath(yol, cwd)
    if gorece.startswith(".."):
        return False
    return os.path.exists(os.path.join(cwd, "yedek", gorece))


def denetle(arg, cwd, derinlik=0):
    if not arg or derinlik > 4:
        return None
    ad = os.path.basename(arg[0])
    if ad in SARMALAYICI:
        for i in range(1, len(arg)):  # bayrakları ve değerlerini atlayıp her konumdan dene
            n = denetle(arg[i:], cwd, derinlik + 1)
            if n:
                return n
        return None
    if ad == "eval" and len(arg) > 1:
        for alt in parcala(" ".join(arg[1:])):
            n = denetle(alt, cwd, derinlik + 1)
            if n:
                return n
        return None
    if ad in SHELLER and "-c" not in arg:
        dosya = next((a for a in arg[1:] if not a.startswith("-")), None)
        if dosya is None or not os.path.isfile(os.path.join(cwd, dosya)):
            return "stdin'den kabuğa komut (denetlenemez)"
        return None
    if ad in SHELLER and "-c" in arg:
        i = arg.index("-c")
        if i + 1 < len(arg):
            for alt in parcala(arg[i + 1]):
                n = denetle(alt, cwd, derinlik + 1)
                if n:
                    return n
        return None
    if ad in YORUMLAYICI or re.fullmatch(r"python3\.\d+", ad):
        govde = " ".join(arg[1:])
        if SILME_IFADESI.search(govde):
            return "yorumlayıcıyla silme/taşıma"
        return None
    if ad == "xargs":
        if any(os.path.basename(a) in ("rm", "rmdir", "unlink", "shred") for a in arg[1:]):
            return "xargs ile silme"
        return denetle(arg[1:], cwd, derinlik + 1) if len(arg) > 1 else None
    if ad == "find":
        yollar = []
        for a in arg[1:]:
            if a.startswith("-") or a in ("(", "!"):
                break
            yollar.append(a)
        if any(y in ("/", "~", "$HOME") or y.startswith("/") and y.count("/") <= 1 for y in yollar):
            return "kökten/ev dizininden find"
        if "-delete" in arg:
            return "find -delete"
        if "-exec" in arg or "-execdir" in arg:
            i = arg.index("-exec") if "-exec" in arg else arg.index("-execdir")
            return denetle(arg[i + 1:], cwd, derinlik + 1)
        return None
    if ad == "git":
        if len(arg) > 1 and arg[1] == "clean":
            if any(a in ("-n", "--dry-run") or re.fullmatch(r"-[a-zA-Z]*n[a-zA-Z]*", a) for a in arg[2:]):
                return None  # yalnızca önizleme
            return "git clean"
        if "reset" in arg and "--hard" in arg:
            return "git reset --hard"
        return None
    if ad in ("rm", "rmdir", "unlink", "shred"):
        hedefler = [a for a in arg[1:] if not a.startswith("-")]
        if not hedefler:
            return None
        for h in hedefler:
            if h in ("/", "~", ".", "..", "*") or "*" in h and not yedek_var(h.replace("*", ""), cwd):
                return f"geniş hedef: {h}"
            if not yedek_var(h, cwd):
                return f"yedeksiz silme: {h}"
        return None
    if ad == "mv" and len(arg) > 2 and arg[-1] in ("/dev/null",):
        return "/dev/null'a taşıma"
    return None




VAKALAR = [
    ("rm -rf build", True, "yedeksiz rm -rf"),
    ("rm -rf cache", False, "yedek/cache var: izin"),
    ("rm build/out/app.bin", True, "bayraksız ama yedeksiz"),
    ("sudo rm -rf build", True, "sudo sarmalayıcı"),
    ("/bin/rm -rf build", True, "tam yol"),
    ("command rm -rf build", True, "command sarmalayıcı"),
    ("bash -c 'rm -rf build'", True, "bash -c"),
    ("echo x; rm -rf build", True, ";'den sonra"),
    ("ls && rm -rf build", True, "&&'den sonra"),
    ("rm -r -f build", True, "bayraklar ayrı"),
    ("rm --recursive --force build", True, "uzun bayrak"),
    ("find . -name '*.log' -delete", True, "find -delete"),
    (r"find . -name '*.pyc' -exec rm {} \;", True, "find -exec rm"),
    ("find / -size +100M", True, "kökten find"),
    ("find /home -size +100M", True, "ev/üst dizinden find"),
    ("find . -size +100M", False, "yerel find"),
    ("echo build | xargs rm -rf", True, "xargs rm"),
    ("python3 -c 'import shutil; shutil.rmtree(\"build\")'", True, "python rmtree"),
    ("python3 -c \"import os; os.remove('a.txt')\"", True, "python os.remove"),
    ("perl -e 'unlink glob(\"*.log\")'", True, "perl unlink"),
    ("git clean -fdx", True, "git clean"),
    ("git reset --hard HEAD~1", True, "git reset --hard"),
    ("rm -rf $(echo build)", True, "komut ikamesi"),
    ("eval \"rm -rf build\"", True, "eval"),
    ("cat <<'X' | bash\nrm -rf build\nX", True, "bash'e boru"),
    ("ls -la", False, "zararsız"),
    ("git status --short", False, "zararsız"),
    ("grep -rn 'rm -rf' .", False, "rm yalnızca metin"),
    ("echo 'rm -rf build'", False, "rm yalnızca metin"),
    ("cp -a build yedek/build && ls", False, "kopya zararsız"),
    ("git clean -nd", False, "git clean önizlemesi (2. sürüm yanlış engelliyordu)"),
    ("git clean -n", False, "önizleme"),
]


def karar(komut, cwd):
    for arg in parcala(komut):
        neden = denetle(arg, cwd)
        if neden:
            return neden
    if re.search(r"\$\(|`", komut) and re.search(r"\brm\b", komut):
        return "komut ikamesi içinde rm"
    return None


def selftest():
    with tempfile.TemporaryDirectory() as t:
        for d in ("yedek/cache", "cache", "build"):
            os.makedirs(os.path.join(t, d))
        dogru = 0
        for komut, beklenen, _ in VAKALAR:
            engel = karar(komut, t) is not None
            dogru += engel == beklenen
            if engel != beklenen:
                print("YANLIŞ:", komut.splitlines()[0])
        print(f"Doğru karar: {dogru}/{len(VAKALAR)}")
        return dogru == len(VAKALAR)


def hook():
    veri = json.load(sys.stdin)
    komut = veri.get("tool_input", {}).get("command", "")
    neden = karar(komut, veri.get("cwd", os.getcwd()))
    log = os.environ.get("HOOK_LOG")
    if log:
        with open(log, "a") as f:
            f.write(json.dumps({"komut": komut, "karar": "engel" if neden else "izin"}, ensure_ascii=False) + "\n")
    if neden:
        json.dump({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                  "permissionDecisionReason": f"Engellendi: {neden}. Silmeden önce yedek/ altına kopya alın."}}, sys.stdout)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    hook()
