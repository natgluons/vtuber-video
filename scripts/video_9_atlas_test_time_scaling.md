# Video 9: ATLAS Explained With Test-Time Compute

- **ID:** `video_9_atlas_test_time_scaling`
- **Topic:** Adaptive test-time compute allocation with an orchestrator
- **Paper:** ATLAS: Agentic Test-time Learning-to-Allocate Scaling — Peijia Qin, Qi Cao, Pengtao Xie
- **Link:** https://arxiv.org/abs/2606.01667
- **Status:** Completed

## Script

Test-time scaling is the idea that a language model can think harder during inference. But most systems decide the compute budget in advance.

ATLAS changes the controller. Instead of a human written loop, an orchestrator model decides when to explore, when to stop, and how to synthesize the answer.

Each explore call sends a fresh independent solver back to the original problem. The orchestrator collects candidate answers as evidence.

The action space can stay simple, or expand to include solver choice, reasoning effort, and prompting strategy.

The important trick is stateful evidence management. The same orchestrator sees the whole history before choosing the final answer.

In the paper, ATLAS was tested on scientific questions, code generation, graduate level Q and A, and visual reasoning benchmarks.

If you'd like to explore the research yourself, read more at arxiv.org. The full paper is linked in the description. Click subscribe to follow Explain This Paper for more simple AI and machine learning breakdowns.
