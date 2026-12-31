
<img width="100%" alt="banner" src="https://github.com/user-attachments/assets/018ae80b-f20f-4608-91c9-f0e5c582534b" />

# Brand Assets

Shared brand assets for the Archeum project. Consumed as a git submodule
by every Archeum repo that ships branded imagery (the apps, the website,
future third-party tools that want to reference the marks correctly).

## Structure

```
banners/         Archeum brand banners (hero images, repo headers).
logos/           Archeum logo variants (the gold circle with the A, colour
                 themes) and Arc's mark (below).
apps/archeum/    Archeum app-specific brand: launcher icon layers,
                 in-app logo, banner, and `words.png`, the word ARCHEUM lit and
                 edged as the mark is, over a faint shadow in a margin of 106
                 px. `tool/archeum_words.py` makes it from
                 `logo_master_4096.png`: make it again when the mark changes.
apps/social/     Social app-specific brand: the cyan sphere icon and its
                 variants (grayscale / monochrome / nobg / glow / padded),
                 plus the Social wordmark and hover states.
apps/social/app/ The three pictures the Social app ships, at the size it draws
                 them: the app bar's mark, the icon the Archeum app lists Social
                 by, and the sign-in screen's still orb. Made from
                 `grayscale_nobg.png`, `icon.png`, and `social_hover_gs.png`: make
                 them again when one of those changes.
badges/          The weightless-app badge as SVG (below).
```

## The weightless-app badge

A weightless app is an app built on Archeum. It runs without servers of its
own: the data people make in it lives on their own devices, and Archeum
carries it between them. Any weightless app may show the badge. Inside a
Flutter app, use the SDK's `WeightlessBadge` widget, which also opens the
sheet that explains the term. These SVGs are for everywhere else: store
listing graphics, websites, print. Their text is outlined, so they need no
fonts.

The badge is one line, "A weightless app · ARCHEUM", for the foot of a store
screenshot or a landing page, a footer, an about page or a row of other
badges. Pick the file by what it sits on:

- `weightless-badge-light.svg` on light backgrounds,
  `weightless-badge-dark.svg` on dark ones.
- `weightless-badge-mono-black.svg` and `weightless-badge-mono-white.svg`
  where the gold or a filled badge would clash, and for one-colour print.

Use them as they are: no recolouring, restyling or rewording. They are
exported from the widget (`make badge-svg` in flutter-sdk), so a change to
the badge is made there.

## Arc's mark

Arc, the currency, has a mark of its own: the A of the Archeum logo and
the arc between its legs, in the same gold. It goes beside an amount of
Arc or the word Arc, wherever an app shows one. Flutter apps draw it
with the SDK's `ArcMark` widget. The files in `logos/` are for
everything else: `arc_mark.svg` for the web and print, the
`arc_mark_<size>.png` files (20, 30 and 42 dp, each at 1x, 2x and 3x)
for native screens and listings, and `arc_mark.png` (256 px) for the
Archeum app's native approval sheet. They are exported from the widget
(`make arc-mark` in flutter-sdk).

Non-brand assets (fonts, generic UI icons, design-source files) live
in each consumer repo under that repo's own `assets/` directory. This
repo is only for artwork that carries Archeum or Social trademark weight.

## Adding as a submodule

From a consumer repo's root:

```bash
git submodule add https://github.com/archeum-dev/brand.git brand
```

Then reference paths as `brand/banners/banner.png`,
`brand/apps/archeum/logo.png`, etc.

**Updating** after the brand repo changes:

```bash
git submodule update --remote brand
git add brand && git commit -m "Bump brand assets"
```

**Cloning a consumer repo** with submodules initialised:

```bash
git clone --recurse-submodules <repo>
# or, after a plain clone:
git submodule update --init --recursive
```

## License and trademark

Source code in sibling repositories is open source under various licenses
(see each repo's `LICENSE`). **Those grants do not extend to the contents
of this repository.** See `NOTICE.md` for the full trademark policy:
the Archeum and Social names, logos, and visual identities remain
trademarks of the Archeum project and are not granted by the source
licenses of consumer repos.

If you're forking one of the Archeum apps, rebrand before shipping:
replace the `brand/` submodule reference with your own assets.
