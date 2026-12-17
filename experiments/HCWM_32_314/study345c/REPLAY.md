# HCWM 3.45C | Seven-worker replay

On 16 December 2026 the frozen 3.45C files and manifest were checked against the published branch at 8ea7a1a381cc1f411a785d080fdb0a04daac0769. All 11 input hashes passed. The independent eight-worker results were already published. The original runner was invoked in a new directory with seven workers, GCC 14.2, Python 3.12 and the pinned libraries.

All 134 output manifest entries and 124 underlying raw hashes passed verification. The manifest matched the [independent one](results/HCWM-3.45C/output/manifest.sha256) byte for byte, SHA-256 603bfd7ae47797657b33c7af33117c233f316cd3aaae2f177411e095dfd38f53. This includes all 35 decisions, 27 passed and eight failed. The executable is outside the manifest. Elapsed shell time was 62.632 s. This checks computational reproduction on identical seeds and does not increase the scientific sample. No earlier result changed.
