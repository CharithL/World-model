"""HCWM 3.45E-A. Deterministic preflight. No trained model or seed sampling."""
import csv
import hashlib
import json
import sys
from pathlib import Path
from fractions import Fraction as F
from world import (PANELS, PRICES, TICK, VIEWS, worlds, scenes, group,
                   solve, policy, direct, value, summary, simple, always, echo)
import probes


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def emit(root, file, rows):
    rows = list(rows)
    require(rows, "empty table: "+file)
    with (root/file).open("x",encoding="utf-8",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        for r in rows:
            require(r.keys()==rows[0].keys(), "schema: "+file)
            writer.writerow(r)


def audit_worlds():
    rows = worlds("SVHPNBF")
    require(len(rows)==7*96, "atom multiplicity")
    for s in rows:
        require(s.past!=s.old, "history")
        require((s.live!=s.mem)==(s.mode in "HPNB"), "mismatch")
        require((s.mem not in {s.old,s.past,s.live})==(s.mode in "NB"), "never-true")
        require((s.live==s.target) or s.resample, "timing")
    return [dict(atom=i, **vars(s)) for i,s in enumerate(rows)]


def run(root):
    emit(root,"atoms.csv",audit_worlds())
    results, bycase, breaks, decisions = [], [], [], []
    scores = {}
    for p, modes in PANELS.items():
        rows = worlds(modes)
        cohorts = group(rows,lambda s:s.mode)
        tables = {}
        for view in VIEWS:
            table = solve(rows,view)
            # Compare factorized optimization with exhaustive scalar payoff lookup.
            flat = solve(rows,view,direct)
            require(table==flat, "two solvers disagree "+p+" "+view)
            tables[view]=table
            if view=="full":
                tables["flat"]=flat
            distribution = {}
            for n, stop, buy, _, _ in table.values():
                cutoff = F(buy-stop,n*TICK)
                require(cutoff>=0, "negative information")
                distribution[cutoff] = distribution.get(cutoff,0)+n
            for cutoff, count in sorted(distribution.items()):
                breaks.append(dict(panel=p,view=view,look_below=cutoff,atoms=count,
                                   probability=F(count,len(rows))))
        for price in PRICES:
            fee = F(price,TICK)
            options={v:policy(t,v if v!="flat" else "full",price) for v,t in tables.items()}
            options.update(wire=simple(p,price),always=always,echo=echo)
            for model, choose in options.items():
                record=summary(rows, choose, price)
                net=record["net"]
                scores[p,price,model]=record
                if model in tables:
                    require(net==value(tables[model],price),"policy disagrees with optimum")
                require(net==record["world"]+record["reader"]+record["aligned"]
                        -F(1,20)*record["restore"]-F(1,5)*record["capture"]-fee*record["look"],
                        "reward decomposition")
                results.append(dict(panel=p,fee=fee,model=model,**record))
                if model in {"full","history","match","wire"} and price in (20,118):
                    for mode, cohort in cohorts.items():
                        bycase.append(dict(panel=p,fee=fee,model=model,mode=mode,
                                           **summary(cohort,choose,price)))
            # The best-informed control cannot be beaten. Every other actual policy
            # can be implemented from full signals, possibly by ignoring inputs.
            full=scores[p,price,"full"]["net"]
            for m in options:
                if m!="informed":
                    require(scores[p,price,m]["net"]<=full, "policy above full")
            require(scores[p,price,"informed"]["net"]>=full, "informed ceiling")
            for pre,(n,stop,buy,plain,post) in sorted(tables["full"].items()):
                decisions.append(dict(panel=p,fee=fee,physical=pre[0],seen=pre[1],
                    past=pre[2],old=pre[3],memory=pre[4],atoms=n,
                    threshold=F(buy-stop,n*TICK),look=int(buy-stop>n*price),
                    plain=" ".join(map(str,plain)),
                    if_look=" | ".join(str(k[0])+" "+" ".join(map(str,v))
                                       for k,v in sorted(post.items()))))
            # No conditional look decisions may depend on the unobserved world.
            for key in ("full","wire"):
                for cohort in group(rows,lambda s:(s.resample,s.cue,s.past,s.old,s.mem)).values():
                    require(len({options[key](s)[0] for s in cohort})==1,"peek leak")
                    if not options[key](cohort[0])[0]:
                        require(len({options[key](s)[1] for s in cohort})==1,"unpaid input")
    emit(root,"values.csv",results)
    emit(root,"by_case.csv",bycase)
    emit(root,"breakpoints.csv",breaks)
    emit(root,"full_policy.csv",decisions)
    links = list(probes.access())
    effect = list(probes.record_effect())
    rate = list(probes.frontier())
    bounds = list(probes.delayed_controls())
    copy = list(probes.buffer_control())
    training = list(probes.support())
    bit = list(probes.pressure())
    for file, table in [("access",links),("record",effect),("capacity",rate),
                        ("messages",bounds),("interventions",copy),("training_support",training),
                        ("never_true",bit)]:
        emit(root,file+".csv",table)

    require(sum(r["codebooks"] for r in rate)==65535,"codebook coverage")
    require(all(r["formula_hits"]==r["hits"] for r in rate),"bound mismatch")
    signal={(x["panel"],x["view"],x["forced_look"]):x for x in links}
    odds={r["view"]:r["reader"] for r in bit}
    edits={r["edit"]:r for r in copy}
    messages={r["model"]:r for r in bounds}
    def score(p,c,m,k="net"):
        return scores[p,c,m][k]
    def ok_all(metric):
        return all(metric(p,c) for p in PANELS for c in PRICES)
    def seen(op,w,m):
        return edits[op]["world"]==w and edits[op]["reader"]==m
    results=[]
    def test(family,name,condition):
        results.append(dict(id=len(results)+1,family=family,criterion=name,
                            decision="PASS" if condition else "FAIL"))
    test("information","N history below full after look",odds["history"]<odds["memory"]==1)
    test("information","Core pays for memory access at fee 1/10",
         score("core",20,"full")>score("core",20,"history"))
    test("information","Record improves both H vs N identification and expected value",
         effect[1]["cause"]>effect[0]["cause"] and effect[1]["reward"]>effect[0]["reward"])
    test("information","Hidden change observationally ambiguous until look",
         signal["SH","full",0]["mode_accuracy"]==F(1,2) and signal["SH","full",1]["mode_accuracy"]==1)
    test("information","Joint change observationally ambiguous until look",
         signal["NB","full",0]["mode_accuracy"]==F(1,2) and signal["NB","full",1]["mode_accuracy"]==1)
    test("information","Cheap look useful in core and useless before independent resampling",
         score("core",20,"full","look")>0 and score("resample",20,"full","look")==0 and
         score("resample",20,"full","world")==F(1,4))
    test("information","Late query separates four from sixteen messages",
         rate[3]["accuracy"]<rate[-1]["accuracy"]==1)
    test("information","Aligned training cannot identify reader on conflicts",
         all(r["identical_payoff_vector"]==1 for r in training if r["cohort"]=="aligned") and
         all(r["correct"]==0 for r in training if r["cohort"]=="conflict" and r["rule"]=="world"))
    test("specificity","Full beats the explicit compare-and-copy rule somewhere",
         not ok_all(lambda p,c:score(p,c,"wire")==score(p,c,"full")))
    test("specificity","Full beats matched flat action values somewhere",
         not ok_all(lambda p,c:score(p,c,"flat")==score(p,c,"full")))
    test("specificity","A content bit cannot saturate the N reader",odds["one_bit"]<odds["memory"])
    test("specificity","Two literal copies cannot saturate the delayed probe",
         messages["two_copies"]["accuracy"]<rate[-1]["accuracy"])
    mimic=(seen("intact",1,1) and seen("set_R",1,0) and seen("set_Q",0,1) and
           edits["set_Q"]["follows_Q_write"]==edits["set_R"]["follows_R_write"]==1 and
           seen("erase_R",1,F(1,4)) and seen("erase_Q",F(1,4),1) and seen("set_Z",1,1))
    test("specificity","A buffered copy cannot mimic the selective causal pattern",not mimic)
    require(len(results)==13,"gate count")
    emit(root,"gates.csv",results)
    def passes(family):
        return all(r["decision"]=="PASS" for r in results if r["family"]==family)
    verdict=dict(information=passes("information"),specificity=passes("specificity"),
                 decision="STOP_NO_SIGNAL" if not passes("information") else
                 "STOP_LEVEL8_CLAIM" if not passes("specificity") else "REVIEW_ONLY",
                 trained_agents=0,source_manifest_sha256=digest(Path(__file__).with_name("sources.sha256")))
    (root/"verdict.json").write_text(json.dumps(verdict,indent=2,sort_keys=True)+"\n",encoding="utf8")
    files=sorted(root.iterdir())
    (root/"manifest.sha256").write_text("".join(digest(p)+"  "+p.name+"\n" for p in files),encoding="utf8")
    print(json.dumps(verdict,sort_keys=True))
    print("files",len(files),"manifest",digest(root/"manifest.sha256"))


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: python3 analyze.py /absolute/new/directory")
    folder=Path(sys.argv[1])
    require(folder.is_absolute(),"use an absolute directory")
    folder.mkdir(parents=True,exist_ok=False)
    run(folder)
