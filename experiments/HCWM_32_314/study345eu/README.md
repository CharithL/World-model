# Reproduce E-U

Linux, Python 3.12.16, NumPy 2.3.5, fork workers. From this directory after GitHub source and head verification:

    set -eo pipefail
    bash run.sh results 4 2>&1 | tee results.log

Publish all outputs and log, verify GitHub head and all bytes. Only then in a new directory:

    dir=$(mktemp -d)
    bash run.sh "$dir/replay" 2 2>&1 | tee replay.log
    diff -qr results "$dir/replay"
    cmp results.log replay.log
    (cd "$dir/replay" && sha256sum -c "$OLDPWD/results/manifest.sha256")

Each b85 file is base64.b85decode then zlib.decompress then JSON, full parameters including readers and split. Corresponding JSON holds metrics and six interventions in plan order. Case data generated exactly by cases in run.py. SHA-256 covers all outputs except self-referential manifest. If interrupted check ownership, remote and workflow. Preserve partial directory and log on branch before any retry, publish and verify any fixes first. No checkpoint inside a seed. Only resume missing seeds via a separately published and verified recovery driver if needed. With complete outputs verify then replay only. Preserve any deviations. Publish interpretation, comparison and next plan before advancing.
