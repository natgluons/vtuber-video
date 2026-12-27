# Video 18: Vector Policy Optimization

Title: When AI tries 10 times, why does it repeat the same mistake 9 times?

Description:
- Paper: Vector Policy Optimization: Training for Diversity Improves Test-Time Search
- Authors: Ryan Bahlous-Boldi, Isha Puri, Idan Shenfeld, Akarsh Kumar, Mehul Damani, Sebastian Risi, Omar Khattab, Zhang-Wei Hong, Pulkit Agrawal (MIT)
- Link: https://arxiv.org/abs/2605.22817

Other info:
- ID: video_18_vector_policy_optimization
- Format: Shorts (45-60 seconds, Portrait 1080x1920, 9:16)
- Voice: Default Deep Female English (en-US-AvaMultilingualNeural, --pitch="-14Hz" --rate="+0%")

---

## Full Narration Script

When an AI tries ten times, why does it make the exact same mistake nine times?

Standard reinforcement learning like GRPO scores every answer with one single number. That collapses the model into one narrow habit, so extra tries just repeat near duplicates.

MIT researchers introduced Vector Policy Optimization, or VPO. Instead of crushing feedback into one scalar score, VPO keeps rewards as a full vector, like separate unit tests or criteria. Using randomized reward weightings, it trains the model to generate genuinely diverse strategies instead of clones.

On coding benchmarks like LiveCodeBench, VPO matches GRPO using three to ten times fewer samples, and solves hard search problems scalar models miss completely.

The full paper is linked in the description. Click subscribe to follow ExplainThisPaper for more simple AI and machine learning breakdowns.

---

## Beat-by-Beat Visual & VTuber Direction

| Beat | Focus | Synced Dynamic Visual Stage (1080x1920 + burned-in subtitles) | VTuber Presence & Expressions |
| --- | --- | --- | --- |
| **1. Hook** | 10 tries, 9 identical mistakes | Animated 10-attempt grid ticking live on cue ("tries ten times" -> 10 slots light up; "same mistake nine times" -> 9 identical red X clones flash!) | Large CENTERED avatar (lively shakey bounce; brief `surprised` flash -> `neutral` 7-viseme + brief `thinking` accent), glides OUT at beat end |
| **2. Scalar RL Collapse** | GRPO single scalar score collapses diversity | Live animated funnel crushing multi-criteria feedback into 1 scalar number on cue ("GRPO", "one single number"), then pulsing arrows collapsing into one narrow rut ("collapses", "repeat near duplicates") | Smaller bottom-right avatar (lively sway, `neutral` 7-viseme + brief `thinking` beat & punchy head-shake on "repeat near duplicates"), glides OUT for Beat 3 |
| **3. VPO Vector Rewards** | Full vector rewards + randomized weightings -> diverse strategies | Full-screen active pipeline synced to words: Vector reward bars (`Test 1..4`) pulse live on "full vector", randomized weight sliders shift dynamically on "randomized reward weightings", and 4 distinct color-coded branching strategies fan out cleanly on "genuinely diverse strategies" | OFF (full-screen active animation focus) |
| **4. Live Pass@k & Sample Efficiency Graph** | LiveCodeBench: 3x-10x fewer samples + solves hard search tasks | Full-screen live animated `pass@k` scaling curve + live search-tree race: GRPO flattens early, VPO rockets higher on "three to ten times fewer samples" with glowing `3x-10x` efficiency gap arrow, and hard search node turns green on "solves hard search problems" | OFF (full-screen live graph focus) |
| **5. Outro & Subscribe** | Paper card (`arXiv:2605.22817`) + Subscribe at -5s | Clean paper card + animated red Subscribe button revealing 5 seconds before the end | Smaller bottom-right avatar returns (warm greeting smile -> lively `neutral` 7-viseme speaking -> quick upbeat smile on Subscribe -> `happy_closed` after speech finishes) |

---

## Caption / Minutes Breakdown

```srt
1
00:00:00,075 --> 00:00:01,608
When an AI tries ten

2
00:00:01,638 --> 00:00:02,188
times,

3
00:00:02,688 --> 00:00:03,758
why does it
make the exact

4
00:00:03,788 --> 00:00:05,450
same mistake
nine times?

5
00:00:06,240 --> 00:00:08,797
Standard reinforcement
learning like GRPO

6
00:00:08,827 --> 00:00:11,035
scores every
answer with one

7
00:00:11,064 --> 00:00:11,802
single number.

8
00:00:12,190 --> 00:00:13,447
That collapses
the model

9
00:00:13,477 --> 00:00:14,764
into one
narrow habit,

10
00:00:15,014 --> 00:00:16,722
so extra tries
just repeat

11
00:00:16,752 --> 00:00:17,614
near duplicates.

12
00:00:18,366 --> 00:00:20,386
MIT researchers
introduced Vector

13
00:00:20,416 --> 00:00:21,674
Policy Optimization,

14
00:00:21,704 --> 00:00:22,642
or VPO.

15
00:00:23,016 --> 00:00:24,349
Instead of
crushing feedback

16
00:00:24,379 --> 00:00:25,742
into one
scalar score,

17
00:00:26,154 --> 00:00:27,961
VPO keeps
rewards as a full

18
00:00:27,992 --> 00:00:29,324
vector, like
separate unit

19
00:00:29,354 --> 00:00:30,792
tests or criteria.

20
00:00:31,192 --> 00:00:33,029
Using randomized
reward weightings,

21
00:00:33,492 --> 00:00:35,074
it trains the
model to generate

22
00:00:35,104 --> 00:00:37,099
genuinely diverse
strategies instead

23
00:00:37,129 --> 00:00:37,866
of clones.

24
00:00:38,619 --> 00:00:40,832
On coding benchmarks
like LiveCodeBench,

25
00:00:41,306 --> 00:00:43,689
VPO matches
GRPO using three

26
00:00:43,719 --> 00:00:45,156
to ten times
fewer samples,

27
00:00:45,532 --> 00:00:47,176
and solves hard
search problems

28
00:00:47,206 --> 00:00:49,032
scalar models
miss completely.

29
00:00:49,812 --> 00:00:51,294
The full paper
is linked

30
00:00:51,324 --> 00:00:52,162
in the description.

31
00:00:52,550 --> 00:00:54,007
Click subscribe
to follow

32
00:00:54,037 --> 00:00:55,694
ExplainThisPaper
for more simple

33
00:00:55,724 --> 00:00:57,924
AI and machine
learning breakdowns.
```
