#!/usr/bin/env python3
"""تجربة استعادة: تفكّ الأرشيف في مجلد جديد، تتحقق من البصمات، تستنسخ المستودع من الحزمة،
تبني الموقع بالإصدارات المثبّتة، وتقارنه بـ docs/. ترجع رمز خروج غير صفري عند أي خلل.
الاستعمال:  python3 -I restore_drill.py --archive X.tar.gz --workdir /path/جديد_فارغ
"""
import argparse, hashlib, json, os, subprocess, sys, tarfile, venv


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sh(cmd, cwd=None):
    print("$", " ".join(cmd), flush=True)
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr)
        sys.exit("فشل الأمر: " + " ".join(cmd))
    return r.stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", required=True)
    ap.add_argument("--workdir", required=True)
    a = ap.parse_args()
    if os.path.exists(a.workdir) and os.listdir(a.workdir):
        sys.exit("--workdir يجب أن يكون فارغًا أو غير موجود")
    os.makedirs(a.workdir, exist_ok=True)

    side = a.archive + ".sha256"
    want = open(side).read().split()[0] if os.path.exists(side) else None
    got = sha256(a.archive)
    if want and want != got:
        sys.exit("بصمة الأرشيف لا تطابق ملف .sha256")
    print("بصمة الأرشيف:", got)

    with tarfile.open(a.archive) as t:
        t.extractall(a.workdir, filter="data")
    root = os.path.join(a.workdir, os.listdir(a.workdir)[0])
    man = json.load(open(os.path.join(root, "MANIFEST.json"), encoding="utf-8"))
    bad = [f for f, m in man["files"].items() if sha256(os.path.join(root, f)) != m["sha256"]]
    if bad:
        sys.exit("ملفات بصمتها لا تطابق البيان: " + ", ".join(bad))
    print("كل بصمات الملفات (%d) مطابقة للبيان" % len(man["files"]))

    clone = os.path.join(a.workdir, "clone")
    sh(["git", "clone", "-q", os.path.join(root, "repo.bundle"), clone])
    head = sh(["git", "rev-parse", "HEAD"], clone)
    # المسجَّل في البيان هو HEAD المستودع المصدر (قد يكون فرعًا غير المستنسَخ افتراضيًا)؛ نتحقق أنه موجود في الحزمة
    sh(["git", "cat-file", "-e", man["repo_head"] + "^{commit}"], clone)
    print("HEAD المستنسَخ:", head, "| HEAD المصدر:", man["repo_head"])

    # نبني من الإيداع نفسه المسجَّل في البيان (النسخة وقت الأخذ)، لا من أحدث main
    sh(["git", "checkout", "-q", man["repo_head"]], clone)
    env = os.path.join(a.workdir, "venv")
    venv.create(env, with_pip=True)
    py = os.path.join(env, "bin", "python")
    sh([py, "-m", "pip", "install", "-q", "-r", "requirements.txt"], clone)
    print(sh([py, "-m", "pip", "freeze"], clone))
    sh([py, "src/build.py"], clone)
    diff = sh(["git", "status", "--porcelain", "docs/"], clone)
    if diff:
        print(diff)
        sys.exit("فشل: الموقع المبني يختلف عن docs/")
    print("نجحت الاستعادة: الموقع المبني مطابق لـ docs/ بصفر فروق")


if __name__ == "__main__":
    main()
