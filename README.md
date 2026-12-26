# Mines of Moria (Khazad-dûm)

A dark subterranean Antigravity UI theme set deep beneath the Misty Mountains in the Great Hall of Dwarrowdelf — abyssal basalt stone, mithril-silver text, and Balrog-ember accents, backed by a photorealistic animated SVG of the Bridge of Khazad-dûm.

> **Where's Light Mode?**
> *You're three miles under the Misty Mountains — the only light mode down here is a Balrog.* (If you want daylight, head over to [The Shire](https://github.com/devicenul/shire-theme-agy) or [Rivendell](https://github.com/devicenul/rivendell-agy-theme).)

![Mines of Moria — Dark](docs/preview-dark.jpg)

*Static preview of the Bridge of Khazad-dûm — inside Antigravity, dust motes drift through the lone shaft of cavern light, chasm mist curls up from the gulf, and every once in a while something ancient and fiery stirs far below.*

## What's Inside

- **Dwarrowdelf Basalt & Mithril Palette (`moria-dark`)** — Abyssal stone (`#0b0e12`), carved slate cards (`#131820`), mithril-silver text (`#dfe6ee`), Balrog-ember primary accents (`#ff5a1f`), torch-gold inline code (`#f2cb82`), and pale cavern-light links (`#82bce6`). Every pair passes WCAG 2.1 contrast checks automatically.
- **Animated Home & Chat Backdrops** (`<= 400 KiB` each, zero JS, full `prefers-reduced-motion` support):
  - **Shaft of Cavern Light:** A narrow beam of pale silver-blue light pouring down from a high cleft in the roof with tiny dust motes drifting lazily through the beam.
  - **Abyssal Chasm Mist:** Cool subterranean vapor curling slowly up from the bottomless gulf beneath the Bridge of Khazad-dûm.
  - **Shadow & Flame (Bonus):** Once in a long while (`67s` cycle), a deep fiery crimson-orange underglow, bridge-arch rim reflection, and rising embers flare up from far below the Bridge — the Balrog stirring in the depths — before sinking back into darkness (softened on Chat for calm readability).

## How to Install

### Option 1: From a Release Zip (Easiest)

1. Download `moria-theme.zip` from the [Releases](https://github.com/devicenul/moria-agy-theme/releases) page — or if you want all nine realms of Middle-earth in a single install, grab the [Middle-earth Theme Bundle (`devicenul/lotr-agy-theme`)](https://github.com/devicenul/lotr-agy-theme).
2. Unzip it into your Antigravity plugins folder so you end up with:
   ```text
   ~/.gemini/config/plugins/moria/
     plugin.json
     README.md
     themes/moria-dark.json
     assets/moria-home.svg
     assets/moria-chat.svg
   ```

### Option 2: Straight from This Repo

```bash
git clone https://github.com/devicenul/moria-agy-theme.git
mkdir -p ~/.gemini/config/plugins/moria
cp -r moria-agy-theme/{plugin.json,README.md,themes,assets} ~/.gemini/config/plugins/moria/
```

## Applying & Reverting

- **Apply:** Open **Plugins** in Antigravity, enable **Mines of Moria**, and click **Apply** on the theme card (or select **Mines of Moria** under **Settings > Appearance > Preset**). Open **New chat** (Home) or any conversation to preview both backdrops.
- **Revert:** Switch back to `Default` under **Settings > Appearance > Preset**, or disable/delete `~/.gemini/config/plugins/moria/`.

## Tweaking & Rebuilding

Built deterministically with stdlib Python 3:

```bash
python3 -B tools/generate.py
```

Regenerates `themes/moria-dark.json`, `assets/moria-home.svg`, and `assets/moria-chat.svg`, and validates WCAG contrast, XML well-formedness, and the `<= 400 KiB` SVG budget (identical to [CI](.github/workflows/build.yml)).
