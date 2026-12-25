# BankPrivacy Lab on GitHub Pages

The original dashboard and C6.1.0 research archive stay in place. The web release uses a separate copy of the dashboard with its bundled aggregate evidence. The preparation script adds the project URL prefix, link preview metadata and links to the bilingual study. No row-level input or training job is needed.

## Build in a clean staging directory

Run from the repository root with Python 3, Node.js 24 and npm. Use an empty sibling directory to isolate generated files.

```sh
python3 web-release/prepare.py ../bankprivacy-web
cd ../bankprivacy-web
npm ci
npm run build
npm test
npm run typecheck
touch out/.nojekyll
```

The build checks 13 aggregate JSON datasets and generates a static Next.js export. To test the project path, serve the following directory locally.

```sh
mkdir -p preview
ln -s ../out preview/fjcai-banking-privacy-recovery
python3 -m http.server 8275 --directory preview --bind 127.0.0.1
```

Visit [the local dashboard](http://127.0.0.1:8275/fjcai-banking-privacy-recovery/). Check all seven views, including navigation between views and direct links on narrow and wide screens.

## Release

The Pages source is the root of the separate `gh-pages` branch. Publish only the contents of `out/`, including `.nojekyll`, in a normal commit on that branch. GitHub's Pages deployment action runs on push. Never copy the project root, raw inputs, build cache or training outputs to the web branch. Check the [deployment](https://henryledsai.github.io/fjcai-banking-privacy-recovery/) against the local export.
