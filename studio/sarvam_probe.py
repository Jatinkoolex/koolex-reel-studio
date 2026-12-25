import json, os, sys, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__)); import tts
out = []
for i, k in enumerate(tts.keys()):
    for model, spk in (('bulbul:v4-flash', 'xx'), ('bulbul:v4-flash', 'ishita'), ('bulbul:v3', 'ishita')):
        body = {'text': 'नमस्ते', 'target_language_code': 'hi-IN', 'speaker': spk, 'model': model}
        try:
            r = urllib.request.urlopen(urllib.request.Request(tts.URL, data=json.dumps(body).encode(), method='POST',
                headers={'api-subscription-key': k, 'Content-Type': 'application/json'}), timeout=60)
            out.append(f'key{i+1} {model} {spk}: OK')
        except urllib.error.HTTPError as e:
            out.append(f'key{i+1} {model} {spk}: {e.code} {e.read().decode()[:1500]}')
open('/tmp/probe.txt', 'w').write('\n'.join(out))
