# Acro assets

The listings of the [Acro asset store](https://acrogame.dev/assets/): free models, materials, sounds,
scripts and starter projects for [Acro](https://github.com/acro-game-engine/engine), the 2D and 3D
game engine written in Swift.

Each asset is a folder in `listings/`. The store at acrogame.dev is built from this repository, so
adding an asset is a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

```
listings/<slug>/
  asset.json        what it is, who made it, its license and version
  cover.png …       preview images, named in asset.json (the first is the cover)
  files/            the asset itself, zipped and hosted by acrogame.dev
                    (or leave it out and give a "download" URL)
check.py            the rules every listing has to pass (CI runs it on each pull request)
```

```sh
python3 check.py                 # check every listing
python3 check.py my-asset        # check one
```

## Licenses

Each asset is under the license named in its own `asset.json` (and any license file in its
`files/`). `check.py` and the repository's other files are under the
[Mozilla Public License 2.0](LICENSE).

## Using the store from tools

https://acrogame.dev/assets/index.json lists every asset with its page, download URL, size and
SHA-256.
