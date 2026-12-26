# Video 13: Recursive Language Models

- **ID:** `video_13_recursive_language_models`
- **Format:** Shorts (45–60 seconds, Portrait `1080x1920`, 9:16)
- **Voice:** Default Deep Female English (`en-US-AvaMultilingualNeural`, `--pitch="-14Hz" --rate="+0%"`)
- **Paper:** Recursive Language Models
- **Authors:** Alex L. Zhang, Tim Kraska, Omar Khattab (MIT CSAIL)
- **Link:** https://arxiv.org/abs/2512.24601
- **Word Count:** 131 words (~53–55 seconds estimated)
- **Status:** Scripted (ready for audio + video generation)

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

*(To be appended automatically once `audio/video_13_recursive_language_models.wav` and `subtitles/video_13_recursive_language_models.srt` are generated.)*
