# Rabe Gaiter (PRD)

## Original problem
A Gen Z AI taunt predictor for Instagram creator Paritosh Anand (@iamparitoshanand) that also promotes Emergent. The user types a dream, picks who reacts (max 4), sets "kitni mirchi?" (1-5), vibe and bhasha. Each character gets a short fight: they taunt, the user picks a smart or savage reply card, and the fight ends in a K.O. The theme is Spotify Wrapped x Indian truck art x VS-mode fighting game. No gradients or glows, thick black outlines, no em dashes or en dashes anywhere.

## Stack
- React (CRA), FastAPI, MongoDB
- Generation: claude-opus-5-5 (strongest, about 8-16s per fight, runs in parallel). Quality check: gpt-5.4-mini, plus a regenerate once if the check fails. Both run through the Emergent LLM key.
- html-to-image for the 1080x1920 share PNGs
- Fonts are hosted locally in /public/fonts: Bowlby One, Grandstander (body), Gochi Hand (home hint), Press Start 2P, and Yatra One (title tiles ब/ज/ग only). Chango removed (unused).

## Core rules (current)
- **Fight length:** 1 or 2 rounds per character (50/50, decided per character at /api/session). 2 rounds go ROUND 1 then AAKHRI VAAR. 1 round is labelled EK HI VAAR.
- **Damage:** a non-final round does smart -40 or savage -55. The final pick always takes the bar to 0 (the pop shows the remaining HP). The TU bar loses 10 per taunt.
- **Loss:** each session has a 10% chance that exactly one fight is a loss (the losing character is picked on the backend). The loss plays DODGE!, then COUNTER! with the counter line, the TU bar drops to 0, and a "TERI BOLTI BAND! 😭" stamp lands. REMATCH regenerates the fight as a win.
- **Copy text:** `Name: "..."` / `Main: "..."` for each round played, then BOLTI BAND! (or the counter line + TERI BOLTI BAND!) only once the fight is finished, then `via rabe gaiter`.
- **Summary:** FLAWLESS VICTORY or CLOSE FIGHT. Stats: sabse savage, paisa count, total damage, "savage jawab chune n/total-rounds", and "haare" when there was a loss.

## API
- POST /api/session: {dream, characters 1-4, savage_level, vibe, language} returns {session_id}. Stores the loser and the rounds for each character.
- POST /api/fight: {session_id, character, rounds?} returns {character, rounds[{taunt,smart,savage}], outcome, counter}. Each attempt has a 15s timeout, with one retry. On failure it returns 503 with {message, code} (PARSE_FAIL, LLM_TIMEOUT, LLM_xxx).
- POST /api/regenerate: {settings, character, outcome, rounds}
- POST /api/generate: all fights in parallel, returns {most_savage, fights}

## Done
- v4 phase 1: two-line Hindi title tiles, Yatra One, favicon and og:image
- Title animation is about 5.2s: ज/ब jiggle, swap, JAITER??, ग shoves ज out (DHAKKA!), final RA ब E / ग AITER. Any input skips to the end, tapping the title replays it, the tiles do an idle wiggle, and reduced motion shows the final state straight away.
- Home:
  - Mirchi chilli buttons with wave, flames and arrow keys
  - Colourful selected pills with ✓
  - The empty-dream sticker sits under the input. The button shakes and reads "PEHLE SAPNA LIKHO ↑".
  - The no-characters sticker sits under the faces grid
  - Max 4 characters
- Story:
  - TIPPADI LAAO goes straight to the centred intro. Fights load in the background, all in parallel.
  - The loading screen shows only if FIGHT is tapped before the first fight is ready. A later fight that isn't ready shows a wait slide.
  - An error screen with a code appears only if every character fails
- Fight UI:
  - Current taunt is big; past rounds show as recap blocks
  - Desktop K.O. layout: tilted face with the stamp on the left, FIGHT RECAP on the right
  - Mobile layout is stacked
- Share card shows the recap. Corner medallions are removed everywhere. Like counts, RATIO and KAAT DO are removed.
- Tests: /app/test_reports/iteration_2-4.json, all passing

## Latest (Jun 2026)
- Home is simplified to: title, tagline, dream input, 3 quick picks, vibe pills, button. Removed the mirchi slider, the bhasha pills and the faces grid.
- Backend always uses savage level 3 and hinglish
- Each session gets 3 random characters, so there are 5 progress segments
- The dream input is an auto-fit textarea (min 28px mobile / 40px desktop) that wraps. It starts empty, and its underline turns magenta on focus.
- New generation prompt with TAUNT/REPLIES rules and few-shot examples. The QC rejects 'bro thinks' from anyone except the Insta Commenter. Devanagari output is retried, then transliterated.
- K.O. screen has a big lime "AGLA: [face] NAME →" button, outlined secondary pills, and a lime pulse on the nav arrow

## Backlog
- P1: accessibility and reduced-motion pass across the story screens (focus outlines on every control, more aria labels)
- P1: on short phones (667px), a loss recap only shows its last lines until scrolled
- P2: contrast of the error-screen headline

## Jun 2026 (this fork)
- Desktop home: one merged @media(min-width:1200px) block. Fits 100dvh at 1280x720 to 1920x1080. Mummy centred, 5 bubbles around her with no overlaps, sticker clears title and tagline, no title tooltip. Hint -> HOW IT WORKS 40px, steps -> footer 28px, footer -> zig-zag 20px (tighter on screens under 780px tall). All step titles on one line. Hint arrow flipped so it points up at the input.
- Fight: round 2 shows a one-line R1 chip instead of a clipped recap. Compact sizing for desktop screens under 980px tall. K.O. recap starts at the top with a bottom fade. K.O.! label kept clear of FIGHT RECAP.
- Share: the card auto-shrinks (--fit) so 2-round recaps and the counter fit above the footer. The stamp sits below the face. Sample PNGs are in /public/share-samples/.
- Cleanup: removed DreamInput.jsx, QuickPicks/PillGroup, VIBES/PICKS constants, and the old .qp/.pg/.flog/.dream-word CSS. Character images are preloaded at session start.
- Tests: iteration_11 to iteration_14 all pass (the last mobile long-text overlap was fixed and self-verified).
- Title DHAKKA fix: step 7 now lasts 1s (timeline 7@4200, 8@5200, final@5600). DHAKKA! sits on a lime starburst up-left of ग (z-index 40, -8deg, pop/hold/fade), the title shakes, and ज flies left with a -540deg spin over 0.6s. JAITER?? is anchored after the E on line 1. Skip-to-final only fires on trusted pointerdown/wheel/touchmove/keydown (scroll removed). Videos: /share-samples/title-desktop.webm and title-mobile.webm. iteration_15 passed.

## Jun 2026: reference match (v6)
- New flat cartoon art: Mummy and Rishtedaar are cropped from the reference images. The other 10 characters are generated with Gemini 3 Pro Image, using the reference as the style, via /app/scripts/gen_chars.py. Every character also has a K.O. version (spiral eyes). Backgrounds are removed by /app/scripts/cutout.py and process_chars.py. Output: /public/chars/*.webp, plus bubble faces in /public/chars/faces/.
- Home now uses the reference copy: English placeholder, hint and How it works; MOM, DAD, FRIEND, UNCLE, COLLEAGUE bubbles. Desktop is a 48/52 grid (50/50 from 1700px) with a 56px gap, and the title is capped at 23.5cqw so it stays in the left column. Padding is zig-zag + 24px on top and zig-zag + 16px at the bottom. Fits one screen from 1280x720 to 2560x1440 with no overlaps (gap of at least 56px).
- Fight: HUD shows YOU and N/M dots for every round in the session. The label reads 'choose your answer' with a magenta highlight on 'your answer' and a bobbing pointing hand. No zig-zag on fight slides. The dubara/copy/share row was removed during rounds (it still shows after a K.O.).
- Navigation: removed the nav arrows, tap zones, swipe and arrow keys. Enter or Space clicks the on-screen [data-primary] button. The × close stays.
- iteration_16 passed (26/26 flow checks on desktop and mobile).
- Backlog: make Rishtedaar look different from Mummy (the two are near-identical); give the mobile HUD name more room.
- Jun 2026: the home zig-zags are now separate elements (<ZigZagBorder only=top/bottom className=home-zz>). Under 768px they sit in the normal page flow (first and last child). From 768px up they're absolute inside .home, never fixed. On mobile, focusing the input scrolls it to 1/3 of the visual viewport (waits for the visualViewport resize, or 700ms). The viewport meta has interactive-widget=resizes-content.
- Rishtedaar redesigned: puffy curly bob, round glasses, emerald salwar suit, mustard dupatta, laddoo box and phone. The K.O. has swirl eyes, askew glasses and flying laddoos. Mint halo #CDEFDD; CHAR_COLOR emerald #0E9F6E. Raw files: /app/scripts/raw/rish2_taunt.png and rish3_ko.png.
- The desktop intro dream text is now capped at 10.5cqh, so FIGHT fits from 1280x720 up. iteration_18 passed.
- Backlog: the K.O. stamp covers part of the K.O. face on mobile; HUD names get cut off on mobile; big gap on the 1024x768 tablet home.
- Jun 2026: the portrait fight HUD is now a 2-row grid. Row 1 is YOU bar (0.7fr), VS, then the enemy bar (1.8fr); row 2 is the centred round count and dots under a divider. Long names show in full on one line from 360px, wrapping to 2 lines at 320px. The portrait AGLA pill is now 5cqw with smaller padding so long names fit.
