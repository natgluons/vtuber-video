# Video 19: Overthinking in Reasoning Models

Title: Why did a reasoning AI spend 901 tokens just to solve 2 + 3?

Description:
- Paper: Do NOT Think That Much for 2+3=? On the Overthinking of o1-Like LLMs
- Authors: Xingyu Chen, Jiahao Xu, Tian Liang, Zhiwei He, Jianhui Pang, Dian Yu, Linfeng Song, Qiuzhi Liu, Mengfei Zhou, Zhuosheng Zhang, Rui Wang, Zhaopeng Tu, Haitao Mi, Dong Yu (Tencent AI Lab & Shanghai Jiao Tong University)
- Link: https://arxiv.org/abs/2412.21187

Other info:
- ID: video_19_overthinking_in_reasoning_models
- Format: Shorts (45-60 seconds, Portrait 1080x1920, 9:16)
- Voice: Default Deep Female English (en-US-AvaMultilingualNeural, --pitch="-14Hz" --rate="+0%")

---

## Full Narration Script

Why did a reasoning AI spend nine hundred and one tokens just to solve two plus three?

Researchers from Tencent AI Lab and Shanghai Jiao Tong University discovered a costly quirk in reasoning models called overthinking. When they asked QwQ-32B what two plus three equals, it got five right away, yet kept second-guessing itself across thirteen redundant solutions.

The team solved this with First-Correct Simplification. First, they sample multiple reasoning traces and extract only the first complete, correct solution. Next, they fine-tune the model using preference optimization to prefer concise, direct reasoning over endless loops.

On MATH500, this cut wasted tokens by forty eight point six percent while keeping accuracy completely intact.

The full paper is linked in the description. Click subscribe to follow ExplainThisPaper for more simple AI and machine learning breakdowns.

---

## Beat-by-Beat Visual & VTuber Direction

| Beat | Focus | Synced Dynamic Visual Stage (1080x1920 + burned-in subtitles) | VTuber Presence & Expressions |
| --- | --- | --- | --- |
| **1. Hook** | 901 tokens just to solve 2 + 3 | Prompt card (`2 + 3 = ?`) with live token counter skyrocketing to `901 TOKENS` right on cue | Zoomed-in CENTERED avatar (`760px`), NO talking lip-sync: `surprised` (shocked) -> `confused_closed` -> `questioning_closed`, then glides OUT |
| **2. Overthinking Problem** | QwQ-32B gets 5 right away, then loops 13 redundant solutions | Kinetic `"OVERTHINKING"` badge + live animated thought loop showing Round 1 (`= 5` green check) followed by Rounds 2..13 endlessly second-guessing on cue | Smaller bottom-right avatar starts cleanly in `neutral` 7-viseme talking lip-sync + brief `confused` / `thinking` accent & punchy head-shake, then glides OUT |
| **3. First-Correct Simplification** | Kinetic term intro -> trim after 1st correct solution -> preference tuning | Phase 3A: Giant stacked kinetic words (`FIRST-CORRECT` -> `SIMPLIFICATION`) with centered talking avatar -> avatar glides OUT and title docks to top; Phase 3B: Full-screen animated scissors slicing away loops 2..13 + preference optimization bars favoring concise answers | Centered talking avatar for term intro -> OFF for full-screen active pipeline |
| **4. MATH500 Results Graph** | 48.6% fewer tokens with accuracy completely intact | Full-screen live animated dual chart synced to speech: Token Usage bar shrinking live by `-48.6%` right on cue + Accuracy gauge holding steady (`INTACT`) with active live token-speed meter | OFF (full-screen live graph focus) |
| **5. Outro & Subscribe** | Paper card (`arXiv:2412.21187`) + Subscribe at -5s | Clean paper card + animated red Subscribe button revealing 5 seconds before the end | Smaller bottom-right avatar returns in `neutral` 7-viseme talking lip-sync + short smile on Subscribe -> `happy_closed` after speech finishes |
