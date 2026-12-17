# HCWM 3.45D | Follow-up window correction

The original scorer could abort before calculating the 28 tests. Its consistency check assumed that a structure recovered in the 128-batch follow-up must still be present at death. The two endpoints differ if the policy edits again after the scoring window. The archived stable indicator already uses the correct horizon.

The revised check validates retention against endmask only when the endpoints coincide or no edit ever occurred. It checks promotion for all recoveries. No change was made to the protocol, generator, learning rule, seed, scientific endpoint or bound. The early-window mask cannot be independently reconstructed from the final mask alone.

The first source was fc178a1a293f61a107f2f345807e2372c7274721. The original trace, input hash, output and archive digests must be retained separately. Do not replace an original run or count a replay as additional data. Use recover.sh to score the unchanged first-run archives after verifying this correction on GitHub. Use run.sh for fresh runs.
