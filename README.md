# Slow Reading Club

Read and annotate with your friends. Hand-drawn marginalia, passed from reader to reader. AI-free.

**Live:** https://quiquae.github.io/slow-reading/ (start a club) · https://quiquae.github.io/slow-reading/woolf/ (the first piece: Virginia Woolf, "How Should One Read a Book?", Yale Review, 1926).

- Draw in the margins with ink, brown ink, pencil or quill; on a trackpad, hold the space bar and glide.
- Select words to highlight them or add a note; long notes fold into slips of paper.
- Pass the copy: write an inscription and send the link. Your friend sees every mark so far and adds their own. No names.
- Print it: every page prints cleanly with its marks and notes.
- Start a club: everyone with the club link reads one copy together, each reader's notes in their own hand. No accounts, no names.
- Join the club with your email at the end of the essay.

## How it's made
- `index.html` is the front page (`src/landing.html`); `woolf/index.html` is the reading page, built by `src/build.py` from `src/template.html`, `src/essay.txt` and `src/seed/seed.json`.
- `api/` is a small Cloudflare Worker with a D1 database: clubs, passed copies and the sign-up list.
- Built on [perfect-freehand](https://github.com/steveruizok/perfect-freehand) (MIT), [lz-string](https://github.com/pieroxy/lz-string) (MIT) and the [IM Fell types](https://fonts.google.com/?query=IM+Fell) (OFL).
- The manicule is traced from Andrew Boorde's *Breviarie of Health* (1547), public domain via Wikimedia Commons.

The first reader's marks in this demo were made for testing and will be replaced by real readers' before launch.
