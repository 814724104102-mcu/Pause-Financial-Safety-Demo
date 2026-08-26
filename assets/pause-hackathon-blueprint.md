# Pause — A Real-Time Financial Cognitive Firewall
**Idea, design & Antigravity build guide**

---

## Why not just polish FinSafe AI as-is

Read closely, this brief is quietly criticizing exactly what a "personalized training + gamified simulations" app is: it opens by dismissing "generic... same information to everyone" programs, then spends three paragraphs arguing that awareness training itself is the wrong shape of solution — because threats hit people *mid-decision*, scams *evolve past whatever they were trained on*, and users *won't sustain active learning*. A judge scoring against this rubric will mark down anything that is still, underneath, a course with better UX.

So the move isn't to make FinSafe AI's training nicer — it's to keep the parts you already built (risk-scoring engine, scam-message analyzer, fraud-simulation content, gamification) and wrap them in a new layer that acts **at the moment of decision**, not before or after it. That's what's below.

---

## Part 1 — The Idea

**Pause** is a real-time financial cognitive firewall that sits at the exact moment someone is about to click, pay, scan, or answer — reads the psychological pressure behind the request, compares it against *that person's own* normal behaviour, and inserts exactly the right amount of friction (from a quiet flag to a hard stop plus a call to someone they trust) before money moves.

### How it maps to the brief

| Challenge in the problem statement | How Pause answers it |
|---|---|
| Generic programs treat every user the same | A **Behavioural Baseline Profile** defines "normal" per person — so the same message can be low-risk for one user and high-risk for another |
| Threats happen while messaging, clicking, scanning, paying, calling — not in a course | Pause lives **inside those exact surfaces** (a Guardian Overlay on the message/payment/call itself), not in a separate app you open to learn |
| New scam, same psychology | The **Manipulation Fingerprinting Engine** tags the *technique* (urgency, fear, authority, greed, trust, social proof, curiosity — the brief's own words), not the story. A pretext nobody has seen still trips the same tags |
| People won't sustain quizzes/courses | **Ambient micro-lessons** ride inside real interventions — the intervention *is* the lesson, no separate session required |
| Personalization vs. privacy | Baseline + scoring are computed and stored **on-device**; only abstract risk scores are ever produced, never raw message content, and nothing leaves the device in the MVP at all |
| Not every situation is equally dangerous (warning fatigue vs. under-protection) | A single **Contextual Decision Risk Score (CDRS)** calibrates five friction tiers by value, reversibility, novelty and confidence — trivial stuff stays silent, only genuinely dangerous moments get a hard stop |

### Honesty check
I searched to make sure "Pause" isn't already a scam-safety brand (it isn't — "Prahari," which I considered first, is already used by several Indian cyber-cells and police apps, so I dropped it). I'm not claiming real-time OS-level interception of actual SMS/UPI apps, or a live cross-user threat-sharing network, are things you can build in a hackathon — they aren't. Pitch those as architecture/roadmap slides, not live demo. What *is* fully buildable and demoable is a self-contained simulated environment that shows the mechanism end-to-end flawlessly — see Part 2.

### The five mechanisms
1. **Manipulation Fingerprinting Engine (MFE)** — classifies text/voice against 7 psychological techniques with confidence scores.
2. **Behavioural Baseline Profile (BBP)** — a light, locally-held model of the person's normal amounts, senders, apps, and times.
3. **Contextual Decision Risk Score (CDRS)** — one number combining manipulation confidence, novelty vs. baseline, value/reversibility, and channel trust.
4. **Graduated Friction Engine (GFE)** — maps CDRS to 5 intervention tiers instead of one blunt warning.
5. **Trusted Circle Escalation** — at the highest tier, one tap notifies a pre-chosen family member/contact — this is the emotional core of the pitch (elderly relatives, "digital arrest" calls, etc.).

### CDRS formula (for the pitch deck / judges' technical questions)
```
CDRS = 0.35 × ManipulationConfidence
     + 0.25 × NoveltyVsBaseline
     + 0.25 × ValueReversibility
     + 0.15 × ChannelTrust
```
All four inputs normalized 0–1.

| CDRS range | Tier | UI behaviour |
|---|---|---|
| 0.0 – 0.2 | 0 — Silent log | No interruption; logged to the Protection Timeline only |
| 0.2 – 0.4 | 1 — Ambient badge | Small non-blocking tag near the message/link |
| 0.4 – 0.6 | 2 — Explain interstitial | Slide-up card: technique tags shown, Continue/Stop choice |
| 0.6 – 0.8 | 3 — Cooldown + verify | Mandatory timer, "verify via official channel" prompt, optional trusted-contact loop-in |
| 0.8 – 1.0 | 4 — Hard block + escalate | Action blocked, typed confirmation required to override, trusted contact auto-notified |

### Manipulation taxonomy (matches the brief's own list)
Urgency · Fear · Authority · Greed / too-good-to-be-true · Trust / familiarity spoofing · Social proof · Curiosity.

Build the MFE as a **deterministic, on-device rule engine** (weighted lexicon + structural heuristics: countdown language, OTP/PIN requests, mismatched sender vs. claimed brand, "move to another app," unfamiliar UPI handle, amount far outside the user's norm). This is a *design choice, not a shortcut*: it's instant, explainable, and has zero network dependency — which is exactly what "runs without flaw" requires on a hackathon wifi. Frame it to judges as the offline-first tier of the engine, with a stretch "Deep Scan" mode that calls a real LLM for ambiguous cases if time/network allow, falling back silently to the rule engine if the call fails or is slow.

If your existing FinSafe AI scam-message analyzer is already doing something like this, reuse it directly as the MFE's core — don't rebuild it.

---

## Part 2 — What actually gets built

**MVP (must work flawlessly, this is what you demo):**
- Simulated "device" with 5 tabs: Messages, Browser, Pay (UPI-style), Calls, Scan (QR)
- MFE + BBP + CDRS engine, fully client-side, unit-tested
- Guardian Overlay with all 5 friction tiers
- "Guardian Brain" side panel (live reasoning view, see Part 3)
- 5–6 pre-scripted attack scenarios, one-click triggerable
- Protection Timeline (ambient learning log)
- Trusted Circle screen (mocked notify action)
- Judge Control Deck for flawless live triggering

**Stretch (only if MVP is rock-solid with time to spare):**
- "Paste any message" live analyzer using the MFE on arbitrary judge-supplied text
- Lightweight gamification strip reusing FinSafe AI's existing badge/XP system
- Optional real LLM "Deep Scan" call with graceful fallback

**Mocked-for-story only (present as a roadmap slide, do not attempt to build):**
- Community Pattern Mesh (federated, privacy-preserving threat-pattern sharing across users)
- Real OS-level SMS/UPI/call interception
- Real bank/telecom integration

### Suggested stack
React + Vite + TypeScript + TailwindCSS + Framer Motion, 100% client state (React context + localStorage), no backend required for the MVP. Deployable as a static site — one less thing that can break on demo day.

---

## Part 3 — UI/UX design direction

**Mood:** calm authority, not alarmism. Deep indigo/navy base with an electric-teal accent for the "protected/normal" state; amber and red are reserved *only* for tier 3/4, so they still mean something when they appear — the same "avoid warning fatigue" principle the brief asks for, applied to your own UI.

**Type/motion:** one clean sans (Inter/Manrope), generous spacing, no cluttered dashboards. Motion should feel like a heartbeat, not a siren — the Guardian Overlay should slide/breathe in, not flash.

### Screen inventory
1. **10-second onboarding** — no quiz. 3–4 quick chip-taps ("How often do you shop online / use UPI / get investment tips online?") seed the baseline instantly. This *is* the pitch point: no active learning required.
2. **Simulated phone shell** — the "world" where scenarios play: Messages / Browser / Pay / Calls / Scan tabs, seeded with a few benign, ordinary items so it feels alive before any attack fires.
3. **Guardian Overlay** — contextual, tier-appropriate (badge → interstitial → cooldown → block), always shows *which* technique tags were detected in plain words.
4. **Guardian Brain panel** (toggleable side panel — this is the judge wow-factor) — streams the live reasoning: incoming signal → tag detection with confidence bars → baseline comparison chart → CDRS gauge → tier decision, animated as it computes. Lets you show the *consumer* experience and the *engine* simultaneously without judges having to take your word for it.
5. **Protection Timeline** — chronological cards of past interventions, each with a one-line "what technique this was" — the ambient-learning replacement for a course.
6. **Trusted Circle** — add up to 3 contacts; used automatically (mocked) at Tier 4.
7. **Judge Control Deck** — hidden panel (gear icon or keyboard shortcut) listing all scenarios as one-click triggers + a Reset button + a Guardian-Brain-panel visibility toggle. This is what keeps your live demo from ever depending on you typing things correctly on stage.

---

## Part 4 — Antigravity build prompts, step by step

Quick orientation so you use Antigravity well: it has an **Editor view** (hands-on IDE) and a **Manager surface** (spawn/orchestrate agents asynchronously); agents can drive a **built-in browser** to visually verify what they build, and they produce **Artifacts** — plans, screenshots, test recordings. Use that: ask for a plan artifact before code, and ask the agent to browser-verify + screenshot at the end of every phase. Run the prompts below in one continuous session so context carries over; only split into parallel agents (Manager surface) if you want the risk-engine logic and the UI shell built simultaneously by two agents.

Paste each block as its own message, in order, confirming each phase before moving to the next.

**Phase 0 — Kickoff & plan (paste first)**
```
You are building a hackathon prototype called "Pause" — a real-time financial
cognitive firewall. Core idea: at the moment someone is about to click a link,
open a message, make a payment, scan a QR code, or is on a call, Pause reads
the psychological pressure technique being used (urgency, fear, authority,
greed, trust/familiarity, social proof, curiosity), compares the situation to
that person's own normal behaviour, computes a single 0-1 risk score, and
shows exactly the right amount of friction — from silent logging up to a hard
block plus notifying a trusted contact — instead of one blunt warning for
everything.

Constraints:
- React + Vite + TypeScript + TailwindCSS + Framer Motion
- 100% client-side. No backend, no network calls, no external API keys for
  the MVP. All "AI" logic must be a deterministic, explainable rule engine
  (lexicon + structural heuristics), not a live LLM call — this must run
  perfectly with the wifi off.
- State lives in React context + localStorage only.
- Must be deployable as a static site.
- Visual mood: calm authority — deep indigo/navy base, electric-teal accent
  for normal/protected states, amber/red reserved only for the two highest
  risk tiers so they still carry weight when they appear. One clean sans
  typeface. Motion should feel calm and deliberate, never alarmist/flashy.

Before writing any code, produce a plan artifact containing:
1. Component tree and folder structure
2. The core data model (UserBaselineProfile, ScenarioEvent, RiskAssessment,
   TrustedContact)
3. A phased task breakdown matching the phases I'll give you next
Do not start coding until I confirm the plan.
```

**Phase 1 — Design system + app shell**
```
Build the design system and app shell: color tokens, typography scale,
spacing scale, and reusable primitives (Card, Badge, Button, SlideUpPanel,
Toast) matching the mood described earlier. Build the top-level app shell
with routing between: Onboarding, Home/Device Shell, Protection Timeline,
Trusted Circle, and a hidden Judge Control Deck route. Use your browser tool
to open it and screenshot the empty shell before continuing.
```

**Phase 2 — Simulated device shell**
```
Build the simulated "device" — a phone-frame UI with 5 tabs: Messages,
Browser, Pay (UPI-style), Calls, Scan (QR). Seed each tab with a handful of
ordinary, benign items (a couple of real-looking messages, a browsing
history entry, a past payment, a call log entry) so the world feels lived-in
before any scenario runs. No risk logic yet — this phase is just the
container and realistic idle content. Browser-verify each of the 5 tabs and
screenshot them.
```

**Phase 3 — Risk engine (pure logic, unit-tested)**
```
Build the risk engine as a standalone, fully unit-tested TypeScript module,
independent of any UI:
1. ManipulationFingerprintEngine: takes text, returns confidence scores
   (0-1) for each of Urgency, Fear, Authority, Greed, Trust/Familiarity,
   Social Proof, Curiosity, using a weighted lexicon + structural heuristics
   (countdown/deadline language, OTP/PIN requests, mismatched sender vs.
   claimed brand, requests to move to another app or call a number,
   unfamiliar payee handle, ALL-CAPS/exclamation density).
2. BehaviouralBaselineProfile: a mock object representing a user's typical
   transaction amount range, typical senders/contacts, typical apps, typical
   time-of-day activity; a function scoring how novel/deviant a new event is
   against it (0-1).
3. computeCDRS(event): combines
   0.35*manipulationConfidence + 0.25*novelty + 0.25*valueReversibility +
   0.15*channelTrust into one 0-1 score, plus a function mapping that score
   to one of 5 tiers (0.0-0.2, 0.2-0.4, 0.4-0.6, 0.6-0.8, 0.8-1.0).
Write vitest unit tests covering: empty/benign text -> tier 0, high-pressure
text with an unfamiliar high-value payee -> tier 4, and at least 3 more edge
cases. Show me the test output passing before moving on.
```

**Phase 4 — Graduated Friction UI + Guardian Brain panel**
```
Build the 5 friction-tier UI components (silent log = no UI, ambient badge,
explain interstitial with technique tags and Continue/Stop, cooldown timer
with a "verify via official channel" prompt and an optional "loop in a
trusted contact" button, hard block requiring typed confirmation to
override). Then build a toggleable "Guardian Brain" side panel that, whenever
the risk engine runs, animates a live reveal: incoming signal -> detected
technique tags with confidence bars -> baseline comparison -> CDRS gauge ->
final tier decision. Wire a manual trigger button for now (real scenario
wiring comes next phase) so you can browser-verify all 5 tiers and the panel
animation, and screenshot each tier.
```

**Phase 5 — Scenario scripts + Judge Control Deck**
```
Add 6 scripted scenarios as structured data, each with realistic timing
(typing indicators, incoming call ring, a QR "scan" animation) that plays out
in the device shell and feeds the risk engine at the right moment:
1. "KYC Update" - fake bank SMS with a link, urgency+authority -> tier 3
2. "Screen-Share Refund" - fake customer-care call asking to install a
   screen-share app for a refund, authority+trust+urgency -> tier 4
3. "QR Collect Trap" - a QR code framed as "scan to receive money" that is
   actually a payment collect request -> tier 2-3
4. "Guaranteed Returns" - a chat-group investment tip promising guaranteed
   returns, greed+social proof, escalating as amounts increase -> tier 2 then 3
5. "Urgent Legal Call" - a call impersonating an authority claiming legal
   trouble, demanding immediate payment, fear+authority+urgency -> tier 4,
   auto-prompts the Trusted Circle escalation
6. "Task Job Scam" - a Telegram-style job offer asking for an upfront fee,
   greed+urgency -> tier 2
Then build a hidden Judge Control Deck (small gear icon, also reachable via a
keyboard shortcut) listing all 6 scenarios as one-click triggers, a Reset
Demo button that clears all state back to the idle seeded content, and a
toggle for showing/hiding the Guardian Brain panel. Browser-verify by
triggering each scenario end to end and screenshot the final state of each.
```

**Phase 6 — Protection Timeline + light gamification**
```
Build the Protection Timeline screen: a chronological feed of past
interventions, each rendered as a plain-language card ("what happened, what
technique it used, what to watch for next time") built from the scenario
outcomes. Add a small, optional gamification strip (a "Guardian Level" and
streak) that increases when the user handles an intervention well — keep it
light, it's a supplement, not the main mechanic.
```

**Phase 7 — Trusted Circle + onboarding**
```
Build the Trusted Circle screen: add up to 3 contacts (name + relationship),
used automatically (mocked toast: "Notified [name]") whenever a tier-4 event
fires. Build the 10-second onboarding flow: no quiz, 3-4 quick chip-select
questions ("How often do you use UPI / shop online / get investment tips
online?") that seed the initial BehaviouralBaselineProfile, then land on the
device shell. Browser-verify the full first-run flow from onboarding through
a triggered scenario to the Trusted Circle notification.
```

**Phase 8 — Polish and self-QA pass**
```
Do a full polish and self-test pass:
1. Check responsiveness at 1920x1080 and 1366x768 (typical demo-room
   projector resolutions).
2. Check animation performance is smooth (no jank) on a throttled CPU
   profile.
3. Add empty/loading states anywhere data could be briefly missing.
4. Check color contrast and keyboard focus states for accessibility.
5. Use your browser tool to click through all 6 scenarios twice each,
   including rapid Reset-then-retrigger, and report and fix any console
   errors, warnings, or visual glitches you find before finishing.
Give me a summary of what you found and fixed.
```

**Phase 9 — Deliverables**
```
Generate three artifacts:
1. A README with setup and run instructions.
2. A one-page architecture diagram (mermaid) showing the data flow from
   Scenario Event -> Manipulation Fingerprinting -> Baseline Comparison ->
   CDRS -> Friction Tier -> UI.
3. A 90-second demo script mapped to exact clicks/screens, timed to a spoken
   pitch.
```

---

## Part 5 — Testing & "no flaw" checklist

- Run every scenario from a hard Reset, back to back, at least 3 times — confirm state never leaks between runs (a stale timer or a leftover overlay from a previous scenario is the most common demo-killer).
- Test with wifi fully off — nothing in the MVP should depend on a network call.
- Test on the actual laptop and, if possible, the actual projector/HDMI setup before the pitch — resolution and color can shift a "calm indigo" palette into something washed-out.
- Have the Judge Control Deck memorized so you never type a scenario name live.
- Prepare one offline video/GIF backup recording of a full run-through, in case the live laptop has any issue on stage.
- Rehearse the 90-second script out loud against the actual clicks at least twice before presenting.

---

## Part 6 — 60-second pitch skeleton

1. **Hook (5s):** "Everyone here has gotten a message that made their stomach drop for a second — a fake KYC alert, a fake customer-care call. That feeling is the real vulnerability, not lack of awareness."
2. **Reframe (10s):** "Training programs teach you *before*. Pause protects you *in the moment* — reading the pressure tactic being used, not the specific scam story, so it catches attacks it's never seen."
3. **Demo (30s):** Trigger 2 scenarios live — one low-tier (ambient badge, barely interrupts) and one high-tier (hard block + Trusted Circle notified) — to show the calibration, not just a single warning screen. Flip on the Guardian Brain panel for the second one so judges see the reasoning, not just the outcome.
4. **Why it's different (10s):** "It's not a blacklist of known scams — it's a fingerprint of the psychology behind them, scored against *your* own normal behaviour, on-device."
5. **Close (5s):** "The goal isn't more warnings. It's the *right* amount of friction, exactly once, exactly when it matters."
