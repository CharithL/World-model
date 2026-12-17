# E-Y recovery

Linux fork, Python 3.12.16, NumPy 2.3.5. From study345ey after verifying GitHub source bytes and head and checking ownership and ../WORKFLOW.md:

    set -eo pipefail
    bash run.sh results 4 2>&1 | tee results.log

Publish and verify first archive, log and inputs before separate replay:

    dir=$(mktemp -d)
    bash run.sh "$dir/replay" 2>&1 | tee replay.log
    diff -qr results "$dir/replay"
    cmp results.log replay.log
    (cd "$dir/replay" && sha256sum -c "$OLDPWD/results/manifest.sha256")

Synthetic data regenerate from run.py and fixed seeds. Each seed has prefit bounds, final measurements and parameters. Strip terminal LF, decode base85, decompress zlib, parse JSON. Reader palette indexed by codes reshaped to (256,4,4). R,C,A,B,D,V in each arm store retention logits, offsets, prediction and reward row vectors and prediction and reward interaction matrices. For reward-only, unused forecast tensors retain initialization. Also save analyst directions, centers, world readout, split and all control regressions.

Archive failures, partials or mismatches and logs before retry. Preserve complete seeds. Publish and verify any fix or missing-seed driver before use. No within-seed optimizer checkpoint. If first archive complete verify then replay only. Publish and verify comparison, conclusions and next plan before advancing.

Recovery 01. [Failure](failure01/manifest.sha256) during post-training contrast calibration. Index each row of the four-action panel with the two proposed addresses. The first run retained no complete seed or recoverable worker parameters. Rerun all original seeds. Write provisional parameters immediately after each arm fit and remove the temporary file only once that seed's final outputs exist. Preserve any surviving provisional files if interrupted. No change to data, fitting, criteria or tests.
