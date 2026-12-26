# Video 13: Recursive Language Models

Title: What if an AI could read one hundred times more text than its context window allows?

Description:
- Paper: Recursive Language Models
- Authors: Alex L. Zhang, Tim Kraska, Omar Khattab (MIT CSAIL)
- Link: https://arxiv.org/abs/2512.24601

Other info:
- ID: video_13_recursive_language_models
- Format: Shorts (45–60 seconds, Portrait 1080x1920, 9:16)
- Voice: Default Deep Female English (en-US-AvaMultilingualNeural, --pitch="-14Hz" --rate="+0%")

---

## Full Narration Script

What if an AI could read one hundred times more text than its context window allows?

Normally, when you feed a language model millions of words, its memory degrades and accuracy drops fast. Bigger prompts alone do not fix this.

MIT researchers introduced Recursive Language Models. Instead of stuffing everything into one prompt, the model keeps the giant text outside, inside a Python environment.

Then it writes code to search, filter, and slice only the pieces it needs—recursively calling copies of itself on each chunk before merging the answers.

In tests, this scaled up to one hundred times beyond native context limits and beat standard models at similar cost.

The full paper is linked in the description. Click subscribe to follow ExplainThisPaper for more simple AI and machine learning breakdowns.

---

## Beat-by-Beat Visual & VTuber Direction

| Beat | Est. Time | Narration | Visual (Manim — Upper/Mid Zone) | VTuber Expression & Motion |
| --- | --- | --- | --- | --- |
| **1. Hook** | 0:00–0:06 | What if an AI could read one hundred times more text than its context window allows? | Bold title card: **`100× Context`** with a glowing bar bursting past a context window limit frame | `[surprised]` → `[happy]`, energetic slight lean-in & nod |
| **2. Problem** | 0:06–0:16 | Normally, when you feed a language model millions of words, its memory degrades and accuracy drops fast. Bigger prompts alone do not fix this. | Context window box overflowing with red warning tokens; accuracy gauge dropping | `[thinking]` → `[head_shake]` on *"Bigger prompts alone do not fix this"* |
| **3. Core Idea** | 0:16–0:26 | MIT researchers introduced Recursive Language Models. Instead of stuffing everything into one prompt, the model keeps the giant text outside, inside a Python environment. | Split diagram: small clean **LLM** box connected to an external **Python REPL** block storing a huge document archive | `[neutral]` → `[nod]` on *"Recursive Language Models"*, steady talking bob |
| **4. Mechanism** | 0:26–0:37 | Then it writes code to search, filter, and slice only the pieces it needs—recursively calling copies of itself on each chunk before merging the answers. | Code query arrows slicing 3 highlighted snippets → branching to 3 mini **Sub-LLM** nodes → converging into one **Final Answer** | `[thinking]` → `[happy]`, subtle rhythmic nods per step |
| **5. Results** | 0:37–0:46 | In tests, this scaled up to one hundred times beyond native context limits and beat standard models at similar cost. | Comparison bars: **Standard LLM** (capped) vs. **RLM** (`100×` context scale + higher accuracy badge, similar cost) | `[surprised]` → `[happy]`, confident nod |
| **6. Outro & CTA** | 0:46–0:55 | The full paper is linked in the description. Click subscribe to follow ExplainThisPaper for more simple AI and machine learning breakdowns. | Paper reference card (`Recursive Language Models`, Zhang et al., `arXiv:2512.24601`); animated **Subscribe** button appears **5 seconds before the end** | `[happy]`, warm smile & friendly nod |

---

## Caption / Minutes Breakdown

```srt
1
00:00:00,050 --> 00:00:00,982
What if
an AI could

2
00:00:01,012 --> 00:00:02,320
read one hundred
times more

3
00:00:02,350 --> 00:00:04,660
text than its context
window allows?

4
00:00:05,252 --> 00:00:06,772
Normally,
when you feed

5
00:00:06,802 --> 00:00:08,836
a language model
millions of words,

6
00:00:09,214 --> 00:00:11,147
its memory
degrades and accuracy

7
00:00:11,176 --> 00:00:12,124
drops fast.

8
00:00:12,476 --> 00:00:13,747
Bigger prompts
alone do

9
00:00:13,776 --> 00:00:14,812
not fix this.

10
00:00:15,395 --> 00:00:18,930
MIT researchers introduced
Recursive Language Models.

11
00:00:19,245 --> 00:00:20,690
Instead of stuffing
everything

12
00:00:20,720 --> 00:00:22,665
into one
prompt, the model

13
00:00:22,695 --> 00:00:24,392
keeps the giant
text outside,

14
00:00:24,720 --> 00:00:26,492
inside a Python
environment.

15
00:00:27,063 --> 00:00:28,623
Then it writes
code to search,

16
00:00:28,926 --> 00:00:30,273
filter, and slice

17
00:00:30,338 --> 00:00:31,660
only the
pieces it needs,

18
00:00:32,088 --> 00:00:34,033
recursively calling
copies of itself

19
00:00:34,063 --> 00:00:35,283
on each
chunk before

20
00:00:35,313 --> 00:00:36,373
merging the answers.

21
00:00:37,004 --> 00:00:38,612
In tests,
this scaled

22
00:00:38,642 --> 00:00:39,874
up to one
hundred times

23
00:00:39,904 --> 00:00:42,074
beyond native context
limits and beat

24
00:00:42,104 --> 00:00:44,214
standard
models at similar cost.

25
00:00:44,832 --> 00:00:45,702
The full paper

26
00:00:45,732 --> 00:00:47,242
is linked
in the description.

27
00:00:47,570 --> 00:00:49,964
Click subscribe to follow
ExplainThisPaper

28
00:00:49,994 --> 00:00:51,927
for more simple
AI and machine

29
00:00:51,957 --> 00:00:53,004
learning breakdowns.
```
