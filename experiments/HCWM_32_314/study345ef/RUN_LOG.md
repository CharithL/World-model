# HCWM 3.45E-F | Execution record

1. [0f2b087e4b923c90890f71de628244c20a34e36e](https://github.com/CharithL/World-model/commit/0f2b087e4b923c90890f71de628244c20a34e36e) froze the design, exact checks, source and hashes before execution. Every changed file matched the remote commit and branch.
2. The first exact enumeration completed all 128 passive states, seven probe prices and ten checks without retries or source changes. [4e26b3503cd06d714a2212bbb5fcd339b17194e1](https://github.com/CharithL/World-model/commit/4e26b3503cd06d714a2212bbb5fcd339b17194e1) archives the first outputs. Every output was read back before replay.
3. A separate fresh-directory [replay](replay.log) reproduced all four CSV files, the manifest and console log byte for byte. [Comparison](compare.log).

The output-manifest SHA-256 is `ddc3940c1f29893a7bd26f730b96738afcf0cf237daee6029f4a325eb938949a`. This is an exact finite calculation, with no sampling uncertainty, training or imported data. The replay uses the same implementation and is not an independent audit.
