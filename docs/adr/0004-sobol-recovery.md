# Preserve the original Sobol design during numerical recovery

The 132 rejected evaluations occupy 76 paired rows. Removing any member changes the paired sample used for variance decomposition. Resampling or changing the mesh only at rejected points would also change the comparison.

Keep every original seed, matrix block, row, physical input and 40-cell mesh. Keep the successful outputs. Retry numerical failures with higher-order Gauss–Legendre integration, tighter film convergence and a longer Anderson history. Keep the original numerical cutoffs and reject clamped results. Retain the original rejection lists separately from the retry ledger.

A complete numeric matrix can still violate the model assumptions. Suppress response rankings when the laminar or dry-channel checks fail or their status is missing. A different input domain would define a separate study.
