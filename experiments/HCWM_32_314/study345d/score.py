"""Registered 3.45D analysis. A lineage is the sampling unit."""
import sys
import lzma
import hashlib
import os
from pathlib import Path
import pandas as pd
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/"study345c"))
import score as legacy

legacy.ALPHA = .05/28
test, require, save = legacy.test, legacy.require, legacy.save
cells = {0:"A", 5:"Cstar", 7:"T2", 8:"T3"}
methods = "L8 L9 swap pool fixed keep accepted L7 refit locked".split()
probes = ["clean", "omission", "intrusion", "misplaced"]
keys = ["id","cell","panel","source","method"]


def data(root):
    rows, histories, hashes = [], [], []
    for i in range(0, 1024, 64):
        for kind, dest, mult in [("", rows, 89), (".history", histories, 24)]:
            path = root/"records"/f"part{i:04}{kind}.csv.xz"
            raw = lzma.decompress(path.read_bytes())
            hashes.append(hashlib.sha256(raw).hexdigest()+"  "+path.stem)
            temp = root/"batches"/path.stem
            if temp.is_file():
                require(temp.read_bytes() == raw, "lossless copy")
            d = pd.read_csv(path, float_precision="round_trip")
            require(np.array_equal(d.id, np.repeat(np.arange(i,i+64),mult)), "lineage count")
            require(np.isfinite(d.select_dtypes(include="number")).all().all(), "numeric values")
            dest.append(d)
    (root/"raw.sha256").write_text("\n".join(hashes)+"\n")
    d, h = pd.concat(rows, ignore_index=True), pd.concat(histories, ignore_index=True)
    require(not d.duplicated(keys).any(), "duplicate policy")
    require(not h.duplicated(["id","episode","source"]).any(), "duplicate memory")
    require((h.cell==5+h.episode%2).all(), "practice cells")
    require(((h.source==0) | (h.source==1)).all() and h.episode.between(0,11).all(), "practice schedule")
    for a in ["add","drop"]:
        n, w, nw, ww = [h[s] for s in (a+"_n",a+"_win","w"+a+"_n","w"+a+"_win")]
        require(((w<=n)&(nw<=n)&(ww<=nw)&(ww<=w)&(w-ww<=n-nw)).all(), "win counts")
        require(np.allclose(np.log((w+2)/(n-w+2)).clip(-2,2),h[a+"_bias"],atol=1e-12,rtol=0), "prior")
    require(d.groupby(["id","cell","panel"])[["initial","target","altered","birth"]].nunique().eq(1).all().all(), "common initial state")
    d["edited"] = ((d.adds+d.drops)>0).astype(int)
    require((d.loc[d.method=="keep","drops"]==0).all(), "keep")
    locked = d[d.method=="locked"]
    require((locked.initial==locked.endmask).all() and not locked.edited.any(), "lock")
    require((d.loc[d.source==0,"redirects"]==0).all(), "intact routing")
    # stable ends at min(birth+128, death). endmask is recorded at death.
    # Only compare them when the two endpoints coincide or no edit ever occurred.
    require(((d.stable==0)|(d.birth>=0)).all(), "recovery before promotion")
    same_end=(d.panel!="natural")|(d.birth+128>=1072)|(d.edited==0)
    chk=d[(d.stable==1)&same_end]
    require((chk.target==chk.endmask).all(), "retention at common endpoint")
    require((d.stable<=d.behavior).all(), "action support")
    return d,h


def analyze(root):
    d,h = data(root)
    tables, results, brief, forks, learning = {}, [], [], [], []
    for q in [0,1]:
        y = h[h.source==q]
        f = y[y.episode==11]
        for a in ["add","drop"]:
            learning.append(dict(source=q,operation=a,stories=len(f),decided=y.decided.sum(),
                proposals=y.proposed.sum(),redirects=y.redirects.sum(),rated=f[a+"_n"].sum(),
                improved=f[a+"_win"].sum(),written=f["w"+a+"_n"].sum(),written_improved=f["w"+a+"_win"].sum(),
                no_data=(f[a+"_n"]==0).sum(),mean_bias=f[a+"_bias"].mean()))
    for (c,p,q,m),x in d.groupby(["cell","panel","source","method"]):
        x = x.set_index("id").sort_index()
        require(np.array_equal(x.index,np.arange(1024)), "missing lineage")
        tables[c,p,q,m]=x
        right = (x.altered==1)&(x.initial==x.target)
        wrong = (x.altered==1)&(x.initial!=x.target)
        brief.append(dict(cell=cells[c],panel=p,source=q,method=m,n=len(x),gain=x.gain.mean(),
            right=right.sum(),touched=x.edited[right].sum(),damaged=x.damaging_drop[right].sum(),
            wrong=wrong.sum(),sustained=x.stable[wrong].sum(),actions=x.behavior[wrong].sum(),
            total_edits=(x.adds+x.drops).sum(),adds=x.adds.sum(),drops=x.drops.sum(),
            edited=x.edited.sum(),decisions=x.decided.sum(),redirects=x.redirects.sum(),
            postgain_wrong=x.postgain[wrong].mean()))
    def get(c,m,q=0,p="natural"):
        return tables[c,p,q,m]
    def diff(c,m,q=0):
        return get(c,"L9",q).gain-get(c,m,q).gain
    def fork_effect(c,q,m):
        a,b,j = get(c,"L8",q),get(c,"L9",q),get(c,m,q)
        return ((b.first_write-j.first_write)*a.fork_delta).where(a.fork_n==32,0.)
    for c,p in [(k,"natural") for k in cells]+[(7,k) for k in probes]:
        for q in ([0,1] if p=="natural" and c else [0]):
            x=get(c,"L8",q,p)
            match=["first_t","first_k","first_add","first_ll","first_old","first_new","first_rows"]
            complete=x.fork_n==32
            for m in methods[:3 if q else 7]:
                z=get(c,m,q,p)
                require(x[match].equals(z[match]), "first proposals differ")
                expected=np.minimum(np.maximum((1072 if p=="natural" else 128)-x.first_t,0),32)
                require((x.fork_n==np.where(x.first_t>0,expected,0)).all(), "fork horizon")
                want=(z.first_rows>0)&(z.first_ll+z.first_prior>0)
                if m=="keep":
                    want &= z.first_add==1
                require((want==z.first_write).all(), "gate replay")
                f=h[(h.source==(1-q if m=="swap" else q)) & (h.episode==11)].set_index("id").sort_index()
                if m in ["L9","swap"]:
                    bias=np.where(z.first_t<0,0.,np.where(z.first_add,f.add_bias,f.drop_bias))
                    require(np.allclose(z.first_prior,bias,atol=1e-12,rtol=0), "wrong history")
                if m=="L8":
                    require(z.first_prior.eq(0).all(), "erasure")
                delta=(z.first_write-x.first_write)*x.fork_delta
                forks.append(dict(cell=cells[c],panel=p,source=q,method=m,complete=complete.sum(),
                    changed=((z.first_write!=x.first_write)&complete).sum(),writes=z.first_write[complete].sum(),
                    benefit_vs_L8=delta[complete].mean(),benefit_all=delta.where(complete,0.).mean()))
    a,b,l=get(7,"L8"),get(7,"L9"),get(7,"L7")
    right=(a.altered==1)&(a.initial==a.target)
    wrong=(a.altered==1)&(a.initial!=a.target)
    def gate(group,name,x,bar=0.,upper=False,binary=False):
        test(results,group,name,x,bar,upper,binary)
    gate("Fresh","T2 fewer true deletions L8 vs L7 given right",(l.damaging_drop-a.damaging_drop)[right])
    gate("Fresh","T2 sustained L8 minus L7 given wrong",(a.stable-l.stable)[wrong],-.05)
    gate("Fresh","T2 L8 minus L7",a.gain-l.gain)
    for m in ["L8","L7","pool","fixed","keep","refit","locked"]:
        gate("Value","T2 L9 minus "+m,diff(7,m))
    for c in [7,8]:
        gate("Specificity",cells[c]+" own minus exchanged paired",(diff(c,"swap")+diff(c,"swap",1))/2)
    gate("Specificity","T2 first decision L9 minus L8",fork_effect(7,0,"L8")[a.fork_n==32])
    gate("Specificity","T2 first decision own minus exchanged paired",
         (fork_effect(7,0,"swap")+fork_effect(7,1,"swap"))/2)
    gate("Specificity","T3 L9 minus L8",diff(8,"L8"))
    gate("Natural","T2 fewer true deletions L9 vs L7 given right",(l.damaging_drop-b.damaging_drop)[right])
    gate("Natural","T2 any edit given right",b.edited[right],.10,True,True)
    gate("Natural","T2 sustained given wrong",b.stable[wrong],.20,binary=True)
    gate("Natural","T2 action advantage over locked given wrong",(b.behavior-get(7,"locked").behavior)[wrong])
    z=get(5,"L9")
    gate("Natural","Cstar sustained given wrong",z.stable[(z.altered==1)&(z.initial!=z.target)],.20,binary=True)
    gate("Natural","Cstar L9 minus L7",diff(5,"L7"),-.005)
    gate("Natural","A loss",-get(0,"L9").gain,.020,True)
    for p in probes:
        z=get(7,"L9",0,p)
        if p=="clean":
            gate("Controlled","T2 clean any edit",z.edited,.10,True,True)
        else:
            gate("Controlled","T2 repair "+p,z.stable,.25 if p=="misplaced" else .50,binary=True)
    for c in [7,8]:
        gate("Benchmark",cells[c]+" L9 vs restricted reference",get(c,"L9").gain)
    require(len(results)==28,"endpoint count")
    counts=[]
    for label in dict.fromkeys(t["group"] for t in results):
        statuses=[t["decision"] for t in results if t["group"]==label]
        counts.append(dict(group=label,n=len(statuses),passed=statuses.count("PASS"),failed=statuses.count("FAIL"),
                           inconclusive=statuses.count("INCONCLUSIVE"),group_pass=all(x=="PASS" for x in statuses)))
    for name,rows in [("tests",results),("groups",counts),("summary",brief),("forks",forks),("learning",learning)]:
        save(root/(name+".csv"),rows)
    print(pd.DataFrame(counts).to_string(index=False))
    print("Full pass:",all(x["group_pass"] for x in counts))


if __name__=="__main__":
    if sys.argv[1]=="verify":
        legacy.verify()
        require(legacy.ALPHA==.05/28, "multiplicity")
    elif sys.argv[1]=="pack":
        for arg in sys.argv[2:]:
            f=Path(arg)
            to=f.parent.parent/"records"/(f.name+".xz")
            raw=f.read_bytes()
            packed=lzma.compress(raw,preset=4)
            require(lzma.decompress(packed)==raw,"codec")
            temp=to.with_suffix(".tmp")
            temp.write_bytes(packed)
            os.replace(temp,to)
    else:
        analyze(Path(sys.argv[1]))
