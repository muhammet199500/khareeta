#!/usr/bin/env python3
"""ينشئ نسخة احتياطية كاملة قابلة للاستعادة، ويكتب بيان محتوياتها بالبصمات الكاملة (SHA-256).

لا يرفع شيئًا إلى أي مكان؛ ينتج أرشيفًا محليًا فقط. ولا يلمس أي سر أو مفتاح.
الاستعمال:
  python3 -I make_backup.py --repo /path/khareeta --out /path/backups \
      [--extra اسم=مسار ...]   # ملفات أو مجلدات إضافية (مثل ar.csv و tr.csv وحزمة القياس)
"""
import argparse, hashlib, json, os, platform, shutil, subprocess, sys, tarfile, datetime


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def tool_versions():
    v = {"python": platform.python_version(), "platform": platform.platform()}
    for name, cmd in (("git", ["git", "--version"]), ("node", ["node", "--version"]), ("tar", ["tar", "--version"])):
        try:
            v[name] = run(cmd).splitlines()[0]
        except Exception:
            v[name] = "غير متوفر"
    return v


def walk_files(root):
    for d, _, fs in os.walk(root):
        for f in sorted(fs):
            yield os.path.join(d, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--extra", action="append", default=[], help="اسم=مسار")
    ap.add_argument("--label", default=datetime.date.today().isoformat())
    a = ap.parse_args()
    a.repo, a.out = os.path.abspath(a.repo), os.path.abspath(a.out)

    name = "tevhidim-backup-" + a.label
    stage = os.path.join(a.out, name)
    if os.path.exists(stage):
        sys.exit("المجلد موجود مسبقًا، لن أكتب فوقه: " + stage)
    os.makedirs(stage)

    # 1) حزمة git كاملة بكل الفروع والوسوم
    bundle = os.path.join(stage, "repo.bundle")
    run(["git", "-C", a.repo, "bundle", "create", bundle, "--all"])
    run(["git", "bundle", "verify", bundle], cwd=a.repo)
    head = run(["git", "-C", a.repo, "rev-parse", "HEAD"])
    branches = run(["git", "-C", a.repo, "for-each-ref", "--format=%(refname:short) %(objectname)", "refs/heads", "refs/remotes"]).splitlines()
    count = run(["git", "-C", a.repo, "rev-list", "--all", "--count"])

    # 2) ملفات إضافية
    extras = {}
    for e in a.extra:
        k, _, p = e.partition("=")
        if not k or not p or not os.path.exists(p):
            sys.exit("--extra غير صالح: " + e)
        dst = os.path.join(stage, "extra", k)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.isdir(p):
            shutil.copytree(p, dst, ignore=shutil.ignore_patterns("node_modules", "__pycache__", ".git"))
        else:
            shutil.copy2(p, dst)
        extras[k] = os.path.abspath(p)

    # 3) تعليمات الاستعادة داخل النسخة نفسها
    here = os.path.dirname(os.path.abspath(__file__))
    for f in ("RESTORE.md", "restore_drill.py"):
        s = os.path.join(here, f)
        if os.path.exists(s):
            shutil.copy2(s, stage)

    # 4) البيان: كل ملف وبصمته الكاملة
    files = {os.path.relpath(p, stage): {"sha256": sha256(p), "bytes": os.path.getsize(p)} for p in walk_files(stage)}
    manifest = {
        "label": a.label,
        "created": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repo_head": head,
        "commits_all_refs": int(count),
        "refs": branches,
        "tools": tool_versions(),
        "extras_origin": extras,
        "files": files,
        "note": "لا يحوي هذا الأرشيف أي كلمة سر أو مفتاح؛ الأسرار تُحفظ منفصلة ومشفّرة.",
    }
    with open(os.path.join(stage, "MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1, sort_keys=True)

    # 5) أرشفة (tar.gz) ثم بصمة الأرشيف في ملف مستقل
    arc = os.path.join(a.out, name + ".tar.gz")
    with tarfile.open(arc, "w:gz") as t:
        t.add(stage, arcname=name)
    digest = sha256(arc)
    with open(arc + ".sha256", "w") as f:
        f.write(digest + "  " + os.path.basename(arc) + "\n")
    shutil.rmtree(stage)
    print(json.dumps({"archive": arc, "sha256": digest, "bytes": os.path.getsize(arc), "repo_head": head, "files": len(files)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
