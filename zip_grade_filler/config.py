"""Read reusable exam settings from YAML and apply command-line overrides."""

# Standard Library
import pathlib
import dataclasses

# PIP3 modules
import yaml


@dataclasses.dataclass(frozen=True)
class ExamConfig:
	"""Input, output, and print settings for an exam packet."""

	roster: pathlib.Path
	template: pathlib.Path
	output: pathlib.Path
	class_name: str = ""
	title: str = ""
	date: str = ""
	comment: str = ""
	ink: str = "black"
	number_font: str = "original"


PATH_FIELDS = ("roster", "template", "output")
TEXT_FIELDS = ("class_name", "title", "date", "comment", "ink", "number_font")


#============================================
def _read_yaml(path: pathlib.Path) -> dict[str, str | pathlib.Path]:
	"""Read exam fields and interpret paths relative to the YAML file."""
	with path.open(encoding="utf-8") as handle:
		try:
			document = yaml.safe_load(handle)
		except yaml.YAMLError as error:
			raise ValueError(f"Invalid exam YAML in {path}: {error}") from error
	if not isinstance(document, dict):
		raise ValueError("Exam YAML must contain a mapping of setting names to values.")

	settings = {}
	for key, value in document.items():
		if key not in PATH_FIELDS and key not in TEXT_FIELDS:
			raise ValueError(f"Unknown exam setting {key!r}.")
		if not isinstance(value, str):
			raise ValueError(f"Exam setting {key!r} must be a string. Quote dates and numbers.")
		if key in PATH_FIELDS:
			if not value.strip():
				raise ValueError(f"Exam setting {key!r} requires a file path.")
			settings[key] = path.parent / value
		else:
			settings[key] = value
	return settings


#============================================
def resolve_exam(
	config_path: pathlib.Path | None,
	overrides: dict[str, str | pathlib.Path],
) -> ExamConfig:
	"""Combine file settings and CLI overrides, then validate required values."""
	settings = _read_yaml(config_path) if config_path is not None else {}
	settings.update(overrides)
	missing = [field for field in PATH_FIELDS if field not in settings]
	if missing:
		raise ValueError(f"Specify the following with CLI flags or in the exam YAML: {', '.join(missing)}.")
	exam = ExamConfig(**settings)
	if exam.number_font not in ("original", "atkinson"):
		raise ValueError("Choose original or atkinson for number_font.")
	output = exam.output.resolve()
	if output == exam.roster.resolve() or config_path is not None and output == config_path.resolve():
		raise ValueError("Choose an output path distinct from the roster and exam YAML.")
	return exam
