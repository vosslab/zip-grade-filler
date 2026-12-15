# zip-grade-filler

Instructors can turn a class roster into printable ZipGrade answer sheets with each student's
name, ID, and ID bubbles already filled. The packet contains one US Letter page per student and
a blank answer key on the last page. The roster stays on your computer.

## From roster to answer sheet

This sample roster produces two sheets. The first shows Ada Example and `001234567`, with one
matching bubble filled in each ID column. The second shows Sam Example and `987654321`. Both sheets
have blank answer bubbles.

```csv
First Name,Last Name,Student ID
Ada,Example,001234567
Sam,Example,987654321
```

- Use the official 50-question V2 PDF for IDs up to five digits or the 100-question V2 PDF for IDs
  up to nine digits. The 20-question form has no ID grid.
- Add the same one-line instruction to every sheet in 9-point Atkinson Hyperlegible Next.
- The local 100-question V3 PDF already uses Atkinson for the numbers. On V2 forms, use
  `--number-font atkinson` to change the question numbers and ID grid labels.

## Quick start

Use Bash and Python 3.12 from the checkout. Create `LOCAL_ONLY/`, save the sample CSV above as
`LOCAL_ONLY/readme_example.csv`, and save the official 100-question V2 PDF there as
`ZipGrade100QuestionV2.pdf`. [ZipGrade answer sheet downloads](https://www.zipgrade.com/forms/)

```bash
source source_me.sh && python3 -m pip install -r pip_requirements.txt
source source_me.sh && python3 fill_zip_grade.py \
    --roster LOCAL_ONLY/readme_example.csv \
    --template LOCAL_ONLY/ZipGrade100QuestionV2.pdf \
    --output output/readme_example.pdf \
    --comment "Skip 9 questions by leaving them blank"
```

The command writes `output/readme_example.pdf` with the comment above both forms. For a real quiz,
use the numeric IDs assigned in ZipGrade, select the matching form in the app, and print one page
at Actual Size on white Letter paper. Scan that page in ZipGrade before printing the packet.

## Documentation

- Check CSV columns, CLI options, and the Python library example. [docs/USAGE.md](docs/USAGE.md)
- See changes to the tool. [docs/CHANGELOG.md](docs/CHANGELOG.md)
- Check how ZipGrade assigns numeric IDs and imports students.
  [ZipGrade student setup](https://support.zipgrade.com/hc/en-us/articles/201494165-How-do-I-enter-edit-import-students)

## License

The source code uses the MIT license. [LICENSE.MIT](LICENSE.MIT)

The bundled Atkinson Hyperlegible Next font uses the
[SIL Open Font License](https://openfontlicense.org/).
