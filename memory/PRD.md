# Rabe Gaiter (PRD)

## Original problem
A Gen Z AI taunt predictor for Instagram creator Paritosh Anand (@iamparitoshanand) that also promotes Emergent. The user types a dream, picks who will react, sets how savage it gets and picks a vibe. The app predicts each person's taunt, and "KAAT DO" answers it with a comeback, shown as Instagram-story-style slides framed as fights. It was rebuilt from scratch (v3) with ONE theme: Spotify Wrapped x Indian truck art x Ratio'd x meme captions x VS mode. It is built in 6 phases, and the user asked to stop after phase 2 for review.

## Stack
React (CRA), FastAPI, MongoDB, Claude Opus 5.5 through the Emergent LLM key, html-to-image (for share in phase 5).

## Done (Oct 2026)
- Phase 1: rabe-gaiter rename, title and meta tags, og-image.png (1200x630), favicon.png (RG on marigold), design tokens, fonts (Bowlby One, Schibsted Grotesk, Press Start 2P), and the signature components ZigZagBorder, Medallions, MemeText, Sticker, Pill, HealthBar, Stamp and ProgressBars (components/rg/Signature.jsx)
- Phase 2: 12 inline SVG face stickers (Faces.jsx). Home screen for mobile, tablet and desktop split: title swap animation, samjhe sticker, dream input, quick picks, face picker (max 6), kir kir power meter, vibe and bhasha choices, button. Teal loading takeover and a themed error screen with retry
- Phase 3 (early): /api/generate returns most_savage and reactions with taunt_likes and comeback_likes. /api/regenerate. Bad JSON gets one retry, dashes are stripped, every generation is logged to MongoDB
- Preview of phase 4: the character slide with HUD, word-by-word taunt and the full KAAT DO sequence (slash, health drain plus shake, K.O., comeback sticker with likes counting up, RATIO), plus NEXT, copy, dubara and close

## Backlog
- P0, phase 4: intro slide (ROUND 1), wrapped summary with real stats, tap and swipe zones, arrow keys, last slide goes to the summary
- P0, phase 5: share export of a slide or the summary as a 1080x1920 PNG (html-to-image, static export version, preview overlay, Web Share or download), plus the "share" action on slides
- P1, phase 6: desktop story background with the character name repeated in outlined text, side arrow buttons, reduced motion and accessibility polish
