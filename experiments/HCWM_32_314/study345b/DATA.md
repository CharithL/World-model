# Reading the 3.45B v2 outputs

[Protocol](PLAN.md) · [Restart](RESTART.md) · [Pilot](pilot/pilot.csv) · [Development](dev/grid.csv) · [Locked tests](confirm/tests.csv)

## Use the right denominator

Scores use points per decision across all decisions. A net point is 0.01 expected token. Each life is one sample. Samples are independent within a cell and paired between methods. A model gain is its score minus the row's reference. In C the reference can selectively distrust. In partial changes the reference knows the regime, chooses one global direction and may abstain on any symbol. For A the loss is minus gain.

The primary results are the adjusted bounds in tests.csv. Rows 20 and 21 compare different settings only if L5 selected a different threshold from L5M. Additional summaries and bootstrap intervals are descriptive. The paired tests cannot be reconstructed by subtracting two marginal interval endpoints.

## File and column map

| File | Reading |
|---|---|
| pilot/exact.csv | The stronger of the two global directions sets U. The two log gains use 2,048 audits. KL_decisions uses the fixed ordinary law and audit probability 1/4. |
| pilot/pilot.csv | Lifetime maxima by control, entry cutoff, probability of any crossing, early crossings under exact candidate and local mixture. A crossing need not identify both entries. |
| dev/grid.csv | Tags A–F are L1–L6, respectively. The index is zero based in protocol order. Cstar_gain is incremental reward. Bare cell labels are absolute net scores. |
| dev/lock.txt | Pilot cutoff, retrieval threshold, six grid indices. Add 1.5 to the pilot cutoff for L6 indices 3–5. |
| confirm/groups.csv | Pass counts per claim group. Each group requires every component. |
| confirm/tests.csv | Estimates, SD across lives, adjusted bound, side and threshold, decision, unadjusted 95% intervals and paired-resampling sensitivity limits. |
| confirm/models.csv | Per-cell gain, total and reference score, ordinary 95% gain interval, first discovery and durable promotions where applicable. |
| confirm/decomposition.csv | Four additive contributions to each L4 or L6 gain. Price columns are gains against the corresponding restricted rule at each secondary price. |
| confirm/discovery.csv | Time to first correct set, including late hits. Unreached medians are −1. exc8 omits reading 8 only in this sensitivity. Short means first altered period below 32,768 decisions, including absence. |
| confirm/forks.csv | Lifetime-weighted contrasts, total events, available and correct archives, edit displacement, exact matches, conditional recovery delay and misses. |

### Compressed records

The 0-based cell order is A, B, C, D, E, Cstar, T1, T2, T3. All rows include cell, life, first altered onset and duration in decisions, initial count-8 error indicator, reference score and audited trials. Pilot columns give lifetime and early evidence maxima. A large negative sentinel means no qualifying look. Decode with single-stream XZ or Python lzma. Every compressed part starts with one header. Concatenate data rows in start-index order.

Development prefixes combine tag and index. Confirmation prefixes include L1–L6, L5M, L5R and wrong for the placebo mask. The four C★ variants are freeze (no refinement), scale (rescale unselected entries), one (only eight batches) and raw (always use short slope before commitment). Gain, disc, dur and correct are score change, timely exact discovery, any lasting promotion and first correct durable creation. Creation and durability variables on simple methods and discovery variables outside the partial cells are placeholders and must not be interpreted. Correct creation is defined for the primary archive policy. Delay is −1 for no exact set, repairs counts free repairs, and ord7, ord2, alt7, alt2 are additive points over the whole life. A–E use the 0 and 4 bookkeeping mask regardless of the actual cell.

For L6, born is the first promotion decision or −1. Support is a bit mask of opaque symbol indices. last0–last8 are terminal forecasts expressed as deviations from 0.87. The internal state is reproducible from the stream identity. This estimator does not produce neural weights.

The C★ fork columns start with base or alt for returns to the ordinary or previously experienced changed law. Events, avail, good, dec and aud count windows, present archives, correct pre-return archives, exposed decisions and audits. Target, random, block, over, loss are the five registered comparisons in order. Closest is nearest-displacement minus targeted reward, reset is intact minus reset, shamRandom is sham minus random. sizeT and sizeR sum absolute edit sizes for target and closest controls. matched counts exact size matches. hit, miss and delaySum record sustained recovery, misses and total delay to hits.

Hash lists exclude timings and executable binaries. Each stage includes the digest of its source manifest and upstream settings. The first development failure is preserved separately under [failures](failures/dev01/README.md).
