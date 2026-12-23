"""Retry Drive uploads for reels listed in state/auto_reels.json 'pending' (copies kept on the media branch)."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drive_upload
P = 'state/auto_reels.json'
d = json.load(open(P))
todo = d.get('pending', [])
if not todo:
    sys.exit(0)
subprocess.run(['git', 'clone', '-q', '--filter=blob:none', '--depth', '1', '--single-branch', '--branch', 'media', sys.argv[1], '/tmp/pend'], check=True)
left = []
for f in todo:
    src = '/tmp/pend/creators/' + f
    try:
        ok = os.path.exists(src) and drive_upload.upload(src)
    except Exception as e:
        print('retry failed', f, e); ok = False
    if not ok:
        left.append(f)
d['pending'] = left
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
if left != todo:
    subprocess.run('git add state/auto_reels.json && git commit -qm "drive retries" && (git pull -q --rebase origin main; git push -q origin HEAD:main)', shell=True)
