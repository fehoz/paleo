# paleo
Need five colours that actually belong together? paleo takes one base colour and builds a palette around it, with swatch locking and export to CSS, JSON or GIMP.

This README is organised around the questions people tend to ask, so skip to whichever one you need.

## How do I run it?

From a checkout of the source:

```
python3 app.py
```

From a release, download `paleo.pyz` on the Releases page and run `python3 paleo.pyz`.

paleo needs Python 3.8 or newer with tkinter. Windows and macOS installers from python.org include it already. Debian and Ubuntu users should install it with `sudo apt install python3-tk`. There are no other dependencies.

## What does it make?

Each palette has exactly five colours. The first is always your base colour, and the other four depend on the scheme you choose from the drop-down:

| Scheme | What you get |
| --- | --- |
| complementary | The base, its opposite on the colour wheel, then a darker version of each, and a pale tint of the base |
| analogous | The base plus four neighbours, at 30 and 60 degrees on either side |
| triadic | The base and two colours a third of a turn away, plus darker versions of those two |
| shades | The base and four lightness steps of the same hue, from near-black to near-white |

All the maths happens in HSL, so hue shifts keep saturation and lightness steady. The results are tidy but not magic. Treat them as a starting point and nudge individual swatches afterwards.

## How do I use locks?

Under each swatch is a Lock box. A locked swatch keeps its colour when you press Generate or change the scheme, while unlocked ones are replaced.

A typical flow: generate a triadic palette, decide you love the second colour, lock it, then switch to analogous. The locked slot stays put and the rest reshuffle around the new scheme.

Click a swatch to adjust it by hand with the operating system's colour chooser. A swatch you edit this way locks itself automatically, so the next Generate does not overwrite your work. Untick the box to release it.

Position matters. A lock belongs to the slot, not to the colour. If you lock slot three and then switch scheme, slot three still holds your colour, even though the new scheme would have put something else there.

## How do I export?

Three buttons along the bottom write the current five colours to a file you choose.

**CSS** produces custom properties you can paste into a stylesheet:

```
:root {
  --palette-1: #3498db;
  --palette-2: #0e344e;
}
```

**JSON** writes an object with a name and an array of uppercase hex strings, handy for scripts and design tokens.

**GPL** writes a GIMP palette file. Drop it into GIMP's palettes folder, or into Inkscape's, Krita's or Aseprite's, since they all read the same format.

Each swatch is named color-1 to color-5 in the GPL output. Rename them inside GIMP if you want something friendlier.

## How do I keep a palette?

Press Save palette, type a name, and it goes into the Saved drop-down at the bottom right. Choosing a name from that list loads the five colours back. Saving under an existing name replaces it.

Saved palettes live in a single JSON file:

- Linux and macOS: `~/.config/paleo/palettes.json`
- Windows: `%APPDATA%\paleo\palettes.json`

You can back it up, edit it, or share it. Each entry is a name pointing to a list of five hex strings. Entries with the wrong number of colours or malformed values are ignored when loaded.

Lock states and the last base colour are not remembered between runs; only named palettes are.

## Which keys work?

| Key | Effect |
| --- | --- |
| Enter, in the base field | Generate |
| Ctrl+G | Generate |
| Ctrl+S | Save palette |
| Ctrl+E | Export as CSS |

The base field wants a six-digit hex code with a leading hash, such as `#3498DB`. If it does not match, the status line under the swatches tells you instead of changing anything.

## What can't it do?

- Palettes are fixed at five colours; there is no setting for more or fewer.
- There is no contrast checking and no accessibility scoring.
- Colour names are not generated, so exports use numbered names.
- Conversions use simple HSL, not perceptual spaces such as OKLCH, so lightness steps can look uneven across hues like yellow and blue.
- No alpha channel and no gradients.
- File dialogs and the colour chooser come from your operating system, so their appearance differs from one platform to another.
- No undo. If you replace a colour you liked, regenerate or reload a saved palette.

## Why are the shades darker than I expected?

The shades scheme uses fixed lightness targets of 18, 34, 72 and 88 percent, independent of the base. A very light base will therefore still produce a dark first shade. That keeps the spread predictable.

## Why does the base sometimes shift by a digit when I regenerate?

Hex values are converted to floating-point HSL and back, then rounded. The base itself should survive intact, but derived colours can differ from what another tool computes by one unit per channel.

## What's next?

- A choice of palette size
- A contrast checker for text on swatches
- Copy a single swatch to the clipboard
- Remembering lock state in saved palettes

## Licence

MIT. The full text accompanies the release as a separate file.
