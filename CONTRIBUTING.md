# Contributing

Ideas, fixes and bug reports are welcome. Open an issue and say what you asked Claude, what you expected, and what happened. Leave out student names, course IDs and anything from a private school document.

## Changing a skill

1. Edit the files in `<folder>/skills/<skill>/`.
2. Run the checks. They need Python 3 and nothing else.

   ```
   python3 tools/check.py
   python3 tools/package.py
   ```

   `check.py` looks for broken file references and private details such as emails and school Canvas addresses. To have it watch for your own words too (names, your school), list them in `tools/private-words.txt`. Git ignores that file. `package.py` rebuilds the zips people download.
   If you change `canvas-accessibility`, run its tests too. They build a made-up course full of barriers and check what's found and fixed.

   ```
   pip install beautifulsoup4 pypdf python-docx python-pptx reportlab Pillow pikepdf
   python3 tests/test_accessibility.py
   node tests/test_canvas_live.mjs
   ```
3. Add a line to [CHANGELOG.md](CHANGELOG.md) and open a pull request.

## House rules

- Write the way you'd explain it to a colleague. Short sentences, plain words.
- Back a research claim with a public link, or mark it `[H]` for "rule of thumb."
- Don't paste text from a licensed rubric, a paid course, or a book.
- Anything that changes a live course needs the person's approval first.
