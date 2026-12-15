# Design system

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

Give the fixture and its pitch the most space. Keep the score, selected team and active analysis visible. Put secondary choices behind the fixture picker and Filters. Source links belong beneath the pitch. See the [explorer components](../frontend/src/features/explorer/) and [theme stylesheet](../frontend/src/styles/theme.css).

## Layout and type

The shared neo-tactile cards use a solid outline, rounded corners and a short, hard shadow. The explorer overrides those cards with thin rules, 14 px corners and no shadow. Use the lighter treatment for panels around the pitch. The page container tops out at 1,180 px. Controls wrap. At widths up to 639 px the match selector spans both columns, pitch padding shrinks and the main controls gain a 44 px minimum height.

Body and control text use **Plus Jakarta Sans**. Headings use **Space Grotesk**, weight 700, with slightly tightened spacing. Both stacks fall back to the system sans serif. Use tabular digits for the score. The wordmark is an image.

## Theme tokens

Values come from the light root and dark-theme override. The backdrop inherits the light value. The explorer also derives its divider (`--rule`) by mixing muted text at 28% with transparency.

| CSS token | Light | Dark | Use |
| --- | --- | --- | --- |
| `--bg-cream` | `#F6F8F6` | `#0D1712` | Page background |
| `--bg-card` | `#FFFFFF` | `#13211A` | Cards and floating controls |
| `--bg-neutral` | `#EDF2EE` | `#1A2C23` | Inset filters and secondary surfaces |
| `--border-ink` | `#10241B` | `#B7D4C3` | Outlines |
| `--text-dark` | `#10241B` | `#ECF5EF` | Headings, labels and selected controls |
| `--text-muted` | `#56685F` | `#93ADA0` | Secondary labels and credits |
| `--accent-primary` | `#1B7A4B` | `#2B935E` | Primary actions and home-team accents |
| `--accent-primary-hover` | `#145D39` | `#1F7A4B` | Hover fill for primary buttons |
| `--accent-secondary` | `#3D5A50` | `#5C7B6E` | Secondary accent |
| `--accent-highlight` | `#1B7A4B` | `#4ADE80` | Highlighted marks and dark-mode score |
| `--shadow-neo` | `3px 3px 0 #10241B` | `3px 3px 0 #060B08` | Raised card shadow |
| `--shadow-neo-sm` | `2px 2px 0 #10241B` | `2px 2px 0 #060B08` | Compact control shadow |
| `--status-success-bg` | `#E1F2E7` | `#173626` | success background |
| `--status-success-text` | `#145D39` | `#B7E4C7` | success text |
| `--status-warning-bg` | `#EEF2ED` | `#1A2C23` | warning background |
| `--status-warning-text` | `#10241B` | `#ECF5EF` | warning text |
| `--status-info-bg` | `#EDF2EE` | `#1A2C23` | info background |
| `--status-info-text` | `#10241B` | `#ECF5EF` | info text |
| `--status-danger-bg` | `#F6EAEB` | `#3B1A1E` | danger background |
| `--status-danger-text` | `#7F1D1D` | `#FECACA` | danger text |
| `--xt-high` | `#17653F` | `#65D99B` | High-value end of threat shading |
| `--cluster-stroke` | `#154D32` | `#B4FFD6` | Build-up path |
| `--pitch-turf-light` | `#D4E8DA` | `#204231` | Pitch base |
| `--pitch-turf-stripe` | `#C6DFCE` | `#1B3829` | Alternating turf bands |
| `--pitch-line` | `#10241B` | `#CBE4D5` | Field markings |
| `--team-home` | `#1B7A4B` | `#2B935E` | Home player fill |
| `--team-home-text` | `#FFFFFF` | `#FFFFFF` | Home jersey text |
| `--team-away` | `#DDE7E0` | `#D4E4DA` | Away player fill |
| `--team-away-text` | `#10241B` | `#0D1712` | Away jersey text |
| `--backdrop-dim` | `rgba(16, 36, 27, 0.35)` | `rgba(16, 36, 27, 0.35)` | Overlay scrim |

## Pitch and interaction

- Use the shared SVG [pitch](../frontend/src/features/pitch/Pitch.tsx) for every layer. Keep turf, lines and attack direction consistent across windows.
- Use arrowheads and width for pass direction and volume. Preserve the player label, shirt number where supplied and dashed outline for low-sample players. Averages describe pass origins.
- Threat shading represents zone value. The build-up path illustrates a real sequence. Label the simulator's path as simulated. Keep numerical values available beside the graphic.
- Selected and expanded controls use an ink fill and expose their state. [TraceButton](../frontend/src/components/TraceButton.tsx) draws a lime (`#96c740`) perimeter for 510 ms on activation. Only the decorative stroke is recreated, so the button keeps focus.
- Preserve visible keyboard focus, accessible names on icon buttons and underlined credit links. Pair colour with shape, text or numbers. The simulator's zone selector provides a keyboard route. Some pass-network SVG marks use pointer handlers. Include keyboard-only navigation in manual checks.
- Respect reduced motion. The stylesheet suppresses control traces and panel reveals, and the pitch checks the same preference before animating. Check both themes at phone width with motion reduced.

## Brand assets

| Asset | Use |
| --- | --- |
| [Default wordmark](../frontend/src/assets/xpasses-logo.svg) | Navbar on a light background |
| [Light-text wordmark](../frontend/src/assets/xpasses-logo-light-text.svg) | Navbar on a dark background. The header sets alt text to xPasses. |
| [Standalone icon](../frontend/src/assets/xpasses-icon.svg) | Compact brand mark without the wordmark |
| [SVG favicon](../frontend/public/xpasses-favicon.svg) | Browser tab. Crossed arrows and a simplified ball with one dark pentagon keep the mark legible at small sizes. |
| [Public icon files](../frontend/public/) | ICO and 16/32 px PNG fallbacks, Apple touch icon and 512 px icon. Entry links live in [index.html](../frontend/index.html) and the [web manifest](../frontend/public/site.webmanifest). |

Use the data provider's logo for its own credit. [Data attribution](data.md#credit-and-reuse)
