# -*- coding: utf-8 -*-
"""يبني الموقع في مجلد مؤقت كما يُنشر (المولَّد من المصدر، ومعه الفيديوهات المرفوعة باليد في docs/media):
من هذا المجلد، أو كما كان في نسخة سابقة محفوظة في git. تستعمله اختبارات المقارنة بين نسختين."""
import os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def build(out, src=ROOT):
    r = subprocess.run([sys.executable, 'src/build.py', os.path.abspath(out)], cwd=src, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout + r.stderr)
    media = os.path.join(src, 'docs', 'media')
    for dp, _, fs in os.walk(media):
        for f in fs:
            to = os.path.join(out, 'media', os.path.relpath(os.path.join(dp, f), media))
            if not os.path.exists(to): os.makedirs(os.path.dirname(to), exist_ok=True); shutil.copy(os.path.join(dp, f), to)
    return out


def build_ref(ref, out):
    """النسخة ref، أو None إن لم تكن في هذا المستودع (نسخة ضحلة منه مثلًا)"""
    if subprocess.run(['git', '-C', ROOT, 'cat-file', '-e', ref + '^{commit}'], capture_output=True).returncode: return None
    with tempfile.TemporaryDirectory() as src:
        subprocess.run(f'git -C "{ROOT}" archive {ref} | tar -x -C "{src}"', shell=True, check=True)
        return build(out, src)
