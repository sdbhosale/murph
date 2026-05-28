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
1. **RT-2** (Brohan et al., 2023) — the VLA thesis: web-scale VLMs emit actions. *(seminal anchor)*
2. **OpenVLA** (2024) — an open 7B VLA; reproducible baseline for the field.
3. **π0 / pi-zero** (Physical Intelligence, 2024) — flow-matching VLA generalist.
4. **Diffusion Policy** (Chi et al., 2023) — action generation as denoising.
5. **Open X-Embodiment** (2023) — the cross-robot dataset that made scaling possible.
6. **Octo** (2024) — a generalist transformer policy.
7. **RT-1** (2022) — the robotics-transformer precursor worth grounding in.
8. **World models for control** (e.g., Dreamer lineage, recent robotics variants).

## Covered
_(none yet — this section grows as episodes ship; newest first)_

## Open questions / recurring tensions to revisit
- How much does internet-scale pretraining actually transfer to contact-rich control?
- Diffusion vs. flow vs. autoregressive action heads — when does each win?
- Real-world evaluation: why reported success rates are hard to compare across papers.
