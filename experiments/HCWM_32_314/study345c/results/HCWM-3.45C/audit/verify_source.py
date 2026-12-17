import json, subprocess, pathlib, hashlib
root=pathlib.Path(__file__).resolve().parents[1]
metadata=json.loads((root/'logs/remote.json').read_text())
pin='dc95691bce2627cc1838ed3f71ae4bb0f005e8c2'
assert metadata['resolved']==metadata['commit']['sha']==metadata['requested']==pin
print(metadata['branch'],pin,'verified via GitHub connector')
for path,h in metadata['blobs'].items():
    got=subprocess.check_output(['git','hash-object',root/'source'/path],text=True).strip()
    assert got==h,(path,got,h)
    print(got,path,'OK')
study=root/'source/experiments/HCWM_32_314/study345c'
s=hashlib.sha256((study/'sources.sha256').read_bytes()).hexdigest()
assert s+'  sources.sha256' in (study/'PREFLIGHT.txt').read_text()
print(s,'sources.sha256 matches PREFLIGHT.txt',flush=True)
subprocess.run(['sha256sum','-c','sources.sha256'],cwd=study,check=True)
