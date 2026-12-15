# Motion guidelines for the report

Rules for any animation in the IBDP grade report. Written for the upgrade animation, but they apply to every
transition in the report. Sources are listed at the end. They are cited from memory and were not re-checked
online for this file.

## 1. Every motion has a job

An animation either explains something (where the marks came from, what changed) or rewards something (you
finished the plan). If it does neither, cut it. Rewarding motion must stay short enough to sit through twice.

- Explain: tie the motion to real data. A bar fills because a criterion gained a mark; the number rolls
  because the total changed.
- Reward: one peak moment, built up to and then released. Not a constant high.

## 2. One thing moves at a time

The eye follows one focal point. Stagger secondary motion (tiles, labels) 40–80 ms apart after the main
motion lands, never alongside it. Background motion must be lower contrast than the foreground.

## 3. Timing and easing

| Use | Duration | Easing |
|---|---|---|
| Small UI feedback (tick, chip) | 100–200 ms | ease-out |
| Element entering | 250–400 ms | decelerate: `cubic-bezier(.05,.7,.1,1)` |
| Element leaving | 150–250 ms | accelerate: `cubic-bezier(.3,0,.8,.15)` |
| Move or resize on screen | 300–500 ms | standard: `cubic-bezier(.2,0,0,1)` |
| Playful arrival (score, badge) | 400–700 ms | spring with one overshoot: `cubic-bezier(.2,1.6,.4,1)` |

Never linear except for constant motion (a spinner, a scrolling background). Exits are faster than entrances.

## 4. Anticipation, action, follow-through

Big moments have three beats (Disney's principles). Wind up slightly the opposite way (shrink before a burst,
pause before a reveal), do the action fast, then overshoot and settle. The pause before the release is what
makes the release feel big.

## 5. Escalation

When something repeats (each +1 mark), make it build: pauses shrink geometrically (×0.7 per step, with a floor
around 100–150 ms) and impact grows. Always step by one unit; skipping numbers reads as a glitch.

## 6. Screen shake

Use trauma, not random jitter:

- Each hit adds trauma (0–1). Trauma decays linearly, about 1 per second.
- Shake = trauma². Small hits barely move; big ones really move.
- Drive the offset with smooth noise (summed sines), not `Math.random()` per frame. Random per-frame jitter
  looks cheap.
- Rotate as well as translate, under 2°.
- Shake the content, never the whole page or the background.

## 7. Colour and particles

- Particles use the report's palette, weighted towards the meaning: green and lime for gains, the score colour
  for the result. Rainbow confetti says "generic template".
- Fewer, purposeful particles beat hundreds of random ones. Give them physics: drag, gravity, or attraction to
  a point.
- One full-screen flash at most, at low opacity. More than three flashes a second can trigger seizures
  (WCAG 2.3.1).

## 8. What makes motion look generated

These are judgement calls, not a published standard:

- Everything moving at once, at the same speed.
- Uniform randomness: sizes, delays and directions all `Math.random()` with no structure.
- Linear tweens and default `ease`.
- Effects that have nothing to do with the content: confetti for a grade, neon glow on everything.
- Long running times with no build or story.
- Glow and blur used to hide weak shapes.

## 9. Engineering

- Animate only `transform`, `opacity` and SVG stroke properties. Never animate filtered or blurred elements:
  `backdrop-filter` on the overlay cost 75% of the frame rate in testing.
- Use one `requestAnimationFrame` loop per animation and scale movement by real frame time.
- Hold at least 30 fps. Check by timing `requestAnimationFrame` frames across a full run (the test pages used
  during design did this; they were removed once the final version went into `report-v3.html`).
- Under `prefers-reduced-motion`, jump to the final state: same information, no movement.
- Esc and a visible button close it at any point. Shockwaves and other effects never take pointer events.

## From Anthropic's published skills

Read from github.com/anthropics/skills. The upgrade variants tried during design (removed; in git history)
each followed one of these.

**frontend-design** (quoted)
- "Use non-user-triggered motion sparingly and deliberately, only to draw attention. A single orchestrated
  moment — one page-load sequence or one reveal — lands better than scattered effects."
- "Motion that answers a person's action (opening, expanding, confirming) is welcome when it shows what changed."
- "Spend your boldness in one place." Reduced motion must be respected.
- It lists "a near-black background with a single bright acid-green or vermilion accent" and a terracotta
  accent near `#D97757` among the commonest generated-design looks. The report currently uses both: dark with
  green, and the terracotta Claude sparkle. Worth revisiting when the report's look is reviewed.

**slack-gif-creator** (animation concepts)
- Shake: oscillate with sine or cosine, plus small random variation.
- Pulse or heartbeat: two quick pulses, then a pause.
- Spin: rotate around the centre; for a wobble, drive the angle with a sine wave.
- Easing: ease-in for falling, ease-out for a smooth stop, back-out for overshoot; bounce-out and elastic-out
  for landings.
- Particle burst: random angles and speeds, gravity added to vertical speed, fade out over time.

**algorithmic-art**
- Flow fields from layered noise; particles born at the edges and following vector forces.
- Colour from velocity: fast particles burn bright, slow ones fade.
- "Controlled chaos": seeded, tuned parameters rather than plain randomness.

## Sources

- Frank Thomas and Ollie Johnston, *The Illusion of Life: Disney Animation* (1981): the 12 principles,
  including anticipation, follow-through, slow in and slow out, and staging.
- Google Material Design 3, motion: easing and duration tokens (emphasized and standard curves, short durations
  for small components).
- Squirrel Eiserloh, "Juicing Your Cameras With Math", GDC 2016: trauma-based screen shake with noise.
- Martin Jonasson and Petri Purho, "Juice it or lose it", 2012: layering feedback on simple actions.
- W3C, WCAG 2.1 success criterion 2.3.1, Three Flashes or Below Threshold.
