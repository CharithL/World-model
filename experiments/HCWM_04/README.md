# HCWM 0.4 | Selection on associative memory
This controlled simulation tests whether inherited parameter selection improves online reward learning. It cannot show that Hebbian plasticity arose de novo. It does not implement a population of interacting predators, survival, explicit causal graphs, or counterfactuals.

## Reproduce on Linux
Python with NumPy and pandas, GCC with OpenMP. Run from this directory.

    export OPENBLAS_NUM_THREADS=1
    python generate.py
    g++ -O3 -fopenmp -std=c++17 evolve.cpp -o evolve
    OMP_NUM_THREADS=7 ./evolve
    python analysis.py
    python verify.py

worlds.bin is included so generate.py can be skipped. The C++ random library and floating point implementation may affect exact results across platforms. simulate.py reuses HCWM 0.3 utilities, imported by generate.py. The standalone experiment in that older file is not used.

## Design
600 synthetic worlds, shared trials across agents, 512 choices per lifetime. First 360 training worlds, 360–371 progress monitoring, 380–419 champion selection, 420–599 untouched evaluation. Niche 0 stable, 1 odor mapping flips every 64 choices, 2 equal mixture of stable and 64-period lifetimes. Test env 0 stable, 1 period 64, 2 period 192, 3 irregular (~3.125% hazard per trial), 4 stable with high reward noise. Training uses ~10.16% random reward sign reversal; env 4 uses 25%. Empty stays zero. All worlds share the same underlying task family. Fitness is average realized payoff per choice in [-1,1], not survival or reproductive count.

Each fresh patch has four available neighboring objects or empty locations. HCWM 0.3's fixed competitive learner compresses 12 noisy visual and odor channels into one of 10 sensory codes using separate pre-exposure scenes per world. A cue match gives +1, mismatch -1, empty 0 before noise. Only the chosen reward is revealed. Choices affect rewards, not the next patch. This isolates memory learning and removes navigation. No pretrained reward knowledge is inherited.

Every sensory unit has two memory channels. For chosen code j, signed association S and exposure C are decayed then incremented by r and 1. Unchosen codes only decay. Predictions mix S/(C+3) from channels A and B using B fraction mix. A retention is retention*(1-gate*max(0,abs(r-prediction)-1)). B retention is fixed within life (column fast). B need not be faster. Unexpected outcomes can globally weaken A, without being told a reversal happened. Action is greedy with probability 1-explore, otherwise near-uniform via a random byte modulo four. First maximum wins ties. We engineer all five degrees of freedom, including the option of a surprise response.

36 populations, 32 genomes each, 60 reproduction cycles. At every generation evaluate 8 shared worlds, preserve top 4, mutate 28 offspring from top 8. Neutral control starts identically and samples parents uniformly with matching mutation increments. Both populations get the same final validation-based champion selection. Fixed95 is the prior retention setting in this new task. Tuned is best validation single channel from 28 settings (smaller search budget). No_gate and slow_only switch off surprise response or channel B without retraining. Deactivation is not proof no alternative can work.

## Outputs
genes.csv selected champions. progress.csv population means before reproduction at checkpoints 0–59, not champion test performance. means.csv test means by niche, environment and method. test.csv.gz individual scores. loss_rate fraction of negative payoffs; mae prediction error on chosen actions. paired.csv champion advantages on matched niches, with percentile 95% intervals resampling the 12 population pairs and 180 shared world IDs independently 5000 times. Wins count matched population pairs by average. Exploratory intervals, no adjustment for multiple comparisons. Fixed settings repeat across reps, not additional independent samples.

## Findings
Selected champions beat neutral and fixed95 on matched niches (12/12 each). Permanent memory slightly beats selected in stable worlds. The mixed-niche champion mean is 0.3848 vs 0.3217 fixed95. In 64-step reversals the specialist scores 0.2580 vs 0.2133 without surprise modulation. The mixed group scores 0.2095 on irregular changes but only 0.3443 on period 192 where fixed95 scores 0.3641. No universal winner. Gene means are descriptive; channels can compensate for each other.
