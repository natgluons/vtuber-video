# Trending AI Development Topics & Video Ideas

Curated backlog of trending AI/ML research topics for **ExplainThisPaper**.
Every topic below can be produced as either a **45-60 second Short (portrait `1080x1920`)** or a **5-8 minute Long-Form Video (landscape `1920x1080`)**.
Always update this file immediately after each video is finished.

Next available video number: **`video_19`**

---

## Next Video: Pick Your Format (2 Different Idea Options)

### Option A: Recommended for 45-60s Short (Portrait)
**`video_19_overthinking_in_reasoning_models`**: *Why Reasoning Models "Overthink" Simple Questions*
- **Best Format:** 45-60s Short (also expandable to a 5-8 min video exploring adaptive compute controllers and test-time budget scaling)
- **Paper:** Adaptive compute & reasoning budget control research (e.g., *Do NOT Think That Much for 2+3=? On the Overthinking of o1-Like LLMs*, Chen et al.)
- **Hook:** "Why does a reasoning AI spend 800 tokens deciding what two plus three is?"
- **Core Idea:** Long-thinking models waste latency and cost over-verifying easy prompts with redundant branches; adaptive budget controllers dynamically throttle thinking depth based on prompt difficulty.
- **Visual Angle:** Live token counter spiraling wildly on `2 + 3 = ?` vs. adaptive throttle stopping right on the first clean solution.

### Option B: Recommended for 5-8 min Long-Form Video (Landscape)
**`video_19_terminal_bench_coding_agents`**: *How Researchers Actually Test Autonomous Coding Agents (Terminal-Bench)*
- **Best Format:** 5-8 min Landscape Video (deep walkthrough of realistic CLI container evaluation, multi-file tasks, failure modes, and agent leaderboards; also condensable to a 45-60s Short)
- **Paper:** *Terminal-Bench* & 2026 CLI coding-agent evaluation studies
- **Hook:** "Passing a LeetCode problem does not mean an AI can survive a real Linux terminal."
- **Core Idea:** Explores why static single-function coding benchmarks fail to measure real software engineering, how Terminal-Bench drops coding agents inside real Docker containers with broken configs and multi-file repos, and what separates agents that actually fix systems from agents that hallucinate commands.
- **Visual Angle:** Clean LeetCode prompt vs. live multi-file Linux container architecture, task failure breakdown charts, and agent workflow comparisons.

---

## More Backlog Ideas (Adaptable to Shorts or 5-8 min Videos)

### For Quick 45-60s Shorts (Single Punchy Insight)

1. **`speculative_tool_calling_agents`**: *Making AI Agents Faster by Predicting Tool Calls Before They Finish*
   - **Paper:** Speculative tool execution & parallel action-planning benchmarks for LLM agents
   - **Hook:** "Why do AI agents sit idle waiting for every single API call to finish one by one?"
   - **Core Idea:** Speculatively pre-fetching likely tool calls and verifying dependencies cuts multi-step agent wall-clock latency without breaking correctness.

2. **`latent_space_reasoning_coconut`**: *Can AI Think Without Writing Words? (Continuous Latent Reasoning)*
   - **Paper:** *Training Large Language Models to Reason in a Continuous Latent Space* (Coconut, Meta FAIR)
   - **Hook:** "Why do AI models have to think in English words instead of raw hidden states?"
   - **Core Idea:** Passing hidden states directly back as input lets models represent multiple reasoning paths simultaneously in continuous space instead of committing early to one word.

### For Deeper 5-8 min Landscape Videos (Multi-Step Architecture / Research Deep Dive)

3. **`kv_cache_retention_long_context`**: *Reversing the Matthew Split in KV-Cache Memory*
   - **Paper:** *Reversing the Matthew Split in KV Retention* (NeurIPS 2026)
   - **Hook:** "Why do long-context LLMs forget the exact detail you buried in the middle?"
   - **Core Idea:** Explores how key-value cache eviction creates a "rich-get-richer" attention bias that starves critical tokens, and how rebalancing KV retention unlocks scalable long-horizon retrieval.

4. **`ramulus_autonomous_research_agents`**: *Multi-Agent Systems That Run End-to-End Scientific Research*
   - **Paper:** Late-2026 closed-loop multi-agent research frameworks (e.g., *Ramulus*)
   - **Hook:** "Can a team of AI agents go from a blank research idea all the way to verified experimental results?"
   - **Core Idea:** Breaks down how specialized planner, coder, experimenter, and reviewer agents coordinate across long horizons, where human oversight is still critical, and what closed-loop benchmarks reveal.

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
| `video_16_hidden_chain_of_thought_safety` | Long-form (Landscape) | Controllable Chains of Thought & Monitorability | [video_16_hidden_chain_of_thought_safety.md](video_16_hidden_chain_of_thought_safety.md) |
| `video_17_diffusion_speculative_decoding` | Short | DFlash Block Diffusion Speculative Decoding | [video_17_diffusion_speculative_decoding.md](video_17_diffusion_speculative_decoding.md) |
| `video_18_vector_policy_optimization` | Short | Vector Policy Optimization (MIT) | [video_18_vector_policy_optimization.md](video_18_vector_policy_optimization.md) |
