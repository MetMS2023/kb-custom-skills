---
name: ai-explainer-video
description: "Generate polished 1080p animated AI explainer videos and AI trend news videos tailored to the user's saved preferences (3-stage review workflow: Outline → Local 1080p Video → Auto-upload to Bilibili & publish to MetMS2023.github.io; mobile-readable animation-first frames with zero transition overlap, English Neural TTS, bilingual EN/ZH subtitles, bright Frame-0 cover + MP4 thumbnail, working/output directory at /Users/chenmouren/Movies/AI-generated-video). Trigger on /ai-explainer-video, or whenever the user asks to generate an AI teaching video, animated mechanism explainer, or AI trend/news video, or upload/publish a finished video to Bilibili and MetMS2023.github.io."
---

# AI Explainer & Trend Video Production Skill

Produce self-contained, 1080p 30fps animated AI videos using an audio-first,
deterministic HTML5 Canvas + Playwright + FFmpeg pipeline, matching the user's
established creative and delivery preferences.

## Saved User Preferences (Defaults)

Always apply these defaults unless the user explicitly overrides them for a specific video:

| Setting | Default Preference |
|---|---|
| **Working & Output Directory** | `/Users/chenmouren/Movies/AI-generated-video` (save final `.mp4` and `.srt` directly here; place per-video build workspaces under `/Users/chenmouren/Movies/AI-generated-video/_builds/<slug>/` and clean up bulky temporary `.wav`/`segments/` after verifying final MP4) |
| **Structure** | Single cohesive video (`single_combined`) rather than splitting closely related sub-topics |
| **Duration** | **3–5 minutes** (target **~4 min** for trend news briefs; **4–5 min** for mechanism explainers) |
| **Audience & Depth** | **Intuitive-first** (`intuitive_first`): accessible to non-AI-specialist viewers following AI developments; strong everyday metaphors, live animated comparisons, minimal formulas |
| **Voiceover & Audio** | **English Neural TTS** (`edge-tts`, voice `en-US-AndrewMultilingualNeural`, crisp pace via `atempo` `1.06`–`1.16`) + subtle, low-passed synthesized ambient music bed |
| **Subtitles** | **Bilingual (English primary + Chinese secondary)**: split every cue into **short, punchy phrases** (target **10–16 English words / 16–26 Chinese chars per cue**) so subtitles NEVER shrink on mobile; burned-in bottom dock at **`40px` EN bold white + `36px` ZH semi-bold cyan**, **and** exported companion `.srt` file |
| **Format & Chapters** | `1920×1080` (`16:9` landscape), `30 fps`, H.264 (`yuv420p`, `+faststart`), AAC 48kHz stereo, embedded `FFMETADATA1` chapter markers, **bright Frame-0 title cover card (NO fade-from-black) + embedded MP4 `attached_pic` cover thumbnail** (so iPhone Photos / Finder / AirDrop never show a black thumbnail) |
| **Visual Style by Type** | Choose automatically by topic type (or confirm if ambiguous):<br>• **Mechanism Explainer (`explainer`)**: Dark 3Blue1Brown-inspired tech style (deep indigo-black `#060A14`, glowing cyan/gold/magenta particle flows).<br>• **AI Trend / News Brief (`news`)**: Tech-news magazine dark style (deep ocean navy `#050C17`, aqua `#22D3EE` + warm amber `#F59E0B` `TREND BRIEF` masthead, elapsed timer, editorial comparison cards). |
| **Animation-First & Mobile-Readable Rule** | **NEVER build "PPT slides" or dense desktop dashboards.** Design every 16:9 frame to remain crystal-clear even when shrunk to a **390px-wide iPhone portrait screen**:<br>• **One Focal Subject Per Shot ("一镜一焦点")**: Show ONE giant animated mechanism at a time (cut sequentially from "Old Way" → "New Way" instead of cramming 3–4 panels simultaneously).<br>• **No Sentences Inside Diagrams**: Leave explanatory sentences to narration + subtitles; keep on-screen labels to **1–4 punchy words or big metrics**.<br>• **Hard Minimum Font Sizes (1080p canvas)**: Diagram labels **≥ `28px`** (prefer `30–40px` bold); Hero titles/numbers **`54–110px`**; Subtitles **`40px` EN / `36px` ZH**; Top chapter pill **`22–24px`** (concise).<br>• **Zero Frame Overlap on Transitions**: **NEVER crossfade / double-expose two topics, scenes, or beats on the same frame!** Every transition MUST be strictly mutually exclusive (either a clean **dip-through-background**: outgoing fades `1 → 0` for `t < T`, clean background at `T`, incoming fades `0 → 1` for `t >= T`; or a clean hard cut).<br>• **Truthful Mechanics Only**: Every animation MUST strictly respect verified official papers/docs/benchmarks — **never fabricate mechanics**, and **never scrape/embed copyrighted third-party YouTube/Bilibili clips**. |

## Mandatory 3-Stage Review-Gated Workflow

**NEVER skip stages or auto-upload before the user approves!** Always follow these exact three stages:

1. **Stage 1 · Research & Outline Review** — Research the topic thoroughly and present a clear, structured **video outline** to the user. **STOP and wait for the user to say OK** (or request adjustments) before synthesizing audio or rendering video.
2. **Stage 2 · Local 1080p Video Generation & Review** — Once the outline is approved, generate the full audio, animation previews/QC, and final 1080p MP4 + SRT in `/Users/chenmouren/Movies/AI-generated-video/`. Deliver the local path and **STOP to let the user review the video** before uploading anywhere.
3. **Stage 3 · Automated Bilibili Upload + GitHub Pages Publish** — Only once the user confirms the video is OK and asks to publish, automatically upload the MP4 to Bilibili (reusing `~/.copilot/bili-profile`), capture the new `BV1...` ID, and publish it to `MetMS2023/MetMS2023.github.io` (`ai-videos/videos.js`).

---

## Stage 1: Research & Outline Review (Stop for Approval)
1. **For AI Trend / News videos (`news`)**:
   - Research current coverage across **Bilibili** (public search/view API), **YouTube** (`yt-dlp --flat-playlist` / web search), and **primary papers or technical reports** so every benchmark, figure, and limitation is factual and current.
   - Structure objectively for general audiences:
     1. **News Hook** (surprising contrast / real-world headline)
     2. **Core Concept ("What is it?")** via concrete everyday metaphors
     3. **Key Upgrades vs. Traditional Approaches** (visual side-by-side comparisons + real examples)
     4. **Honest Reality Check** (trade-offs, limitations, why incumbents haven't vanished)
     5. **Future Outlook & Paradigm Verdict** (practical conclusion + memorable closing quote)
2. **For Mechanism Explainers (`explainer`)**:
   - Build a progressive visual story with recurring tangible examples (e.g., classifying an image, resolving a pronoun in a sentence) so abstract concepts feel physical.
3. **Clarify only what's unknown**:
   - Do **not** re-ask already-locked defaults above unless the user mentions changing them.
   - Present a concise scene outline and use `ask_user` only for genuinely ambiguous choices (e.g., topic scope, specific examples/angles to emphasize, or if the user wants to override language/style/duration).

## Stage 2: Local 1080p Video Generation & Review (Stop for Approval)

### Step 2: Audio-First Deterministic Timeline
Always build audio **before** rendering animation frames so visuals stay frame-accurate with narration:
1. Author `script.json` with ordered cues (`id`, `scene`, `chapter_en`, `chapter_zh`, `en`, `zh`, `pause_before`, `pause_after`). Keep each cue concise enough to fit cleanly on 1–2 lines inside the bottom subtitle dock.
2. Synthesize narration with `uv run --with edge-tts --with numpy python3 ...`:
   - Use `en-US-AndrewMultilingualNeural` with bounded concurrency (`asyncio.Semaphore(2)`) and retry backoff to avoid Edge TTS connection resets.
   - Trim leading/trailing silence (`silenceremove`), apply smooth pitch-preserving tempo (`atempo=1.06` to `1.16`), resample to 48kHz stereo PCM.
   - Measure exact clip durations and assemble:
     - `timeline.json` (`fps: 30`, exact `start`/`end`/`cue_end` per cue, `scenes[]`, `total_duration`, `total_frames`)
     - Companion bilingual SRT saved directly to `/Users/chenmouren/Movies/AI-generated-video/<Video-Name>.srt`
     - Mixed `master_audio.m4a` (compressed voice + gentle low-passed ambient chord bed + limiter)

### Step 3: Deterministic 1080p Canvas Animation Engine
Build a self-contained HTML5 Canvas stage (`1920×1080`) driven strictly by `t = frameIdx / 30` (never `Date.now()` or `Math.random()` — use a deterministic hash for particles/snow/stars):
- Reserve clean safe zones:
  - **Top chrome**: `y = 0..76` (full-width progress bar, chapter pill, segment dots / news masthead)
  - **Main visual stage**: `y = 95..865`
  - **Bottom bilingual subtitle dock**: `y = 890..1034` (frosted dark card, auto-fitted single-line EN white + ZH cyan text)
- Use a `drawFittedText` helper that scales font size down automatically if text exceeds `maxWidth`. Never pass raw `\n` into `ctx.fillText()` without splitting into separate lines.
- **Anti-PPT Visual Density**: Keep on-screen labels concise (short labels, live numbers, real token strings, and state tags) instead of multi-sentence text paragraphs or bulleted slides. Drive real state transitions per narration cue so the viewer literally watches the algorithm execute.
- **iPhone / Finder Cover Frame (`t = 0.0s`)**: **NEVER fade in from black at `t = 0`!** Render a crisp, high-contrast **Cover Poster Frame** immediately at Frame 0 (holding ~1.0–1.5s before transitioning cleanly into Scene 1), export that Frame 0 as `cover.jpg`, and embed it as an MP4 `attached_pic` stream during final muxing.
- **Strictly Mutually Exclusive Transitions (ZERO Double-Exposure Overlap)**:
  - **NEVER draw `prevScene` and `activeScene` together on the same frame**, and **NEVER overlap `beatA` fade-out with `beatB` fade-in!**
  - Use a strict **dip-through-background** helper partitioned at exact timestamp boundary `T` (e.g., half-fade `d = 0.14s`):
    - Outgoing beat/scene renders ONLY when `t < T`, with `alpha = 1 - smoothstep(T - d, T, t)` (reaches `0` at `t = T`);
    - Incoming beat/scene renders ONLY when `t >= T`, with `alpha = smoothstep(T, T + d, t)` (starts at `0` at `t = T`);
    - At every frame `t`, assert that **at most 1 scene and 1 beat** draws onto the stage. Only apply a closing fade-to-black during the final `1.0s` of the video.

### Step 4: Keyframe, Font & Zero-Overlap Preview QC (Mandatory Before Full Render)
1. Render 10–19 representative keyframe PNGs across every visual state/phase into `/Users/chenmouren/Movies/AI-generated-video/_builds/<slug>/preview/`.
2. Check pixel statistics (no blank frames), verify Frame 0 cover brightness, **run an automated font-size audit** (ensuring diagram labels stay ≥ `28px` and subtitles stay large), **programmatically verify transition boundaries (`T - 0.05s`, `T`, `T + 0.05s`) render strictly 1 active beat/scene with zero overlap**, and generate a **390px-wide mobile preview strip** before starting the full render.

### Step 5: Parallel 1080p30 Render & Clean Muxing
1. Launch **4 parallel headless Chrome workers** (Playwright using system `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`), each rendering a contiguous frame slice and streaming raw `1920×1080` RGBA frames over a local WebSocket directly to its own `ffmpeg` (`libx264`, `-preset fast`, `-crf 17`–`18`, `-pix_fmt yuv420p`).
2. **Shutdown order (prevents Playwright close hangs)**:
   - Trigger streaming with a fire-and-return JS call (`startStreamChunk`), await the server-side `DONE` event.
   - **First** close `proc.stdin` and await `proc.wait()` so the MP4 segment flushes cleanly.
   - **Then** close the WebSocket server and wrap `browser.close()` in `asyncio.wait_for(..., timeout=8)` so a stalled headless browser shutdown never blocks muxing.
3. Verify each segment's exact packet count with `ffprobe`, concatenate losslessly (`-f concat -c:v copy`), embed `FFMETADATA1` chapters, mux `master_audio.m4a` (`-shortest` on video+audio ONLY), then in a second lossless pass (WITHOUT `-shortest`, so a 1-frame JPEG never truncates the video!) **attach `cover.jpg` as an embedded MP4 thumbnail (`-map 0 -map 1 -c copy -c:v:1 mjpeg -disposition:v:1 attached_pic -movflags +faststart`)**, writing final output to:
   `/Users/chenmouren/Movies/AI-generated-video/<Descriptive-Title>.mp4`
4. Verify the final `.mp4` with `ffprobe` (resolution, 30fps, audio stream, embedded cover stream, duration, chapters), verify Frame 0 is bright/non-black, and confirm no leftover render processes remain.

## Stage 3: Automated Bilibili Upload & GitHub Pages Publishing (After User Approves Video)

Only execute Stage 3 once the user has reviewed the local MP4 and asked to upload/publish it.

### Step 6: Auto-Upload to Bilibili (Playwright Headless-First)
1. **Confirm submission metadata** (Title, concise 30–50 Chinese char Description, Tags, Homepage Category `"explainer"` vs `"news"`) if not already specified by the user.
2. Run the bundled uploader script using the user's isolated persistent profile `~/.copilot/bili-profile` (never touches personal browser cookies; runs silently in `headless=True` so the user can freely use their Mac, and automatically falls back to a visible Chrome window only if the Bilibili `SESSDATA` login expired and needs a QR scan):
   ```bash
   uv run --with playwright python3 ~/.copilot/skills/ai-explainer-video/scripts/bili_upload.py \
     --video "/Users/chenmouren/Movies/AI-generated-video/<Video-Name>.mp4" \
     --title "<中文标题>" \
     --desc "<中文简介>" \
     --tags "人工智能,大模型,..." \
     --partition "人工智能" \
     --declaration "含AI生成内容"
   ```
   - The script uploads the MP4 on `https://member.bilibili.com/platform/upload/video/frame`, sets Title, `创作声明` (`li.bcc-option` → `含AI生成内容`), `分区` (`人工智能`), removes any auto-filled default `MOD` tag before adding tags, fills Description, waits for `上传完成` + Frame-0 auto-cover processing, submits via `立即投稿`, and captures the verified `bvid` (`BV1...`) from `/x/vu/web/add/v3`.
   - Never treat non-`BV1...` strings scraped from page HTML as valid video IDs — always verify the exact `BV1...` returned by the submit API (or Bilibili archive view API).

### Step 7: Auto-Publish to Personal Homepage (`MetMS2023.github.io`)
- **Never commit large `.mp4` binaries** into `MetMS2023/MetMS2023.github.io`.
- Each video uses a single external link (Bilibili or YouTube, never duplicate dual links).
- Update `ai-videos/videos.js` (shared by ZH & EN pages) by prepending the new video entry at index 0 with:
  - `category`: `"explainer"` (原理教学) or `"news"` (动态速递)
  - `date`: `"YYYY-MM-DD"`, `duration`: `"MM:SS"` (matching `ffprobe` duration), `url`: `"https://www.bilibili.com/video/<BV1...>"`
  - `zh: { title, desc }` and `en: { title, desc }`
- Commit & push via GitHub Contents API (`PUT repos/MetMS2023/MetMS2023.github.io/contents/ai-videos/videos.js`) using the `MetMS2023` keyring token (`env -u GH_TOKEN gh auth token --user MetMS2023`) — prefer GitHub API over `git clone/push` when HTTP/2 proxy stalls occur.
- Poll `repos/MetMS2023/MetMS2023.github.io/pages/builds/latest` until `status == "built"` for the new commit SHA, verify the live `https://metms2023.github.io/ai-videos/videos.js` contains the new BV ID, and return both the Bilibili URL and live homepage links to the user.
