# byismayilov design system

The public site of a hair colouring and cutting salon. The look is warm,
luminous and calm: a white and cream base, black type and buttons, and one warm
accent family taken from the salon's own work (balayage in espresso, caramel,
honey and champagne blonde) with a soft blush. Every value below is a token in
`app/globals.css` (`@theme`); never write a raw colour, size, radius, shadow or
duration in a component.

Live reference: `/_kit` (development, or `DESIGN_KIT=1` in production) shows
every token, component and ornament.

## 1. Colour

| Token                            | Hex                               | Use                                                         |
| -------------------------------- | --------------------------------- | ----------------------------------------------------------- |
| `white`                          | `#ffffff`                         | Page background                                             |
| `cream`                          | `#fbf7f2`                         | Alternate sections, menu sheet, page heading, empty states  |
| `soft`                           | `#f4eee7`                         | Card fill, soft arrow control                               |
| `blush`                          | `#f4ddd5`                         | The one tinted accent card in a row                         |
| `champagne`                      | `#ecdcc3`                         | Accent on dark (footer wordmark, ornaments), photo backdrop |
| `honey`                          | `#dca35c`                         | Hero field light, icons on dark                             |
| `caramel`                        | `#b5733b`                         | Brand mark, hero field, large text only                     |
| `caramel-ink`                    | `#8a5226`                         | Accent text, eyebrows and icons on light                    |
| `espresso`                       | `#3b2920`                         | Depth in the hero field, footer and booking band gradients  |
| `ink`                            | `#16110e`                         | Text, primary buttons, menu button                          |
| `ink-muted`                      | `#6b5d53`                         | Secondary text                                              |
| `line`                           | `#e8dfd5`                         | Hairlines                                                   |
| `line-strong`                    | `#8e8075`                         | Form control borders (3:1 against white and cream)          |
| `dark`                           | `#16110e`                         | Footer, booking band                                        |
| `on-dark-muted`                  | `#c8b9ab`                         | Secondary text on dark                                      |
| `accent`                         | `#ecdcc3`                         | Alias of champagne for focus rings on dark                  |
| `accent-ink`                     | `#8a5226`                         | Alias of caramel-ink                                        |
| `danger` / `success` / `warning` | `#b3261e` / `#17703f` / `#8f5a00` | Status text                                                 |

Contrast is enforced by `tests/design-tokens.test.ts`: every text pair at 4.5:1,
large text and UI boundaries at 3:1, and no purple or indigo in the palette.
White text sits only on `ink`, `espresso`, `dark` or the dark lower part of the
hero field. Caramel is never body text.

The hero field (`.hero-field`) is a stack of radial gradients built only from
these tokens (cream top, blush and honey sides, caramel centre, espresso and
caramel-ink at the bottom) plus a faint noise layer, so it reads as
out-of-focus light rather than a flat CSS gradient.

## 2. Type

- **Display**: Noto Serif Display, variable weight 300 to 400, self-hosted in
  `assets/fonts/display-*.woff2`. High contrast with soft terminals. Used for
  `h1` to `h4`, the wordmark, prices in large callouts and quotes. Weight 400
  by default, 300 for the giant ghost wordmark and the footer wordmark.
- **Text**: Mulish, variable weight 300 to 700, `assets/fonts/sans-*.woff2`.
  Clean geometric sans for body, UI, nav and buttons.
- Both are subset to Latin plus Azerbaijani and to Cyrillic, loaded with
  `next/font/local` in `app/fonts.ts` (Latin preloaded, Cyrillic on demand by
  `unicode-range`). Metric-matched fallbacks (`Sans Fallback`, `Display
Fallback`) keep layout shift near zero.
- Coverage check, on the committed files:
  `python scripts/fonts.py check` (needs `fonttools` and `brotli` in a venv).
  Rebuild from the upstream variable fonts with
  `python scripts/fonts.py build <folder with NotoSerifDisplay[wdth,wght].ttf and Mulish[wght].ttf>`.

| Token          | Size (fluid)           | Line height | Use                                    |
| -------------- | ---------------------- | ----------- | -------------------------------------- |
| `text-display` | 4.5rem to 21rem        | 0.85        | Ghost wordmark, 404 numerals           |
| `text-hero`    | 2.5rem to 5.75rem      | 0.98        | Hero headline                          |
| `text-h1`      | 2.75rem to 6.25rem     | 1           | Page titles, master name               |
| `text-h2`      | 2.25rem to 4.5rem      | 1.02        | Section titles, two lines, mixed case  |
| `text-h3`      | 1.625rem to 2.5rem     | 1.1         | Block titles, menu links, address      |
| `text-h4`      | 1.25rem to 1.625rem    | 1.2         | Card titles, quotes                    |
| `text-lead`    | 1.0625rem to 1.25rem   | 1.55        | Intro paragraphs                       |
| `text-base`    | 1rem to 1.0625rem      | 1.65        | Body                                   |
| `text-small`   | 0.875rem to 0.9375rem  | 1.55        | Secondary text, section head paragraph |
| `text-label`   | 0.8125rem, 600, 0.1em  | 1.3         | Uppercase nav, eyebrows, footer heads  |
| `text-button`  | 0.8125rem, 600, 0.06em | 1.2         | Buttons and text links, uppercase      |
| `text-micro`   | 0.75rem, 600           | 1.3         | Price pills, chips                     |

`text-h*` set size only. Use them on `h1` to `h4` (which get the display font in
the base layer) or add `font-display`.

## 3. Space, radius, shadow

- Spacing tokens: `section` (vertical section padding), `gutter` (page side
  padding, 16px at 390), `column` (grid gap), `header` (header height).
  `container-page` is the page container (max 110rem).
- Radius: `xs` 2px, `sm` 6px, `md` 12px (inputs), `lg` 20px (menus), `card`
  20 to 28px fluid (cards, photos, bands), `pill` (buttons, chips). The hero
  photo uses an arch (fully round top), echoing the salon's arched windows and
  mirrors. A 4:5 portrait arch with card radius at the bottom is
  `.arch-portrait` (never `rounded-t-full` with a bottom radius: the browser
  scales the bottom corners down to zero).
- Shadows: `island` (small floating elements), `float` (dropdowns), `stack`.
  Cards have no shadow; depth comes from fills.

## 4. Components

| Component                    | Where                                | Notes                                                                                                                                                                                                                                                                              |
| ---------------------------- | ------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `button()`                   | `components/site/button.ts`          | `filled` black pill (primary on light), `light` white pill with arrow (primary on dark or colour), `outline`, `ghost` (on dark); sizes `sm`, `md`, `lg`. Labels uppercase `text-button`. Primary buttons carry `ArrowRightIcon` with `buttonArrow`.                                |
| `textLink()`                 | same                                 | Secondary action: uppercase underlined text, `ink` or `light` tone.                                                                                                                                                                                                                |
| `arrowControl()`             | same                                 | Slider controls: `soft` pill (previous) and `ink` pill (next). `RailControls` wires them to a `.rail`.                                                                                                                                                                             |
| `roundButton()`              | same                                 | 48px circle; the header menu button is `ink`.                                                                                                                                                                                                                                      |
| `chip()`                     | same                                 | `white` (price pill on photos), `soft`, `ink`, `outline` (service links).                                                                                                                                                                                                          |
| `.glass-chip`                | `app/site.css`                       | Frosted, tilted chip on the hero field only, max two, true claims only (the master's own tagline).                                                                                                                                                                                 |
| `card()`                     | same                                 | `soft` default, `blush` for exactly one card per row, `cream`, `white`.                                                                                                                                                                                                            |
| `Wordmark`                   | `components/site/wordmark.tsx`       | Name in the display serif, no mark beside it. `SiteLogo` prefers an uploaded logo.                                                                                                                                                                                                 |
| `SectionHead`                | `components/site/section-head.tsx`   | Big serif title left (two lines), optional ornament, short paragraph in the middle, controls or link right.                                                                                                                                                                        |
| `HeroFilm`                   | `components/home/hero-film.tsx`      | Scroll-scrubbed film. The headline is one block bottom left: two stacked lines in `text-hero` (capped so the longest word fits), the booking pill right below, over a bottom-left gradient that leaves the film centre clear. The lines part sideways and fade as the film starts. |
| `ServiceCard`, `ServiceRail` | `components/home/service-rail.tsx`   | Photo 4:5, white price pill top left, serif name, duration, round arrow.                                                                                                                                                                                                           |
| `MasterFeature`              | `components/home/master-feature.tsx` | Photo left, label, name in `text-h1`, role in serif, bio, service chips, booking and Instagram.                                                                                                                                                                                    |
| `WorkMosaic`                 | `components/home/work-mosaic.tsx`    | Five tiles in an asymmetric grid; never a uniform grid.                                                                                                                                                                                                                            |
| `ReviewRail`                 | `components/home/review-rail.tsx`    | Rendered only when real reviews exist.                                                                                                                                                                                                                                             |
| `BookingBand`                | `components/home/booking-band.tsx`   | Dark rounded band, glow and hair-wave ornament.                                                                                                                                                                                                                                    |
| `ContactBlock`               | `components/home/contact-block.tsx`  | Address in serif, contact rows, map embed or a map card that opens Google Maps.                                                                                                                                                                                                    |
| `PageHeading`                | `components/site/page-heading.tsx`   | Cream head with fitted serif title, lead, optional `ornament` slot (desktop only). No visible breadcrumb trail; `BreadcrumbList` JSON-LD only.                                                                                                                                     |
| Form controls                | `components/site/form-styles.ts`     | `fieldLabel`, `fieldControl`, `selectControl`, `textareaControl`, `choiceChip` + `choiceInput` (pill checkboxes). Focus ring is a honey halo.                                                                                                                                      |
| `EmptyState`                 | `components/site/empty-state.tsx`    | Cream card with the blossom ornament, serif message, primary button and text links.                                                                                                                                                                                                |
| `NotFoundView`               | `components/site/not-found-view.tsx` | Blossom, champagne 404 numerals, serif title.                                                                                                                                                                                                                                      |
| Header                       | `components/site/header-bar.tsx`     | Wordmark left, centred uppercase nav (xl+), language, booking pill (lg+). Clear over the home hero, solid cream with blur after 24px of scroll (or after the film).                                                                                                                |
| `TabBar`                     | `components/site/tab-bar.tsx`        | Below xl, in place of a mobile menu: home, services, booking (ink pill), gallery, contact, fixed to the bottom on cream. Height `spacing-tabbar`; the footer and hero reserve `--tabbar-space`.                                                                                    |
| Footer                       | `components/site/site-footer.tsx`    | Dark, espresso glow, tagline and booking pill, contacts, navigation, socials, eucalyptus edge, champagne wordmark.                                                                                                                                                                 |

## 5. Ornaments

Assets: `assets/ornaments/*.svg` (line art, source for
`components/ornament/paths.ts`, rebuilt with `pnpm ornaments:build`),
`public/ornaments/eucalyptus.svg` (filled, used as a CSS mask) and
`public/ornaments/glow-*.webp` (lossless, toned with the kit's `tone.py`:
`glow-wide-dark` = `#F6E6CC #DCA35C #B5733B`, `glow-orb-light` =
`#E2AE72 #EFC6B4 #F4DDD5` at 0.85 opacity).

- `<Ornament name width={{ base, md?, lg? }} reveal ink? />` renders inline SVG
  in `currentColor`. Stroke width is computed per breakpoint so the line is
  about 1.1px on screen at any size. Colour it with a text class
  (`text-caramel-ink` on light, `text-champagne` on dark).
- Illustrations (`scissors-lock`: open shears whose blade tip trails into a
  curling lock; `hand-mirror`: ornate hand mirror whose glass reflects waves,
  one strand escaping the frame) time each path in the source SVG:
  `data-at` (start) and `data-span` (length) as fractions of the draw duration,
  `data-weight` scales the stroke, and `data-accent` paths are filled sparkles
  and dots that fade and settle at the end. `pnpm ornaments:build` keeps these
  attributes. `width` also takes `xl`.
- `reveal="draw"` draws when the ornament scrolls into view; `reveal="draw-load"`
  is a CSS-only draw on page load for ornaments in the first viewport (no
  JavaScript, no hidden state without it).
- `<MaskOrnament name="eucalyptus" />` for the filled footer sprig.
- `<Glow name float? />` for the toned light blobs.

Placement (owner: "a little more, but not exaggerated"), at most one per section
and ten places on the whole site:

| Place                                              | Ornament                                                                      | Status |
| -------------------------------------------------- | ----------------------------------------------------------------------------- | ------ |
| Home services section head                         | `scissors-lock`, caramel-ink, 84px (mobile) to 196px (xl)                     | Done   |
| Home booking band                                  | `hair-wave` champagne + `glow-wide-dark` (the one ambient float)              | Done   |
| Footer top edge, every page                        | `eucalyptus` mask, champagne at 38%                                           | Done   |
| Empty states and 404                               | `blossom-spray`, caramel-ink                                                  | Done   |
| `/qeydiyyat` side column, desktop only (>= 1024px) | `magnolia` with `glow-orb-light` (50%) centred behind it, never behind fields | Done   |
| `/ustalar` page head                               | `peony` through the `PageHeading` `ornament` slot, 120 to 160px               | Done   |
| `/xidmetler` page head                             | `hair-wave`, 180 to 240px, desktop only                                       | Done   |
| `/islerimiz` page head                             | `hand-mirror`, 132 to 150px, desktop only, `reveal="draw-load"`               | Done   |
| `/elaqe` page head                                 | `eucalyptus-line`, 150 to 190px, desktop only                                 | Done   |
| Blog post end                                      | `blossom-spray`, 120 to 150px, centred after the article body                 | Done   |

Never behind body text, prices or form fields, never in the admin, never
repeated inside card grids, never more than one per section. `sparkle` and
`asterisk` exist only as the brand mark echo; `hair-strand` is a spare.

## 6. Motion

One-shot reveals run once when an element enters the viewport (one shared
IntersectionObserver in `lib/motion/reveal.ts`, which sets `data-revealed`).
Everything moves on `transform`, `scale` or `opacity` only, so it stays on the
compositor. Vocabulary, so sections do not all fade the same way:

| Attribute                         | Motion                                                                       | Duration                | Used on                                                                          |
| --------------------------------- | ---------------------------------------------------------------------------- | ----------------------- | -------------------------------------------------------------------------------- |
| `data-reveal` (empty)             | fade and 1.5rem rise                                                         | `--motion-reveal` 0.8s  | section head paragraph, master text, contact card, blog list                     |
| `data-reveal="side"`              | fade and 2.5rem slide from the right                                         | 0.8s                    | rail cards (services, reviews), staggered                                        |
| `data-reveal="scale"`             | fade and scale from 0.94                                                     | 0.8s                    | booking band, map cards                                                          |
| `data-reveal="clip"`              | a curtain in the surface colour lifts off the photo, image settles 1.12 to 1 | `--motion-curtain` 1.1s | photos: home master, work mosaic, master page, gallery tiles, service gallery    |
| `data-reveal="rule"`              | row rises 0.75rem while its bottom hairline draws from the left              | 0.9s                    | service rows on `/xidmetler` (the hairline is the row's `::after`, not a border) |
| `data-line-reveal` (`LineReveal`) | words rise line by line out of a clip                                        | 0.8s, 120ms per line    | every `SectionHead` title, related posts                                         |
| `data-wordmark`                   | letters rise                                                                 | 0.9s                    | footer wordmark                                                                  |
| `data-ornament`                   | `draw`, `rise`, `twinkle`, `glow` (see above)                                | 0.9 to 1.4s             | ornaments                                                                        |
| `.arch-settle`                    | CSS on load: the arch photo settles from 1.08 to 1                           | 1.1s                    | home hero arch, service hero arch (above the fold, no JavaScript needed)         |

- Stagger: put `data-reveal-group` on the parent; children get 120ms steps
  (max four), or set `--reveal-delay` inline for a grid.
- Easing is `--ease-out-expo` (`--ease-out-soft` for lines and arches).
- Header nav links (`.header-link`, xl+): on hover (fine pointers only, not
  while Lenis scrolls) and on `:focus-visible` the uppercase sans label rolls
  up letter by letter (`--motion-stagger-letter` 18ms, at most 12 steps,
  `--motion-base` each) while the same word rolls in from below in the display
  serif, mixed case, in `--header-accent` (`caramel-ink` on cream,
  `champagne` with a soft `dark-deep` halo over the hero film). The
  sparkle scales and turns in left of the label and stays on the current page
  link. Both labels sit in one grid cell, so the link width never changes; the
  letter rows are `aria-hidden` and an `sr-only` copy carries the name. Reduced
  motion: no letter or sparkle motion, the label fades to the accent colour and
  the sparkle fades in.
- Never hidden for good: an element already in the viewport (or above it) when
  the page starts is shown at once, without animation, so the first screen
  and the LCP never wait for JavaScript. Elements scrolled past by an anchor
  jump are revealed; elements stuck in the bottom band of a short page are
  revealed at the page end; elements added later (filters, pagination, client
  renders) are picked up by a MutationObserver. Hidden states only apply with
  `:root[data-motion]` (set after hydration) on `screen`.
- 3D salon hero: one continuous camera path (`scripts/hero-scene/camera.json`)
  drawn live, so every refresh shows its own picture. The camera follows the
  scroll with a short, frame-rate independent ease and stops drawing when it
  rests. All light is baked; nothing in the scene is lit at run time. When a
  device cannot keep up, the resolution drops, never the frame rate. The poster
  is the first view of the same scene, so the hand-over is invisible; reduced
  motion, Save-Data, weak devices and a lost WebGL context keep the poster.
- Uploaded hero film: the canvas always shows one frame at its own size, moved by the
  camera motion measured between the frames (`lib/motion/film-warp.ts`), so the
  picture follows every refresh instead of stepping from frame to frame. Two
  frames are never blended; the neighbour frame only fills the edge a moved
  frame leaves open. The film always comes to rest on a whole, unmoved frame.
  Progress is measured from the sticky stage, never from `innerHeight`: a phone
  hiding its address bar must not move the film.
- A new film or a new encode runs `python scripts/hero-pace.py` first and
  `python scripts/hero-motion.py <film folder> --write --version <n>` second.
- Hover inside a group on the public site is `still:group-pointed:*`, never
  `group-hover:*`: with `group-hover` Chrome restyles the whole page every time
  a scroll starts or stops (`tests/hover-gate.test.ts`).
- Continuous motion: only the booking band glow floats (`--motion-ambient`
  22s, transform only) and it pauses off screen.
- Smooth scroll: Lenis (about 5 KB gzip, loaded after hydration as its own
  chunk) on fine pointers without reduced motion; touch and reduced motion use
  native scrolling. It honours `scroll-margin-top` on anchors; the
  lightbox stops it through `lockScroll()` and carry
  `data-lenis-prevent`.
- `prefers-reduced-motion: reduce`, no script, a short viewport or print:
  everything renders in its final state, no float. Reveal states apply to
  `screen` only, and `.defer-render` sections are visible when printing.
- Full-page screenshots leave `.defer-render` sections and the sticky desktop
  footer blank (the browser skips content far from the viewport). That is a
  capture artifact, not what a visitor sees: scroll each section into view, or
  inject `.defer-render{content-visibility:visible}` before a full-page capture.
- Ornaments are absolutely positioned or sit in fixed size cells with an
  aspect ratio, so they never shift layout.

## 7. Performance notes

- The hero photo is the LCP element: `loading="eager"`, `fetchPriority="high"`,
  `quality={60}` (`images.qualities` allows 60 and 75). Do not use the
  deprecated `priority` prop.
- Home sections below the hero carry `defer-render` (`content-visibility:
auto`), so their images and paint wait until they approach the viewport.
- Inline ornaments cost HTML twice (markup and RSC payload). Prefer the small
  line ornaments on shared or heavy pages; large ones (peony, magnolia) only
  on the one page that shows them. Path coordinates are rounded by
  `pnpm ornaments:build`.
- The display font is subset to weights 300 to 400; use 400 for headings.

## 8. Do and don't

Do:

- Vary section rhythm: rail, split, mosaic, band, list. Alternate white and
  cream backgrounds.
- Use real photos cropped to 4:5 or the arch; never stretch.
- Keep one blush card per row and one ornament per section.
- Keep 390px designed: full bleed rails with the gutter as padding, stacked
  hero with the arch photo, 44px touch targets.
- Put facts only from the owner; unknown values stay `[placeholder]`.

Don't (banned looks):

- Purple or indigo, generic SaaS gradients, flat rainbow gradients.
- Glassmorphism beyond the two hero chips.
- Centred-everything sections, a uniform three card grid for every section.
- Spa stones, orchids, faces, lips or cosmetics bottles as decoration.
- Emoji anywhere, filler copy, invented prices, hours, reviews or numbers.
- Decorative animation that loops, carries no information or animates layout
  properties.

## 9. Local screenshots with real photos

`pnpm db:seed:local-media` (local only) uploads the photos in
`LOCAL_MEDIA_DIR` to the local bucket and fills the gallery, the master (only
facts from the salon's Instagram), covers for the placeholder services and the
public contacts. It hides the `[placeholder]` demo masters and reviews (pass
`--keep-placeholders` to keep them). The photos are client media and are never
committed.
