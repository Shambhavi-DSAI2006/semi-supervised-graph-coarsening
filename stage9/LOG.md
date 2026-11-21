# Stage 9 log — CPC (Compatibility-Preserving Coarsening), exploratory

*Development only: seeds 96–97, validation accuracy. No evaluation-seed run; nothing here is a reported result.*

**Idea.** Group nodes by features plus their class beliefs and their neighbours' class profile. Class beliefs come from nearest class means, refined with a class-compatibility matrix H estimated from the few labels, so one rule covers homophily and heterophily. Then give every super-node a soft label.

**Novelty check (2026-11-21).**
- Neighbourhood-label posterior soft labels exist for node classification: PosteL, AAAI 2026.
- Pseudo-labels exist in condensation: PLGC 2026, PUMA.
- Heterophily in coarsening-based training: ACE, UAI 2026.
- Grouping by neighbourhood class profile for training-free coarsening was not found.

**Development results:**
1. **Soft labels on all super-nodes** (seed 96–97):
   - large gain on Cora at 5/class on seed 96 (0.80 vs K0 0.67), but not on seed 97;
   - much worse on dense graphs (Photo 5/class: 0.60 vs K0 0.82; WikiCS 0.43 vs 0.64), although beliefs were ~75% correct. Training on wrong pseudo-labels hurts.
2. **Compatibility refinement:** barely changes belief accuracy on Roman-empire (0.365 → 0.369); small gains on Cora (0.65 → 0.72 at 5/class).
3. **Hard labels or mixed labels:** close to LAC (Photo 5/class 0.80 vs LAC 0.79; WikiCS 0.70 vs 0.72; Roman-empire SAGE 0.39 vs 0.38; Cora 1/class SAGE 0.74 vs 0.68), with no consistent advantage.

**Decision:** not taken to a pre-registered test, because development showed no consistent gain over LAC. Further tuning on the same development seeds would risk fitting noise.
