# Curriculum — Embodied AI Field Notes

The running map of what we've covered and where we're headed. Read this first
each run. Aim for **organic progression**: each episode should build on a prior
one or open a deliberate new thread. Depth over breadth — one topic per day.

## Guiding threads
1. **VLM foundations** — how vision-language models represent the world.
2. **VLA core** — mapping pixels + language → robot actions end to end.
3. **Policy learning** — diffusion/flow policies, imitation, RL fine-tuning.
4. **Data & scaling** — cross-embodiment datasets, what transfers from the web.
5. **Embodiments** — manipulation, dexterous hands, humanoids, locomotion, nav.
6. **World models & planning** — learned dynamics, model-based control.
7. **Sim-to-real & evaluation** — benchmarks, reproducibility, real-world rigor.

## Next up (suggested queue — pick the best fit each run, reorder freely)
1. **OpenVLA** (2024, arXiv 2406.09246) — the open 7B VLA; the reproducible "open answer
   to RT-2" we explicitly teased at the end of the RT-2 episode. *(strong next pick)*
2. **Open X-Embodiment & RT-X** (2310.08864) — the cross-embodiment dataset/result;
   directly extends the RT-2 thread (transfer across robot bodies, not just objects).
3. **Diffusion Policy** (Chi et al., 2023) — action generation as denoising; sets up the
   "better action representations than discretized tokens" thread RT-2 opened.
4. **π0 / pi-zero** (Physical Intelligence, 2024, 2410.24164) — flow-matching action expert;
   the architectural pushback on RT-2's slow autoregressive tokens.
5. **Octo** (2024) — a smaller open generalist transformer policy.
6. **RT-1** (2022, 2212.06817) — the precursor; could ground the dataset/tokenization story.
7. **World models for control** (e.g., Dreamer lineage, recent robotics variants).

## Covered
_(newest first)_
- **2026-05-28 — RT-2** (Brohan/Zitkovich et al., 2023): the VLA thesis — web-scale VLMs
  emit actions-as-tokens; co-fine-tuning; 62% unseen generalization, emergent reasoning;
  limit = generalizes semantics, not skills. Opened threads: semantics-vs-dexterity,
  open vs closed models, action-representation choices, cross-embodiment transfer.

## Open questions / recurring tensions to revisit
- How much does internet-scale pretraining actually transfer to contact-rich control?
- Diffusion vs. flow vs. autoregressive action heads — when does each win?
- Real-world evaluation: why reported success rates are hard to compare across papers.
