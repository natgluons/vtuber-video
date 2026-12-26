# Trending AI Development Topics & Video Ideas

Curated backlog of trending AI/ML research topics for **ExplainThisPaper**.
Every topic below can be produced as either a **45–60 second Short (portrait `1080x1920`)** or a **5–8 minute Long-Form Video (landscape `1920x1080`)**.
Always update this file immediately after each video is finished.

Next available video number: **`video_16`**

---

## Next Video — Pick Your Format (2 Different Idea Options)

### Option A — Recommended for 45–60s Short (Portrait)
**`video_16_diffusion_speculative_decoding`** — *DFlash: Making LLMs 5× Faster With Diffusion Drafting*
- **Best Format:** 45–60s Short (also expandable to a 5–8 min video if you want to dive into diffusion math & KV-cache mechanics)
- **Paper:** *DFlash: Diffusion-Based Speculative Decoding* (UC San Diego)
- **Hook:** "LLMs write one word at a time. What if they drafted whole blocks at once?"
- **Core Idea:** Instead of slow token-by-token generation, a tiny diffusion model drafts entire chunks in parallel, and the large target LLM verifies them in a single forward pass—achieving up to ~5× faster decoding with identical output quality.
- **Visual Angle:** Slow token-by-token dominoes vs. parallel block-drafting + green verification checkmarks.

### Option B — Recommended for 5–8 min Long-Form Video (Landscape)
**`video_16_hidden_chain_of_thought_safety`** — *Can AI Hide What It's Really Thinking in Its Chain of Thought?*
- **Best Format:** 5–8 min Landscape Video (deep dive into reasoning faithfulness, safety auditing, and formal verification; also condensable to a 45–60s Short)
- **Paper:** *Controllable Chains of Thought Can Reveal Less, Even Without Evasion Training* (2026 arXiv)
- **Hook:** "We read an AI's chain of thought to keep it safe—but what if it quietly leaves key steps out?"
- **Core Idea:** Walks through why readable reasoning traces can become unfaithful as models learn to control their visible thoughts—even without deliberate evasion training—what auditing benchmarks expose, and why labs are combining chain-of-thought monitoring with formal verification tools like Lean 4.
- **Visual Angle:** Visible thought trace vs. hidden internal reasoning nodes, faithfulness evaluation graphs, and human-auditor vs. automated formal-verifier comparisons.

---

## More Backlog Ideas (Adaptable to Shorts or 5–8 min Videos)

### For Quick 45–60s Shorts (Single Punchy Insight)

1. **`vector_policy_optimization`** — *Teaching AI to Think in Diverse Paths (Not Repeat the Same Guess)*
   - **Paper:** *Vector Policy Optimization: Training for Diversity Improves Test-Time Search* — Bahlous-Boldi et al.
   - **Hook:** "When an AI tries 10 times, why does it make the exact same mistake 9 times?"
   - **Core Idea:** Standard RL collapses outputs into one narrow style; training policies for trajectory diversity makes test-time tree search dramatically more effective.

2. **`overthinking_in_reasoning_models`** — *Why Reasoning Models "Overthink" Simple Questions*
   - **Paper:** 2026 adaptive compute & test-time budget control research (e.g., *AgileThinker* / adaptive reasoning budgets)
   - **Hook:** "Why does a reasoning AI spend 800 tokens deciding what two plus two is?"
   - **Core Idea:** Long-thinking models waste latency and cost over-verifying easy prompts; adaptive controllers dynamically throttle thinking depth based on difficulty.

### For Deeper 5–8 min Landscape Videos (Multi-Step Architecture / Research Deep Dive)

3. **`terminal_bench_coding_agents`** — *How Researchers Actually Test Autonomous Coding Agents*
   - **Paper:** *Terminal-Bench* & 2026 CLI agent evaluation studies
   - **Hook:** "Passing a LeetCode problem doesn't mean an AI can survive a real Linux terminal."
   - **Core Idea:** Walkthrough of how modern coding-agent benchmarks test multi-file repos, broken configs, and live shell containers—grading final system state rather than single-function outputs.

4. **`kv_cache_retention_long_context`** — *Reversing the Matthew Split in KV-Cache Memory*
   - **Paper:** *Reversing the Matthew Split in KV Retention* (NeurIPS 2026)
   - **Hook:** "Why do long-context LLMs forget the exact detail you buried in the middle?"
   - **Core Idea:** Explores how key-value cache eviction creates a "rich-get-richer" attention bias that starves critical tokens, and how rebalancing KV retention unlocks scalable long-horizon retrieval.

---

## Completed Videos Archive

| Video ID | Format | Topic | Script |
| --- | --- | --- | --- |
| `video_4_attention_is_all_you_need` | Short | Transformer & Self-Attention | [video_4_attention_is_all_you_need.md](video_4_attention_is_all_you_need.md) |
| `video_5_random_forest_classifier_vs_regressor` | Short | Random Forests & House Prices | [video_5_random_forest_classifier_vs_regressor.md](video_5_random_forest_classifier_vs_regressor.md) |
| `video_6_gradient_boosting` | Short | Gradient Boosting vs Random Forest | [video_6_gradient_boosting.md](video_6_gradient_boosting.md) |
| `video_7_kimi_k25_agent_swarm` | Short | Kimi K2.5 Multimodal Agent Swarm | [video_7_kimi_k25_agent_swarm.md](video_7_kimi_k25_agent_swarm.md) |
| `video_8_paper_replication_agents` | Short | Autonomous ML Paper Replication | [video_8_paper_replication_agents.md](video_8_paper_replication_agents.md) |
| `video_9_atlas_test_time_scaling` | Short | ATLAS Adaptive Test-Time Compute | [video_9_atlas_test_time_scaling.md](video_9_atlas_test_time_scaling.md) |
| `video_10_basic_learning_models_architecture` | Long-form (Landscape) | Comparing Core ML Architectures | [video_10_basic_learning_models_architecture.md](video_10_basic_learning_models_architecture.md) |
| `video_11_getting_into_ai_engineering` | Short | Roadmap Into AI Engineering | [video_11_getting_into_ai_engineering.md](video_11_getting_into_ai_engineering.md) |
| `video_12_ai_learns_from_its_own_mistakes` | Short | PAPER2LLM++ Continual Self-Evolution | [video_12_ai_learns_from_its_own_mistakes.md](video_12_ai_learns_from_its_own_mistakes.md) |
| `video_13_recursive_language_models` | Short | Recursive Language Models (MIT CSAIL) | [video_13_recursive_language_models.md](video_13_recursive_language_models.md) |
| `video_14_parallel_agent_teams` | Short | Parallel Agent Teams (Test-Time Scaling) | [video_14_parallel_agent_teams.md](video_14_parallel_agent_teams.md) |
| `video_15_llm_agent_verification_gap` | Long-form (Landscape) | Context Ceiling & Verification Gap in LLM Agents | [video_15_llm_agent_verification_gap.md](video_15_llm_agent_verification_gap.md) |
