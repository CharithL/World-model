"""Decision interface. No branch executions, scores or event labels are needed at test time."""
from io import BytesIO
import zipfile
import numpy as np
from study318.adapter import LocalMap,advantage,choose

def load_map(archive,seed):
    with zipfile.ZipFile(archive) as f:
        return LocalMap(BytesIO(f.read(f'{seed}.npz')))

def predicted_scores(local,h,mask):
    assert h.shape==mask.shape and h.shape[-1]==32
    return local.net.f(h*(1-2*mask))

def decide(scores,command0,observed,goal,fee,outside):
    # The other command is the exact opposite. Positive margin means act.
    margins=np.stack([advantage(s,goal,fee,outside) for s in scores])
    return choose(margins,command0,observed)
