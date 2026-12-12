# Adding an asset

1. Fork this repository and add a folder `listings/<your-asset>/`. The folder name becomes the
   page's address (`acrogame.dev/assets/<your-asset>/`): lowercase words joined by hyphens.
2. Put in it an `asset.json`, one or more preview images, and either a `files/` folder with the
   asset itself or a `download` URL in `asset.json` (for anything over 100 MB, or hosted elsewhere).
3. Run `python3 check.py <your-asset>` until it passes.
4. Open a pull request. We check that it loads in Acro and that the license is right, then merge it;
   it's in the store from the site's next deploy.

To update an asset, change its files, raise `version` and set `updated` in the same pull request.

## asset.json

```json
{
  "name": "Low-poly Forest Kit",
  "summary": "One line, shown on the card.",
  "description": "What's in it, how to use it in Acro, anything people should know.",
  "category": "3d-models",
  "tags": ["low-poly", "nature"],
  "author": {"name": "Your name", "url": "https://…"},
  "license": "CC0-1.0",
  "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
  "version": "1.0.0",
  "acro": "1.0+",
  "updated": "2026-12-11",
  "images": ["cover.png", "preview-2.png"],
  "source": "https://github.com/…"
}
```

| Field | | |
| --- | --- | --- |
| `name`, `summary`, `description` | required | `summary` is the card's one line |
| `category` | required | `3d-models`, `2d-art`, `materials`, `audio`, `vfx`, `ui`, `scripts`, `templates`, `tools` |
| `author` | required | `{"name": …, "url": …}`; `url` optional |
| `license` | required | an SPDX id such as `CC0-1.0`, `CC-BY-4.0`, `MIT`, `MPL-2.0`; `license_url` optional |
| `version`, `acro`, `updated` | required | `1.2.3`; the Acro versions it works with (`1.0+`); an ISO date |
| `download` or `files/` | one required | an https URL, or a folder we zip as `<slug>-<version>.zip` |
| `tags`, `images`, `source`, `links` | | `links` is `[{"label": …, "url": …}]` |
| `price_usd` | | reserved for paid listings, which aren't open yet: leave it out |

The description takes a small Markdown: paragraphs, `- ` lists, `## ` headings, fenced code blocks,
`**bold**`, `` `code` `` and `[links](https://…)`.

Images: PNG, JPEG, WebP, GIF or SVG, at most 5 MB each; 16:9 looks best (1600 × 900 is plenty).

## What we accept

- Things you made, or have the right to share, under a license that lets people use them in their
  games. If part of it is someone else's work, say whose and under which license in the description
  and include their license file in `files/`.
- Assets that load in Acro as they are: glTF/GLB or OBJ models, PNG or JPEG textures, `.material`
  files, WAV or OGG audio, Swift game code, editor builder files and projects. Keep the `.meta`
  files: they hold the asset IDs that let materials and scenes find their textures and models.
- No programs or scripts to run (`.exe`, `.sh`, `.dylib` and the like), and nothing over 100 MB in
  `files/`.

Questions? Ask on [Discord](https://discord.gg/ZxSVjbMn3).
