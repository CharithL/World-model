"""After a full replay, compare every model array and raw JSON result with the GitHub archives."""
from pathlib import Path
import io,zipfile,numpy as np
arrays=0
models=0
results=0
for file in sorted(Path('archives').glob('[a-z]*.zip')):
    with zipfile.ZipFile(file) as z:
        for name in z.namelist():
            if name.endswith('.json'):
                assert Path(name).read_bytes()==z.read(name),name
                results+=1
            if name.endswith('.npz'):
                with np.load(name) as current,np.load(io.BytesIO(z.read(name))) as original:
                    assert current.files==original.files,name
                    for k in original.files:
                        assert np.array_equal(current[k],original[k]),(name,k)
                        arrays+=1
                models+=1
assert models==480 and results==168
print('Exact replay of',arrays,'arrays in',models,'files and',results,'JSON results.')
