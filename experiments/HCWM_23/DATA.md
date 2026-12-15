# HCWM 2.3 | Reading the experiment files

[Protocol](PLAN.md) · [Results directory](results/) · [Execution record](RUN_LOG.md)

## Which records to use

| Question | File | Unit |
|---|---|---|
| Which stream did the screen rank first? Was it admitted? | [decisions.csv](results/decisions.csv) | One row per seed and world |
| Which worlds led to appropriate expansion or restraint? | [routing.csv](results/routing.csv) | Counts out of 16 per panel |
| What did each frozen model do? | [metrics.csv](results/metrics.csv) | One row per seed, world and arm |
| How variable were those results? | [summary.csv](results/summary.csv) | Mean and 95% interval over 16 seeds |
| How big were the paired effects? | [contrasts.csv](results/contrasts.csv) | Difference within seed, summarized by panel |
| Which predeclared claims held? | [checks.csv](results/checks.csv) | One rule per panel and applicable world |
| Can I reproduce the fits? | [training.csv](results/training.csv) | Input-key and weight SHA-256, loss by 40-update block |

The literal world name `null` marks the control with no informative candidate. When reading the CSVs with pandas, use `keep_default_na=False, na_values=['']` to preserve that name.

All net scores and rates use fractions. Multiply net by 100 for net points. For two forced fault labels, balanced accuracy = (1 + net) / 2. Lifespan counts steps through depletion, capped at 96. Lower predictive log loss is better. The normal and weaker-fault policies use the same weights. Sensory encodings are paired versions of the same scenes, so do not treat all world rows as independent observations.

## Interpretation of fields

- **target** is the hidden index for scoring. A value of −1 means every candidate is irrelevant. **pick** is the best of eight scores t0 through t7. **marginal** and **counts** rank raw errors without and with A,B conditioning respectively. These always return an index, even in a null world. The routing table leaves their hit counts blank there.
- **screen** indicates the selected score exceeded 3.5. **gain** and **se** compare the candidate with core on the validation set, in nats per step. **expand** requires both gates. The deployed model is selected before evaluation. A shadow candidate is fit and audited for every condition.
- **base** sees A. **core** sees (A,B). **candidate** sees (A,B,selected stream). **sham** adds an independent stream to core. **direct** sees true delay and learns to predict errors. **supervised** also sees delay and learns from hidden-state labels. The privileged references are shared across encodings.
- **switch**, **legacy**, **matched** and **shuffled** use the two-remedy diagnostic. **wipe** clears all recurrent units immediately before the switching query. **life_buy** and **weak_buy** give the fraction of live healthy decisions that bought a remedy.
- **swap_x** and **swap_b** use the frozen candidate's weights. The given channel is replaced in memory updates and preserved during current decisions. **target_loss** and **random_loss** are drops in switching net under hidden-unit replacement. Negative values indicate improvement. **probe** and **untrained_probe** are two-way decoding nets. **top_units** are zero-based indices ranked on separate examples.
- Blank metrics are inapplicable. A blank training trace indicates an identical fit was reused. The weight hash identifies the matching fit with a populated trace. Deployed results repeat the chosen row and should not be counted twice.

## Restart and evaluation

Use the original pinned inputs from the same checkout. Run the [protocol's reproduction commands](PLAN.md#reproduction) in a new output directory. The run script builds in a temporary folder, bounds BLAS threads and leaves the published reference files untouched when given a different destination.

The checksum manifest covers seven CSV files and 16 model archives. A replay generates all 23 files, including the model archives. To check just the tables from the results directory, use `grep 'csv$' outputs.sha256 | sha256sum -c -`.

Each model archive covers two seeds. Extract its two NPZ files in a separate directory. Open the desired modelNN.npz with NumPy and allow_pickle=False. Its index contains the seed and planted candidate position. For each of known, missing, joint, null, direct and supervised, arrays with suffixes _0 through _3 are the recurrent matrix, event embeddings, readout matrix and bias in [network.py](network.py) order. Reconstruct the deployed input key from the decisions table using [data.py](data.py). Begin each episode with 16 zeros. Compute risk first, act, then update the recurrent state with the observed outcome. The supervised model instead applies the linear classifier to the pre-action state.

The checkpoint preserves final weights for evaluation. Training other controls or resuming optimization requires a fresh deterministic fit. Intermediate optimizer states and raw simulator streams are not archived.
