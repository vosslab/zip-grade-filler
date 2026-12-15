#!/usr/bin/env python3
"""Create a printable packet of filled ZipGrade sheets."""

# Standard Library
import csv
import pathlib
import argparse

# Local repo modules
import zip_grade_filler.forms
import zip_grade_filler.roster


#============================================
def parse_args() -> argparse.Namespace:
	"""Parse input, output, and print options."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument(
		"-r", "--roster", dest="roster", type=pathlib.Path, required=True, help="Roster CSV",
	)
	parser.add_argument(
		"-t", "--template", dest="template", type=pathlib.Path, required=True, help="Blank V2 PDF",
	)
	parser.add_argument(
		"-o", "--output", dest="output", type=pathlib.Path, required=True, help="Output PDF",
	)
	parser.add_argument(
		"-n", "--number-font", dest="number_font", choices=("original", "atkinson"),
		default="original", help="Font for question numbers and ID grid row labels",
	)
	parser.add_argument(
		"-c", "--comment", dest="comment", default="", help="One line of text above each form",
	)
	parser.add_argument("-l", "--class", dest="class_name", default="", help="Class name")
	parser.add_argument("-q", "--title", dest="title", default="", help="Title in the Quiz field")
	parser.add_argument("-d", "--date", dest="date", default="", help="Exam date")
	parser.add_argument(
		"-i", "--ink", dest="ink", choices=zip_grade_filler.forms.INK_COLORS,
		default="black", help="Color of the added text and filled ID bubbles",
	)
	args = parser.parse_args()
	if args.output.resolve() == args.roster.resolve():
		parser.error("Choose an output path distinct from the roster.")
	return args


#============================================
def main() -> None:
	"""Read the roster and generate the requested packet."""
	args = parse_args()
	atkinson_numbers = args.number_font == "atkinson"
	try:
		students = zip_grade_filler.roster.read_roster(args.roster)
		count = zip_grade_filler.forms.write_packet(
			students, args.template, args.output, atkinson_numbers=atkinson_numbers,
			comment=args.comment, class_name=args.class_name, title=args.title, date=args.date,
			ink=args.ink,
		)
	except (OSError, ValueError, csv.Error) as error:
		raise SystemExit(f"Error: {error}") from error
	print(f"Wrote {count} answer sheets to {args.output}")


if __name__ == '__main__':
	main()
