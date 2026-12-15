# Fill ZipGrade answer sheets

Use the original [ZipGrade V2 answer sheet PDFs](https://www.zipgrade.com/forms/).
`ZipGrade50QuestionV2.pdf` fits IDs up to five digits. `ZipGrade100QuestionV2.pdf` fits IDs up to nine
digits. Use the matching answer sheet setting for the quiz in ZipGrade.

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

Names and printed ID digits use Atkinson Hyperlegible Next. Add `--number-font atkinson` to use the
same font for question numbers and the digit labels beside the ID grid. The embedded font is
distributed under the [SIL Open Font License](https://openfontlicense.org/).

Add `--comment "Skip 9 questions by leaving them blank"` to print the same one-line instruction
above every form in 9-point Atkinson Hyperlegible Next.

Use `--class`, `--title`, and `--date` to add exam details. The title goes in the Quiz field. On
the 100-question form, the date appears above the form because it has no Date field.
Use `--ink extra-dark-blue` for added text and ID bubbles in the palette's Extra dark Blue
(`#001966`). The template and optional Atkinson numbering use their original grayscale and black.

Keep rosters and template PDFs in the ignored `LOCAL_ONLY/` directory and filled PDFs in the ignored
`output/` directory. Print at Actual Size on white Letter paper. Print and scan one sheet with the
matching quiz settings before printing the packet.

## Use from Python

The root script `fill_zip_grade.py` imports the reusable code in `zip_grade_filler/`.
The bundled font and license live under `assets/fonts/atkinson_next/`.
Run Python from the checkout after installing the dependencies above.

```python
import zip_grade_filler.forms
import zip_grade_filler.roster

students = zip_grade_filler.roster.read_roster("LOCAL_ONLY/roster.csv")
page_count = zip_grade_filler.forms.write_packet(
	students, "LOCAL_ONLY/ZipGrade100QuestionV2.pdf", "output/answer_sheets.pdf",
	comment="Skip 9 questions by leaving them blank",
)
```
