# E-V restart

Python 3.12.16 and NumPy 2.3.5. From study345ev after checking concurrency and verifying the GitHub head, sources and all inputs:

    set -eo pipefail
    bash run.sh results 2>&1 | tee results.log

Publish and verify the first archive, log and inputs before separate replay:

    dir=$(mktemp -d)
    bash run.sh "$dir/replay" 2>&1 | tee replay.log
    diff -qr results "$dir/replay"
    cmp results.log replay.log
    (cd "$dir/replay" && sha256sum -c "$OLDPWD/results/manifest.sha256")

Preserve any partial directory or discrepancy and logs before retry. Publish and verify any fixes or recovery driver first. Completed seeds checkpoint in seeds.json. If first archive is complete perform only verification and replay. Publish report, replay hashes and next plan before advancing.

Recovery 01. All E-U b85 files are line terminated. Remove exactly one trailing LF before base85 decode. This clarifies the E-U README as well. [Original failure and partial result](failure01/manifest.sha256). No seed completed, so run the full unchanged design after remote verification, preserving failure01.
