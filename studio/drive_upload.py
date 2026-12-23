"""Upload one mp4 to the Drive buffer folder via the Apps Script web app (secret DRIVE_UPLOAD_URL)."""
import json, os, sys, urllib.request

def upload(path):
    url = os.environ['DRIVE_UPLOAD_URL'].strip()
    name = os.path.basename(path)
    req = urllib.request.Request(url, data=json.dumps({'name': name}).encode(), headers={'Content-Type': 'application/json'})
    txt = urllib.request.urlopen(req, timeout=120).read().decode('utf-8', 'replace')   # follows Google's redirect
    try:
        d = json.loads(txt)
    except Exception:
        print('drive uploader did not answer with JSON:', ' '.join(txt.split())[:600], flush=True)
        return False
    if d.get('exists'):
        print('already in Drive:', name); return True
    if not d.get('session'):
        print('drive uploader said:', d); return False
    data = open(path, 'rb').read()
    r = urllib.request.urlopen(urllib.request.Request(d['session'], data=data, method='PUT',
                               headers={'Content-Type': 'video/mp4', 'Content-Length': str(len(data))}), timeout=600)
    print('uploaded to Drive:', name, r.status, flush=True)
    return True

if __name__ == '__main__':
    sys.exit(0 if upload(sys.argv[1]) else 1)
