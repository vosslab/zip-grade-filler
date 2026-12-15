# Fill ZipGrade answer sheets

The filler supports the original [ZipGrade V2 answer sheet PDFs](https://www.zipgrade.com/forms/).
`ZipGrade50QuestionV2.pdf` fits IDs up to five digits. `ZipGrade100QuestionV2.pdf` fits IDs up to nine
digits. The local `ZipGrade100QuestionV3.pdf` also fits nine digits and has Atkinson numbering built
in. Pass that PDF to `--template`. Its companion `ZipGrade100QuestionV3.odg` is the editable source.
Use the 100-question answer sheet setting in ZipGrade for V3.

Use a UTF-8 CSV with `First Name`, `Last Name`, and either `ZipGrade ID` or `Student ID` columns.
If both ID columns are present, the filler uses `ZipGrade ID`. Other columns are optional.

```csv
First Name,Last Name,Student ID
Ada,Example,001234567
Sam,Example,987654321
```

Run from the checkout after installing the dependencies.

```bash
source source_me.sh && python3 -m pip install -r pip_requirements.txt
source source_me.sh && python3 fill_zip_grade.py \
    --roster LOCAL_ONLY/roster.csv \
    --template LOCAL_ONLY/ZipGrade100QuestionV2.pdf \
    --output output/answer_sheets.pdf
```

The tool writes one US Letter page per student in CSV order. It preserves leading zeros and pads
shorter IDs with zeros on the left to fill the grid. IDs must match the numeric IDs assigned in
ZipGrade. Oversize, missing, and duplicate IDs stop packet generation.

The last page of `output/answer_sheets.pdf` is a blank answer key. It uses the same template and exam
details, prints `Answer Key` in the name field, and leaves the ID and answer bubbles blank for you to
fill in by hand.

Names and printed ID digits use Atkinson Hyperlegible Next. On V2 forms, add
`--number-font atkinson` to use the same font for question numbers and the digit labels beside the
ID grid. V3 uses the numbering from the supplied PDF. The embedded font is
distributed under the [SIL Open Font License](https://openfontlicense.org/).

Add `--comment "Skip 9 questions by leaving them blank"` to print the same one-line instruction
above every form in 9-point Atkinson Hyperlegible Next.

Use `--class`, `--title`, and `--date` to add exam details. The title goes in the Quiz or Title field. On
the 100-question form, the date appears above the form because it has no Date field.
Use `--ink extra-dark-blue` for added text and ID bubbles in the palette's Extra dark Blue
(`#001966`). The template and optional Atkinson numbering use their original grayscale and black.

Keep rosters and template PDFs in the ignored `LOCAL_ONLY/` directory and filled PDFs in the ignored
`output/` directory. Print at Actual Size on white Letter paper. Print and scan one sheet with the
matching quiz settings before printing the packet.

## Reuse exam settings

Save settings for each exam in a YAML file such as `LOCAL_ONLY/exam.yml`.

```yaml
roster: roster.csv
template: ZipGrade100QuestionV3.pdf
output: ../output/final_exam.pdf

class_name: Genetics 351/451
title: Final Exam
date: "Dec 15, 2026"
comment: Skip 9 questions by leaving them blank
ink: extra-dark-blue
```

```bash
source source_me.sh && python3 fill_zip_grade.py --config LOCAL_ONLY/exam.yml
```

`roster`, `template`, and `output` are required. Paths in YAML are relative to that file. Quote dates
and other values that YAML might read as numbers or booleans. For V2 forms, set `number_font: atkinson`
to use Atkinson numbering. Any flags you pass with `--config` override the corresponding YAML
settings. Paths passed as flags are relative to the current working directory.

## Use from Python

The root script `fill_zip_grade.py` imports the reusable code in `zip_grade_filler/`.
The bundled font and license live under `assets/fonts/atkinson_next/`.
Run Python from the checkout after installing the dependencies above.

```python
import zip_grade_filler.forms
import zip_grade_filler.roster

students = zip_grade_filler.roster.read_roster("LOCAL_ONLY/roster.csv")
student_count = zip_grade_filler.forms.write_packet(
	students, "LOCAL_ONLY/ZipGrade100QuestionV2.pdf", "output/answer_sheets.pdf",
	comment="Skip 9 questions by leaving them blank",
	include_answer_key=True,
)
```

Pass `include_answer_key=True` to append the blank key from Python.
