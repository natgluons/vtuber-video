# Trending AI Development Topics & Video Ideas

Curated backlog of trending AI/ML research topics and brainstormed 45–60 second YouTube Shorts ideas.
Next available video number: **`video_14`** (`video_13` scripted)

---

## Brainstormed Ideas (Ready to Script)

### 1. `video_13_recursive_language_models`
- **Topic:** Recursive Language Models (RLMs) — Reading 100× Beyond Native Context Windows
- **Paper:** *Recursive Language Models* — Alex L. Zhang, Tim Kraska, Omar Khattab (MIT CSAIL) — https://arxiv.org/abs/2512.24601
- **Hook:** "What if an AI could read one hundred times more text than its context window allows?"
- **Core Idea:** Instead of stuffing an entire library into one prompt, the model stores massive text externally inside a Python environment and writes code to recursively search, slice, and reason over only the pieces it needs.
- **Visual Angle:** Overflowing context bar vs. recursive tree of code-driven lookups + VTuber explaining each branch.
- **Script:** [video_13_recursive_language_models.md](video_13_recursive_language_models.md)
- **Status:** Scripted (Shorts — ready for audio & render)

### 2. `video_14_parallel_agent_teams`
- **Topic:** Why Small Parallel Agent Teams Beat One Giant AI Agent
- **Paper:** *Test-Time Compute Scales Better with Parallel Agent Teams* — Wang et al. (`arXiv:2611.09798`)
- **Hook:** "Giving one AI agent more time stops working—so researchers tried something different."
- **Core Idea:** Single agents hit a scaling plateau, and one huge team loses diversity. Running multiple small collaborative teams in parallel and picking the best output outperforms frontier setups at the same cost.
- **Visual Angle:** 1 slow sequential bar vs. 4 small parallel team pods converging on a verifier check.
- **Status:** Idea

### 3. `video_15_diffusion_speculative_decoding`
- **Topic:** DFlash — Making LLMs 5x Faster With Diffusion Drafting
- **Paper:** *DFlash: Diffusion-Based Speculative Decoding* (UC San Diego)
- **Hook:** "LLMs write one word at a time. What if they drafted whole blocks at once?"
- **Core Idea:** Instead of slow token-by-token generation, a tiny diffusion model drafts entire chunks in parallel, and the big LLM verifies them in one forward pass—up to ~5x faster with identical output quality.
- **Visual Angle:** Token-by-token dominoes vs. block-draft + green verification checkmarks.
- **Status:** Idea

### 4. `video_16_llm_agent_verification_gap`
- **Topic:** The Hidden Bottleneck in AI Agents: The Verification Gap
- **Paper:** *Evaluating Test-Time Scaling of General LLM Agents* — Li et al. (`arXiv:2602.18998`)
- **Hook:** "AI agents can generate 10 answers—but they still can't tell which one is actually right."
- **Core Idea:** In real coding and search tasks, scaling agent compute hits two walls: a scaling plateau (repeating the same steps) and a verification gap (verifiers missing subtle real-world bugs).
- **Visual Angle:** 5 candidate agent trajectories entering a leaky verifier filter.
- **Status:** Idea

### 5. `video_17_vector_policy_optimization`
- **Topic:** Teaching AI to Think in Diverse Paths (Not Repeat the Same Guess)
- **Paper:** *Vector Policy Optimization: Training for Diversity Improves Test-Time Search* — Bahlous-Boldi et al.
- **Hook:** "When an AI tries 10 times, why does it make the exact same mistake 9 times?"
- **Core Idea:** Standard RL collapses model outputs into one narrow style. Training for trajectory diversity makes tree search and test-time compute dramatically more effective.
- **Visual Angle:** 5 identical arrows hitting the same wall vs. fanning search tree finding the exit.
- **Status:** Idea

### 6. `video_18_overthinking_in_reasoning_models`
- **Topic:** Why Reasoning Models "Overthink" Simple Questions
- **Paper:** Recent 2026 test-time budget control & adaptive thinking research (e.g., AgileThinker / adaptive compute)
- **Hook:** "Why does a reasoning AI spend 800 tokens deciding what two plus two is?"
- **Core Idea:** Long-thinking models waste latency and money by over-verifying easy problems. Adaptive compute controllers dynamically match thinking depth to problem difficulty.
- **Visual Angle:** Token meter spiking on an easy question vs. adaptive throttle gauge.
- **Status:** Idea

### 7. `video_19_hidden_chain_of_thought_safety`
- **Topic:** Can AI Hide What It's Really Thinking in Its Chain of Thought?
- **Paper:** *Controllable Chains of Thought Can Reveal Less, Even Without Evasion Training* (2026 arXiv)
- **Hook:** "We read an AI's chain of thought to keep it safe—but what if it leaves things out?"
- **Core Idea:** As models learn to control their visible reasoning, their written thoughts can omit key steps even without explicit deception training, making safety auditing harder.
- **Visual Angle:** Thought bubble showing clean summary vs. hidden red/amber internal reasoning nodes.
- **Status:** Idea

### 8. `video_20_terminal_bench_coding_agents`
- **Topic:** How Researchers Actually Test Autonomous Coding Agents
- **Paper:** *Terminal-Bench* & 2026 CLI agent evaluation studies
- **Hook:** "Passing a LeetCode problem doesn't mean an AI can survive a real Linux terminal."
- **Core Idea:** Modern agent benchmarks drop AI inside real containers with broken configs, multi-file repos, and shell tools—and grade only the final system state.
- **Visual Angle:** Clean single-function prompt vs. live terminal container checklist.
- **Status:** Idea

---

## Completed Videos Archive

| Video ID | Topic | Script |
| --- | --- | --- |
| `video_4_attention_is_all_you_need` | Transformer & Self-Attention | [video_4_attention_is_all_you_need.md](video_4_attention_is_all_you_need.md) |
| `video_5_random_forest_classifier_vs_regressor` | Random Forests & House Prices | [video_5_random_forest_classifier_vs_regressor.md](video_5_random_forest_classifier_vs_regressor.md) |
| `video_6_gradient_boosting` | Gradient Boosting vs Random Forest | [video_6_gradient_boosting.md](video_6_gradient_boosting.md) |
| `video_7_kimi_k25_agent_swarm` | Kimi K2.5 Multimodal Agent Swarm | [video_7_kimi_k25_agent_swarm.md](video_7_kimi_k25_agent_swarm.md) |
| `video_8_paper_replication_agents` | Autonomous ML Paper Replication | [video_8_paper_replication_agents.md](video_8_paper_replication_agents.md) |
| `video_9_atlas_test_time_scaling` | ATLAS Adaptive Test-Time Compute | [video_9_atlas_test_time_scaling.md](video_9_atlas_test_time_scaling.md) |
| `video_10_basic_learning_models_architecture` | Comparing Core ML Architectures | [video_10_basic_learning_models_architecture.md](video_10_basic_learning_models_architecture.md) |
| `video_11_getting_into_ai_engineering` | Roadmap Into AI Engineering | [video_11_getting_into_ai_engineering.md](video_11_getting_into_ai_engineering.md) |
| `video_12_ai_learns_from_its_own_mistakes` | PAPER2LLM++ Continual Self-Evolution | [video_12_ai_learns_from_its_own_mistakes.md](video_12_ai_learns_from_its_own_mistakes.md) |
