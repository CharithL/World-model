# HCWM 3.45E-M | Discovering input pairs without their labels

Parent 97accffbbb2dbc5f90cddb1500d6c9648a671451. E-L's two factor tables were given the query-specific pair. This diagnostic asks whether that prior accounts for their success. The task retains E-L's four world and memory values and compound reader law. It removes the input pair annotations. The downstream reader is fixed within a seed. No claim of emergence follows even if simple discovery succeeds.

## Independent panels

Use seeds 600–615 with NumPy seed sequence [34513, seed, role]. In each seed independently shuffle eight channels (four operative and four independent distractors) and split the 256 operative reader assignments into 160 for fitting, 32 for channel validation and 64 for locked testing. The schedule is frozen before training. Evaluation crosses 64 assignments, four W, four M and eight external replicates. All repeated measurements within a seed are dependent. The only criterion unit is the seed.

On 192,000 fitting trials and 32,768 validation trials a uniformly random action earns one if it matches the reader and zero otherwise. For each memory symbol, each of 28 unordered channel pairs predicts this binary payoff from its two values and the chosen action using a Laplace-smoothed frequency table. Select the pair with lowest validation Brier score per symbol, breaking ties by lexicographic order. Choose the highest predicted reward for that query. No evaluation labels enter selection. Retain every pair score and sufficient count. A negative control independently permutes binary feedback within the fitting and validation samples before repeating selection. Controls use true pairs, random pairs, the exact external analogues of the true pairs with payoffs fitted on the original training target, and the E-L unstructured recurrent network. The latter sees the same 192,000 fitting cases, with full reader-action and world targets, and uses the unchanged 1,500-step optimizer. It receives no pair supervision or validation labels. The table uses extra validation cases, a two-input prior, the query index and a direct world copy. This unequal architecture and information comparison tests sufficiency, not sample efficiency.

## Tests and interpretation

Reader accuracy refers to the held assignments. Test a never-true write by restricting to M unequal to W. Change M by flipping the low bit, rotate the true reader's first two components by XOR 1, then do the same to only the external components. Compare explicit predicted answers before and after each change, including protection of the copied world response. Reuse E-L's supplied repair comparison with price .25. Also move the operative connection to the external bank without any new calibration, holding every visible observation fixed. The counterfactual target is the external reader's compound response. This last negative control asks whether the learned association depends on a fixed connection.

At least 12 of 16 seeds must satisfy each criterion unless noted.

1. All four relevant pairs recovered, irrespective of order.
2. Minimum validation score gap to runner-up ≥ .05.
3. Selected held reader accuracy ≥ .99.
4. Never-true reader accuracy ≥ .99.
5. Selected falls no more than .01 below true-address control.
6. Selected gain over random ≥ .40.
7. Selected gain over wrong addresses ≥ .40.
8. Shuffled-feedback accuracy ≤ .40.
9. The M edit and operative donor both reach ≥ .99 accuracy.
10. External donor leaves ≥ .99 unchanged.
11. Correct repair ≥ .99 with regret ≤ .01.
12. Selected reader gain over the unstructured RNN ≥ .05.
13. Silent connection reversal lowers selected accuracy by ≥ .40.
14. True-address control reaches ≥ .99 on every seed.

Checks 1, 3–5 and 9–11 jointly test sufficiency of discovered pairs. Check 12 is a separate comparison. If discovery suffices and silent reversal hurts, the experiment identifies a fixed predictive dependency. Move next to a change in which the agent's own learning alters the downstream reader and test which information about that update is causally useful. If discovery fails, report selection and estimation errors separately. No threshold changes or claims of Level 8 on this study. Push and verify the design, then the first archive before replay.
