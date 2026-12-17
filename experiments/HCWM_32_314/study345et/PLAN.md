# HCWM 3.45E-T | Can reading and changing a state require different directions?

Exploratory, prospective diagnostic on the frozen E-S population. The [E-S failure](../study345es/RESULTS.md) motivated this analysis. No new predictive model, tuning, threshold adjustment or independent confirmation. The original failure stands even if a better intervention is found.

## Question and unit

A good linear classifier gives a direction useful for reading a state. It need not describe how the encoder changes that state. Two mechanisms could impair E-S swaps. The six independent decoder subspaces may overlap, so a swap alters other decoded features. Alternatively the displacement caused by changing an input may mostly lie outside that decoder span. The tanh nonlinearity can make the displacement depend on context. Finally, even a perfect reproduction of the donor can preserve the predictor's mistakes.

Use every fitted joint model from E-S, seeds 8301–8316. Load the actual trained parameters, probes, means, random bases, and all split definitions. Verify regenerated inputs, declared masks and original diagnostics. The 16 seeds are the units. Keep all 16,384 test contexts per seed (64 new operative readers, four external draws, 64 histories), all six roles W, M and four rows, and the original +1 modulo-four changes. Exact donor maps may be seen. Preserve state and behavioral results on the full evaluation set. Score memory changes that collide separately. Keep E-S's first-order and reward sufficiency finding.

## Fixed operator construction

Let a = xA + b, z = tanh(a) in the 24-dimensional E-S bottleneck. Use row vectors. For base s and donor d swap by s + (d − s)P. Ablate by s + (mean − s)P. Use E-S's fit subset mean in the relevant coordinates. For preactivation interventions return through tanh to the frozen readout. For each role compare the original random three-dimensional subspace in the same coordinate system. Random is matched on rank, without magnitude matching. Record norm ratios, donor reconstruction error, and diagnostics on actual outputs.

1. **Probe.** Reproduce the published orthogonal projector Uᵢ Uᵢᵀ. Check every role against the first archive before interpreting any contrasts.
2. **Dual.** Concatenate the six probe bases to obtain B, with 18 columns. Set P = Uᵢ (B⁺)ᵢ where the second factor is the corresponding three rows of the pseudoinverse. This minimum-norm edit copies the same target probe coordinates while leaving every other probe coordinate fixed. Verify full column rank, idempotence and PB equal to B with all other blocks zero. Measure conditioning and norm amplification. This isolates overlap at the probe level. Preserving linear scores does not guarantee downstream preservation.
3. **Paired.** For each role take the leading three eigenvectors of the uncentered second moment of fit-only z differences when that one role changes. Orthogonal projection onto those directions uses the donor state but no test labels to fit the axes.
4. **Preactivation.** Repeat paired projection in a. This is a privileged geometric check. Each single-role change has at most three independent directions here because the four input values contribute additively to the affine layer. A successful transplant is expected by construction. It supplies no evidence of an autonomous self-model. Verify the actual residuals and all seven outputs against the full input donor.

Fit contrasts use only training keys (O,W,M,operative map) from the original 6,912 histories. Enumerate increments 1, 2 and 3, requiring that both source and destination keys were in training. For a reader row require its label visible at both endpoints. Keep the same external reader as the source, even when the recorded target training example had a different one. These are synthetic matched contexts on the training support. Verify no new operative maps enter fitting. Use analyst-specified roles and identities. Archive bases, paired counts and translations. Never select directions or operators based on test outcomes.

Secondary donor-free diagnostic in both coordinates. For each role, estimate the four class-specific mean +1 displacements on these same training pairs. At test time read the old class with the original E-S ridge probe. Add that class's stored displacement. The method receives the role and the +1 instruction. It sees neither the individual donor state nor the true class at prediction time. These translations are supervised diagnostic tools. They cannot show the agent itself can perform them. No claim of necessity for an operation that has no ablation definition.

## Measurements and decisions

Use E-S's changed-field, stability, primary, full answer and ablation masks. Full means all seven donor answers correct. Stability means every unchanged field matches the original prediction. Primary accuracy is conditional on an actual change of that role's primary answer. Changed-field accuracy includes vacuous success on collisions as in E-S. Report stability on collisions separately. Record agreement of the entire predicted vector with the full-input predictor on both changed and all cases. Partition direct input instabilities by whether the originally protected outputs were correct and whether the donor's protected outputs are correct. Include E-S's external-bank stability.

For each of four projectors require the same worst-role thresholds within each seed as E-S 9–12.

- Transfer requires full ≥ .90, changed ≥ .95, primary ≥ .95 and stable ≥ .98.
- Advantage over the same-coordinate random primary transfer ≥ .40.
- Ablation requires original primary accuracy minus targeted ≥ .30 and random minus targeted ≥ .25.
- Ablation preserves ≥ .95 on unaffected fields.

Report the four checks, their conjunction and the full E-S gate including the unchanged input check 8 and original checks 1–7. Require at least 12/16 for every population decision. Do not substitute a memory-only result for the six-role gate.

Preregistered diagnostic questions, all requiring at least 12/16 seeds individually:

- **Overlap rescue.** Does dual minus probe memory primary accuracy reach +.20 with memory primary ≥ .90 and memory stability ≥ .98?
- **Different write direction.** Does paired minus probe memory primary accuracy reach +.20 with paired memory primary ≥ .90 and stability ≥ .98?
- **Memory alignment.** Does the paired span capture at least .20 more of the held-out memory displacement energy than the probe span? Use one minus relative squared residual over all cases.
- **Coordinate check.** Does the preactivation projector achieve exact donor prediction agreement over every role and relative reconstruction error below 1e-9?
- **Donor-free transfer.** For each coordinate system, do fit-only mean shifts give ≥ .95 worst-role donor prediction agreement across all examples and ≥ .95 worst-role changed primary accuracy?
- **Input ceiling.** Do exact full-input donors themselves miss .98 worst preservation? This limits methods reproducing those answers exactly. It is not a bound on all interventions.

An unsuccessful dual rules out this specific overlap repair. It cannot establish that representations are inseparable. A successful preactivation comparison is a check of the known encoder, not a discovery of new cognition. Report all partial and negative results. All outcomes are exploratory and dependent on the E-S sample. Do not proceed to Level 9.
