# E-W reproduction and restart

Python 3.12.16, NumPy 2.3.5, Linux fork. Read ../WORKFLOW.md and check ownership. Verify the remote head, source bytes and hashes before any tests or execution. From study345ew:

    set -eo pipefail
    bash run.sh results 4 2>&1 | tee results.log

Publish and remotely verify the complete first archive and inputs before replay. Then use a fresh destination:

    dir=$(mktemp -d)
    bash run.sh "$dir/replay" 2 2>&1 | tee replay.log
    diff -qr results "$dir/replay"
    cmp results.log replay.log
    (cd "$dir/replay" && sha256sum -c "$OLDPWD/results/manifest.sha256")

Synthetic cases regenerate from run.py and fixed seeds. Each seed's oracle JSON precedes training, final JSON contains both arms and all controls. Parameter JSON compressed via zlib and base85 in b85 files. Strip terminal LF before decoding. A,B,Q,L,V are the learned transition, private/world embedding, quadratic heads, world head and bypass, respectively. All split vectors and operative reader weights included.

Archive partial files and log before any retry. Preserve complete seeds. Publish and verify a missing-seed recovery driver or any fix before using it. No within-seed restart. From first complete archive replay only. Preserve deviations, publish and verify replay record, conclusions and next plan before advancing.
