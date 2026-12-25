# Character Bible — Recurring Narrator Host

This repository uses **one fixed recurring character** across all series and use cases: a modern, friendly male stick-figure narrator host.

## Visual Rules (Non-Negotiable Brand Identity)
- **Oversized round white head** (`radius = 104 px` at `720×1280`).
- **Neat short dark brown hair** (`#442B1F`) with a soft warm sheen (`#624230`).
- **Small side ears** matching the head fill and outline.
- **Bold expressive eyebrows** (NO eyelashes).
- **Simple crisp dark oval eyes** with a tiny white glint and periodic blink (~every 3.6s).
- **White crewneck shirt / tunic** (`#FAFAF8`) with subtle lower contour shade (`#E2E2DE`).
- **Stick arms and legs** with thick uniform rounded near-black outlines (`#181416`, `12 px`).
- **No depictions of prophets or historical religious figures** — show ONLY the modern narrator host.

## Lip-Sync Mouth Shapes (Driven by 24 fps RMS Envelope)
| Shape | Normalized RMS Range | Visual Form |
| :--- | :--- | :--- |
| `closed` | `< 0.09` | Gentle smirk (Hook) or warm friendly smile |
| `small` | `0.09 – 0.30` | Narrow dark oval |
| `medium` | `0.30 – 0.62` | Medium oval with soft tongue accent |
| `wide` | `≥ 0.62` | Wide emphatic vowel oval with tongue accent |

## Animation Beats & Poses
1. **Hook** (`0–24%`): Curious slight head tilt, right hand up near chin thinking, left hand on hip, floating `?` thought bubble.
2. **Reveal** (`24–52%`): Subtle punch-zoom (`1.08×`), open welcoming arms, joyfully raised eyebrows, golden sparkles.
3. **Source / Context** (`52–76%`): Calm presenting gesture, balanced eyebrows, clean pill badge citing the source.
4. **Takeaway** (`76–100%`): Hand over heart, warm smile, subtle cheek blush, golden sparkles, small heart icon, `~0.55s` tail hold.

Reference sheet: see [`../assets/character_sheet.png`](../assets/character_sheet.png).
