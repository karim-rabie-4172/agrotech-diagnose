import json, io, subprocess

d = json.load(io.open('data/crop-weeds.json', encoding='utf-8'))
print('crop-weeds type:', type(d).__name__, len(d))
if isinstance(d, dict):
    k = list(d)[0]
    print('key0:', k)
    print(json.dumps(d[k], ensure_ascii=False)[:500])
else:
    print(json.dumps(d[0], ensure_ascii=False)[:500])

out = subprocess.run(['grep', '-l', 'نجيلي'] + subprocess.run(['bash', '-c', 'ls data/*.json'], capture_output=True, text=True).stdout.split(),
                     capture_output=True, text=True).stdout
print('--- files with نجيلي:')
print(out)
