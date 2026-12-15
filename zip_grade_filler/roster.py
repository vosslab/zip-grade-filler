"""Read student names and ZipGrade IDs from CSV."""

# Standard Library
import csv
import pathlib
import dataclasses
import unicodedata


@dataclasses.dataclass(frozen=True)
class Student:
	"""A printed student name and a numeric ID stored as text."""

	name: str
	student_id: str


#============================================
def read_roster(path: str | pathlib.Path) -> list[Student]:
	"""Read UTF-8 CSV records in roster order."""
	students = []
	with pathlib.Path(path).open(encoding="utf-8-sig", newline="") as handle:
		rows = csv.reader(handle, strict=True)
		header = next(rows, [])
		columns = [" ".join(value.lower().replace("_", " ").split()) for value in header]
		id_column = "zipgrade id" if "zipgrade id" in columns else "student id"
		required = ("first name", "last name", id_column)
		for column in required:
			if columns.count(column) != 1:
				raise ValueError(f"Roster must have exactly one '{column}' column.")
		first, last, identifier = (columns.index(column) for column in required)
		for row in rows:
			if not row:
				continue
			if len(row) != len(header):
				raise ValueError(f"Roster line {rows.line_num} has the wrong number of fields.")
			first_name, last_name, student_id = (row[index].strip() for index in (first, last, identifier))
			if not first_name or not last_name:
				raise ValueError(f"Roster line {rows.line_num} requires a first and last name.")
			name = unicodedata.normalize("NFC", " ".join(f"{first_name} {last_name}".split()))
			students.append(Student(name, student_id))
	return students
