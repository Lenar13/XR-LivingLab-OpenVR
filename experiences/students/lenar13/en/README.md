[Polska wersja](../pl/INSTRUKCJA.md)

# Clouds of Thought (Chmury myśli)

You sit on a grassy island floating above a sea of clouds, looking into a painted pastel sky. When you notice a thought, you imagine it as a cloud and release it into the sky. The cloud slowly drifts away and shrinks, while the sky stays.

## Authorship and citation
- Author(s): lenar13
- Year: 2026
- Project title: Clouds of Thought (Chmury myśli)
- Original project URL: https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/experiences/students/lenar13
- Code license: GPL-3.0
- Preferred citation: lenar13 (2026). *Clouds of Thought* [VR experience, version 0.3 beta]. XR Living Lab, IP PAS. https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/experiences/students/lenar13
- Original contributions and reused work: based on the example [Leaves on a Stream – alpha 0.1](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/examples/leaves_on_stream) and the [template](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/template) (XR Living Lab IP PAS, GPL-3.0). Reused unchanged from the template: Desktop/VR selection (`start_display`) and controller handling (`ControllerButtons`). Reused with minor changes: the BIOPAC marker footer (template) and geometry helpers (example). Original contribution (2026-12-13): painted sky with gradient and "brush strokes", sun with glow, floating island and distant islands, cumulus clouds with hand-computed shading, the thought-cloud mechanic, sky-facing viewpoint, framed caption board, original sounds (wind, chime) and new participant prompts. Original contribution (2026-12-14): three-stage session, demo cloud, progress bar, environmental change in the closing stage, event markers and safe exit. Participant prompts are in Polish.

Authors retain copyright in their own contributions. See the [contribution and authorship rules](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/en/CONTRIBUTING.md).

## Psychological objective and mechanism
**Exercise:** decentering and cognitive defusion, i.e. observing thoughts as passing mental events rather than facts or commands. Related to exercise no. 6 of the [CBT and MBCT catalogue](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/psychological_exercises_catalogue.md) ("The artwork stays, judgements change") and to the ACT "leaves on a stream" metaphor. Instead of a stream, it uses the classic mindfulness metaphor: **the mind is like the sky, thoughts are like clouds**.

**Objective:** gently gaining distance from intrusive or difficult thoughts without fighting, suppressing or analysing them.

**Mechanism:**
1. *Noticing:* the participant recognises that a thought has appeared.
2. *Placing it outside:* pressing SPACE or the trigger turns the thought into a visible object, a cloud. The thought becomes something looked at, not looked through.
3. *Watching it pass:* the cloud drifts and shrinks at its own pace; nothing has to be done with it.
4. *Stable background:* the sky is not changed by the clouds. It is a visual anchor for the "self as the space in which thoughts appear" perspective.

Thought content is never typed or stored. Prompts do not require calm or a particular number of clouds.

## Scientific references
- Segal, Z. V., Williams, J. M. G., Teasdale, J. D. (2013). *Mindfulness-Based Cognitive Therapy for Depression* (2nd ed.). Guilford Press. Decentering: "thoughts are not facts".
- Hayes, S. C., Strosahl, K. D., Wilson, K. G. (2012). *Acceptance and Commitment Therapy: The Process and Practice of Mindful Change* (2nd ed.). Guilford Press. Cognitive defusion, "leaves on a stream".
- Bernstein, A., Hadash, Y., Lichtash, Y., Tanay, G., Shepherd, K., Fresco, D. M. (2015). Decentering and related constructs: A critical review and metacognitive processes model. *Perspectives on Psychological Science, 10*(5), 599–617.
- Beck, J. S. (2020). *Cognitive Behavior Therapy: Basics and Beyond* (3rd ed.). Guilford Press.

## Artistic component and function
- **Painted sky.** The sky dome is a procedural painting: a gradient from a peach horizon through pastel blue to a deep zenith, with soft undulating bands reminiscent of brush strokes. The palette is inspired by John Constable's cloud studies ("skying", 1821–1822) and colour-field painting; it is an original composition, not a reproduction. *Function:* a stable, calm "canvas" that stays unchanged, the visual counterpart of observing awareness.
- **Clouds as sculptures.** Clouds are modelled as soft sculptures from flat-bottomed spheres with hand-computed shading (bright top, cool underside, warm sun side). Thought clouds are slightly peach-tinted to stand out from background clouds. *Function:* giving a thought a form that can be watched from a distance; growing on appearance and fading in the distance show impermanence.
- **Floating island and distant islands.** A beyond-realism space inspired by "Gallery on floating islands" from the [environment ideas](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/environment_ideas.md). *Function:* a sense of space, lightness and perspective, with a safe, stationary observation spot (a blanket on the grass).
- **Light.** A low sun with a glow, warm evening tone. *Function:* a calming mood without harsh contrast.
- **Sound.** Original generated wind loop with gentle gusts and a soft chime when a cloud is released. *Function:* an auditory anchor and gentle feedback without sudden stimuli.

## Scenario: what the participant sees and does
The participant sits (on a chair; in the scene on a blanket on a grassy island) looking ahead and slightly up. In front stands a gold-framed board with short prompts; above it a pastel sky with clouds drifting in the wind and distant floating islands. The camera never moves on its own.

The only action during the exercise: **when a thought is noticed, press SPACE or the trigger**. A small peach cloud appears in front of the board, gently grows, then drifts up and away until it disappears, with a soft chime. Thought content is never typed or stored.

Mechanism: **noticing → placing the thought outside → watching it pass → returning to the stable background (the sky)**.

## Procedure and duration
**5 minutes (300 s)** of real time; pause stops the clock. A progress bar and a "time left" counter are shown under the board.

| Stage | Time | What happens |
|---|---|---|
| **1. Introduction** | 0:00–0:45 | Welcome and orientation; explanation of "thought → cloud"; at 0:28 the program releases a **demo cloud**; information on pause, reset and exit. Releasing is still disabled. |
| **2. Exercise** | 0:45–4:00 | The participant releases thought clouds at their own pace (≥ 1.5 s apart). Prompts change every 30–35 s (non-judgemental noticing, own pace, returning thoughts, "you are like the sky", returning attention, no right number of clouds). Brief feedback for 3.5 s after each cloud. |
| **3. Closing** | 4:00–5:00 | Releasing disabled; last clouds drift away; **background clouds gradually thin out** while the sky stays; reflective question and grounding; the wind fades in the last ~18 s. |
| **End** | 5:00 | Chime, thank-you, exit (ESC) or new session (R). |

## Desktop and VR controls
| Desktop | Quest controller | Action |
|---|---|---|
| ENTER | A | Start session (from the welcome screen) |
| SPACE | Right trigger | Release a thought cloud (exercise stage only) |
| P | B | Pause and resume (stops clock and animation) |
| R | — | Abort (ABORT marker) and reset to the initial state |
| ESC | — | Abort (ABORT marker) and close the program |
| T | — | Test marker |
| H | — | Show or hide captions |
| M | — | Sound on or off |
| Arrows, HOME | Head tracking | Look around (full 360° turn, nearly straight up), HOME – back to the board |

The camera never moves on its own. **Reset (R)** restores the welcome screen, clock 0:00, no thought clouds, full background clouds, full wind volume and the default view.

## Installation, Vizard version and dependencies
- WorldViz Vizard 8.3.1 on Windows.
- Open `main.py` in the Vizard editor, press F5 and choose Desktop or VR (OpenXR).
- No external libraries. Sounds live in `assets/` and are loaded relative to the script; missing sound files do not stop the program.
- Markers: `MARKER_MODE = 'OFF'` by default; no BIOPAC hardware needed.
- Quick test mode: set `QUICK_TEST = True` in `main.py` (2-minute session, all stages scaled). Restore `False` before submission.
- Sounds can be regenerated with `narzedzia/generuj_dzwieki.py` (plain Python 3).

## EDA/HRV hypothesis
Preliminary hypothesis: during the exercise stage, compared with a 5-minute seated baseline, tonic skin conductance (SCL) will decrease and RMSSD will increase. Cloud release (marker 20) may be followed by a brief phasic EDA response; lower SCL is expected to persist in the closing stage. Physiological changes do not prove improved wellbeing.

## Markers
`marker(code, name)` from the template's [BIOPAC footer](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/biopac_protocol.md); `MARKER_MODE` = `'OFF'` (default, console only), `'TTL'` or `'NDT'`.

| Code | Name | When |
|---|---|---|
| 1 | START | ENTER/A – session start |
| 2 | END | after 300 s |
| 3 | TEST | key T |
| 4 | ABORT | running session interrupted by R, ESC or closing the window |
| 5 | RESET | key R |
| 10 | EXERCISE_START | 0:45 |
| 11 | CLOSING_START | 4:00 |
| 20 | CLOUD_RELEASE | participant releases a cloud |
| 21 | DEMO_CLOUD | demo cloud (0:28) |
| 22 | PAUSE | pause |
| 23 | RESUME | resume |

## Tests and hardware
| Test | Result |
|---|---|
| Desktop – art scene (v0.2) | PASSED (2026-12-13, Windows, Vizard 8 Free 64-bit) |
| Desktop – full 0.3 beta session | PASSED in `QUICK_TEST` mode (2-min session; 2026-12-18, Windows, Vizard 8 Free 64-bit): introduction, demo cloud, exercise, cloud release, pause, closing, end screen. Full 300 s NOT TESTED (Free licence stops after 5 min) |
| Abort (R, ESC) and restart | PASSED (2026-12-18): R returns to the welcome screen, restart works, ESC closes; ABORT logged on forced close (Free licence limit) |
| Relative paths (sounds in `assets/`) | PASSED (v0.2) |
| Logic check on a Vizard API stub | PASSED (2026-12-14): stages, demo cloud, SPACE blocked outside the exercise, pause stops the clock, reset to initial state, restart, END at 300 s, ESC → ABORT and quit, marker order |
| Markers in OFF mode (console) | PASSED (2026-12-18, Vizard Interactive window): incl. DEMO_CLOUD, EXERCISE_START, CLOUD_RELEASE, ABORT |
| VR | NOT TESTED (no headset) |
| BIOPAC TTL / NDT | NOT TESTED (no hardware) |

## Safety and limitations
- No forced camera motion or abrupt changes; pause (P/B), reset (R) and exit (ESC) are available at any time.
- The program stores no thought content or participant data.
- The exercise is not therapy and does not replace professional help; not intended for people in acute crisis.
- Known limitations of version 0.3 beta: stage timing and prompts not yet checked with users; the Vizard Free licence stops after 5 minutes, so a full session needs a Lite (or higher) licence – use `QUICK_TEST = True` for testing; TTL/NDT markers not verified in a real recording. Also: procedural low-poly scene. In VR the participant sits and clouds appear slightly above eye level; caption size in the headset needs checking. Vertex colours need `viz.vertexColor`; without it objects fall back to a single colour.

## Assets and credits
See [ASSETS_LICENSE.md](ASSETS_LICENSE.md).

## License
GPL-3.0 for source code, subject to runtime compatibility review. Original sounds in `assets/`: CC BY-SA 4.0. Documentation: CC BY 4.0.

Research prototype, not a clinically validated intervention.

## Next steps
- Before session 4: full 300 s test on a Lite licence (shared station) and END marker confirmation; prompt timing tweaks; caption readability in a headset if available.
- Session 4: shared-station tests (desktop, headset), usability and comfort, optional BIOPAC recording with marker verification; final documentation and Ready for review.
