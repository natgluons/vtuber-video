# Video 8: Can AI Agents Replicate ML Papers?

- **ID:** `video_8_paper_replication_agents`
- **Topic:** Evidence-backed autonomous ML paper replication
- **Paper:** Coding-agents can replicate scientific machine learning papers — Atharva Hans, Ilias Bilionis
- **Link:** https://arxiv.org/abs/2607.02134
- **Status:** Completed

## Script

A coding agent can already read a machine learning paper, write code, run experiments, and produce a report. But that does not mean the paper was actually replicated.

The problem is evidence. A paper can contain many computational claims, and each claim needs a method, a run, a comparison, and proof that the result belongs in the final report.

This paper introduces Paper-replication, a workflow that turns each selected paper claim into a target the agent must prove with recorded evidence.

The clever part is that progress lives in workspace files, not in the agent's final message. The workspace records targets, assumptions, runs, provenance, and comparison evidence.

Then validation checks decide whether the evidence is enough. A generated figure alone does not count unless it is linked to the claim, the method, the run, and the comparison.

In their test, the workflow ran twelve independent replications across four scientific machine learning papers, and all one hundred fifty eight recorded targets were matched with report coverage.

If you'd like to explore the research yourself, read more at arxiv.org. The full paper is linked in the description.
