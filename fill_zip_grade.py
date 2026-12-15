#!/usr/bin/env python3
"""Create a printable packet of filled ZipGrade sheets and a blank answer key."""

# Standard Library
import csv
import pathlib
import argparse

# Local repo modules
import zip_grade_filler.config
import zip_grade_filler.forms
import zip_grade_filler.roster


#============================================
def parse_args() -> argparse.Namespace:
	"""Parse input, output, and print options."""
	parser = argparse.ArgumentParser(description=__doc__, argument_default=argparse.SUPPRESS)
	parser.add_argument(
		"-f", "--config", dest="config", type=pathlib.Path, default=None, help="YAML file with exam settings",
	)
	parser.add_argument(
		"-r", "--roster", dest="roster", type=pathlib.Path, help="Roster CSV",
	)
	parser.add_argument(
		"-t", "--template", dest="template", type=pathlib.Path, help="Blank V2 or supported V3 PDF",
	)
	parser.add_argument(
		"-o", "--output", dest="output", type=pathlib.Path, help="Packet PDF with the blank key on the last page",
	)
	parser.add_argument(
		"-n", "--number-font", dest="number_font", choices=("original", "atkinson"),
		help="Font for question numbers and ID grid row labels on V2 forms",
	)
	parser.add_argument(
		"-c", "--comment", dest="comment", help="One line of text above each form",
	)
	parser.add_argument("-l", "--class", dest="class_name", help="Class name")
	parser.add_argument("-q", "--title", dest="title", help="Exam title")
	parser.add_argument("-d", "--date", dest="date", help="Exam date")
	parser.add_argument(
		"-i", "--ink", dest="ink", choices=zip_grade_filler.forms.INK_COLORS,
		help="Color of the added text and filled ID bubbles",
	)
	args = parser.parse_args()
	return args


#============================================
def write_exam(exam: zip_grade_filler.config.ExamConfig) -> int:
	"""Read the roster and generate the packet with a blank key at the end."""
	students = zip_grade_filler.roster.read_roster(exam.roster)
	count = zip_grade_filler.forms.write_packet(
		students, exam.template, exam.output, atkinson_numbers=exam.number_font == "atkinson",
		comment=exam.comment, class_name=exam.class_name, title=exam.title, date=exam.date, ink=exam.ink,
		include_answer_key=True,
	)
	return count


#============================================
def main() -> None:
	"""Resolve print settings and run the packet generator."""
	args = parse_args()
	overrides = {key: value for key, value in vars(args).items() if key != "config"}
	try:
		exam = zip_grade_filler.config.resolve_exam(args.config, overrides)
		count = write_exam(exam)
	except (OSError, ValueError, csv.Error) as error:
		raise SystemExit(f"Error: {error}") from error
	print(f"Wrote {count} student answer sheets and a blank answer key to {exam.output}")


if __name__ == '__main__':
	main()
