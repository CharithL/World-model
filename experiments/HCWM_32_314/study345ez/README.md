# E-Z recovery

Linux with Python 3.12.16, NumPy 2.3.5. Check overlap and workflow. Verify branch head and all inputs, then from study345ez:

    set -eo pipefail
    bash run.sh results 2>&1 | tee results.log

Verify first outputs and log on GitHub before replay:

    dir=$(mktemp -d)
    bash run.sh "$dir/replay" 2>&1 | tee replay.log
    diff -qr results "$dir/replay"
    cmp results.log replay.log
    (cd "$dir/replay" && sha256sum -c "$OLDPWD/results/manifest.sha256")

All trained fits are pinned by E-Y manifest. Per-seed templates and outcomes checkpoint in seeds.json. Preserve any failure, partials or deviations on branch before retry. Publish and verify any recovery driver or fixes before use. If outputs complete verify and replay only. Record comparison and conclusions before advancement.
