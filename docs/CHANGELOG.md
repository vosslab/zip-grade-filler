# Changelog

## 2026-12-15

### Additions and New Features

- Generate one printable ZipGrade V2 sheet per CSV roster entry using the CLI or Python library.
  Fill the name, ID digits, and ID bubbles on the official 50- and 100-question PDFs.
- Offer Atkinson Hyperlegible Next for question numbers and ID grid labels.
- Print an optional one-line comment above each form in 9-point Atkinson Hyperlegible Next.
- Fill the class, quiz title, and date, and allow extra-dark blue ink for added text and ID bubbles.
- Fill the local 100-question V3 PDF using its built-in Atkinson numbering.
- Read reusable exam settings from YAML with `--config`.
- Append a one-page blank answer key to each CLI-generated student packet. The key matches the
  packet's template and exam details and leaves the ID and answer bubbles blank.

### Behavior or Interface Changes

- Run the CLI from the repo-root executable `fill_zip_grade.py`, which imports the library.

### Fixes and Maintenance

- Document the roster-to-PDF workflow with a runnable two-student example in [README.md](../README.md).
- Keep the bundled Atkinson font and its license in the root `assets/fonts/` directory.
