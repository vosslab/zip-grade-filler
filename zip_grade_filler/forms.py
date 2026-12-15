"""Overlay student names and ID marks on supported ZipGrade PDFs."""

# Standard Library
import io
import re
import hashlib
import pathlib
import tempfile
import dataclasses
import unicodedata
import collections.abc

# PIP3 modules
import pypdf
import reportlab.pdfgen.canvas
import reportlab.pdfbase.ttfonts
import reportlab.pdfbase.pdfmetrics

# Local repo modules
import zip_grade_filler.roster


@dataclasses.dataclass(frozen=True)
class TextField:
	"""Position and available width for one line of text."""

	x: float
	y: float
	width: float


@dataclasses.dataclass(frozen=True)
class FormLayout:
	"""Measured field and bubble positions in PDF points."""

	name: TextField
	class_name: TextField
	title: TextField
	date: TextField
	comment_y: float
	digit_y: float
	bubble_x: tuple[float, ...]
	bubble_y: tuple[float, ...]
	fill_radius: float
	number_digit_width: float | None = None


FORM_100_V2 = FormLayout(
	name=TextField(150, 697, 141),
	class_name=TextField(304, 697, 107),
	title=TextField(423, 697, 107),
	date=TextField(423, 755, 107),
	comment_y=739, digit_y=660,
	bubble_x=(154.96, 170.31, 185.65, 201.43, 216.34, 231.69, 247.03, 262.38, 277.72),
	bubble_y=(645.03, 628.06, 611.09, 593.27, 576.30, 558.48, 541.09, 524.12, 506.30, 488.91),
	fill_radius=5.6,
	number_digit_width=6.5046,
)


# Match the blank PDFs byte for byte so another form cannot use the wrong coordinates.
FORM_LAYOUTS = {
	"8d57938eb2343b56b2108b51911b6dbe152abecb339886b4c3f2ee564a2118c2": FormLayout(
		name=TextField(205, 630, 145),
		class_name=TextField(205, 608, 96),
		title=TextField(334, 608, 120),
		date=TextField(385, 630, 69),
		comment_y=660, digit_y=576,
		bubble_x=(178.56, 194.88, 211.68, 228.00, 244.32),
		# Indexed by digit. The 50-question form puts zero at the bottom.
		bubble_y=(385.44, 557.76, 539.04, 519.84, 500.64, 480.96, 462.24, 442.56, 423.36, 404.16),
		fill_radius=5.8,
		number_digit_width=7.2384,
	),
	"c1aac9cf92922096365f71b987b5ac9142c2939cad086e36609d2e34d54cb882": FORM_100_V2,
	# V3 keeps the V2 field and bubble positions and already has Atkinson numbering.
	"43c29b50f9f89c0a7af7eed4693c1103e2dc31878a97060692ad0a6e0b6c1c7a": dataclasses.replace(
		FORM_100_V2, number_digit_width=None,
	),
}

FONT_NAME = "AtkinsonHyperlegibleNext"
FONT_PATH = (
	pathlib.Path(__file__).resolve().parent.parent / "assets" / "fonts" / "atkinson_next" / "regular.ttf"
)
COMMENT_FONT_SIZE = 9
INK_COLORS = {"black": "#000000", "extra-dark-blue": "#001966"}


#============================================
def _draw_field(
	canvas: reportlab.pdfgen.canvas.Canvas,
	font: reportlab.pdfbase.ttfonts.TTFont,
	field: TextField,
	text: str,
) -> None:
	"""Fit text to the available width, up to 12 points."""
	width = font.stringWidth(text, 12)
	font_size = 12 * field.width / max(field.width, width)
	canvas.setFont(FONT_NAME, font_size)
	canvas.drawString(field.x, field.y, text)


#============================================
def _draw_exam_details(
	canvas: reportlab.pdfgen.canvas.Canvas,
	font: reportlab.pdfbase.ttfonts.TTFont,
	fields: list[tuple[TextField, str]],
	comment: str,
	comment_x: float,
	comment_y: float,
) -> None:
	"""Draw the details shared by student sheets and the answer key."""
	for field, text in fields:
		if text:
			_draw_field(canvas, font, field, text)
	if comment:
		canvas.setFont(FONT_NAME, COMMENT_FONT_SIZE)
		canvas.drawCentredString(comment_x, comment_y, comment)


#============================================
def _draw_overlays(
	students: collections.abc.Iterable[zip_grade_filler.roster.Student],
	layout: FormLayout,
	pagesize: tuple[float, float],
	comment: str,
	fields: tuple[tuple[TextField, str], ...],
	ink_color: str,
	include_answer_key: bool,
) -> pypdf.PdfReader:
	"""Validate the roster and draw overlays, with the optional key last."""
	font = reportlab.pdfbase.ttfonts.TTFont(FONT_NAME, str(FONT_PATH))
	reportlab.pdfbase.pdfmetrics.registerFont(font)
	comment = unicodedata.normalize("NFC", " ".join(comment.split()))
	if any(ord(char) not in font.face.charToGlyph for char in comment):
		raise ValueError("The comment contains characters the print font cannot render.")
	if font.stringWidth(comment, COMMENT_FONT_SIZE) > pagesize[0] - 144:
		raise ValueError("Shorten the comment to fit on one line at 9 pt.")
	normalized_fields = [
		(field, unicodedata.normalize("NFC", " ".join(text.split()))) for field, text in fields
	]
	if any(ord(char) not in font.face.charToGlyph for _, text in normalized_fields for char in text):
		raise ValueError("The class, title, or date contains characters the print font cannot render.")
	buffer = io.BytesIO()
	canvas = reportlab.pdfgen.canvas.Canvas(buffer, pagesize=pagesize, initialFontName=FONT_NAME)
	seen_ids = set()
	width = len(layout.bubble_x)
	comment_x = pagesize[0] / 2
	for number, student in enumerate(students, start=1):
		if not student.name.strip() or any(ord(char) not in font.face.charToGlyph for char in student.name):
			raise ValueError(f"Student #{number} has a blank name or characters the print font cannot render.")
		if re.fullmatch(rf"[0-9]{{1,{width}}}", student.student_id) is None:
			raise ValueError(f"Student #{number} requires a numeric ZipGrade ID of 1 to {width} digits.")
		encoded_id = student.student_id.zfill(width)
		if encoded_id in seen_ids:
			raise ValueError(f"Student #{number} has a duplicate ZipGrade ID.")
		seen_ids.add(encoded_id)

		canvas.setFillColor(ink_color)
		_draw_field(canvas, font, layout.name, student.name)
		_draw_exam_details(canvas, font, normalized_fields, comment, comment_x, layout.comment_y)
		canvas.setFont(FONT_NAME, 11)
		for x, digit in zip(layout.bubble_x, encoded_id, strict=True):
			canvas.drawCentredString(x, layout.digit_y, digit)
			canvas.circle(x, layout.bubble_y[int(digit)], layout.fill_radius, stroke=0, fill=1)
		canvas.showPage()
	if not seen_ids:
		raise ValueError("The roster contains no students.")
	if include_answer_key:
		canvas.setFillColor(ink_color)
		_draw_field(canvas, font, layout.name, "Answer Key")
		_draw_exam_details(canvas, font, normalized_fields, comment, comment_x, layout.comment_y)
		canvas.showPage()
	canvas.save()
	return pypdf.PdfReader(buffer)


#============================================
def _restyle_numbering(blank_page: pypdf.PageObject, digit_width: float) -> pypdf.PageObject:
	"""Replace the numeric text operators in the known template with Atkinson text."""
	writer = pypdf.PdfWriter()
	page = writer.add_page(blank_page)
	content = page.get_contents()
	operations = []
	buffer = io.BytesIO()
	pagesize = (float(page.mediabox.width), float(page.mediabox.height))
	canvas = reportlab.pdfgen.canvas.Canvas(buffer, pagesize=pagesize, initialFontName=FONT_NAME)
	for index, (operands, operator) in enumerate(content.operations):
		if operator == b"Tj" and isinstance(operands[0], str) and operands[0].isdigit():
			# In both official templates the number's Tm, Tf, and TL precede its Tj.
			label = operands[0]
			x, y = content.operations[index - 3][0][-2:]
			font_size = float(content.operations[index - 2][0][1])
			canvas.setFont(FONT_NAME, font_size)
			canvas.drawRightString(float(x) + len(label) * digit_width, float(y), label)
			continue
		operations.append((operands, operator))
	content.operations = operations
	page.replace_contents(content)
	canvas.save()
	numbering = pypdf.PdfReader(buffer)
	page.merge_page(numbering.pages[0])
	return page


#============================================
def write_packet(
	students: collections.abc.Iterable[zip_grade_filler.roster.Student],
	template: str | pathlib.Path,
	output: str | pathlib.Path,
	*,
	atkinson_numbers: bool = False,
	comment: str = "",
	class_name: str = "",
	title: str = "",
	date: str = "",
	ink: str = "black",
	include_answer_key: bool = False,
) -> int:
	"""Write one sheet per student, optionally append a blank key, and return the student count."""
	template_path = pathlib.Path(template)
	output_path = pathlib.Path(output)
	if output_path.resolve() == template_path.resolve():
		raise ValueError("Choose an output path distinct from the blank template.")
	blank_pdf = template_path.read_bytes()
	layout = FORM_LAYOUTS.get(hashlib.sha256(blank_pdf).hexdigest())
	if layout is None:
		raise ValueError(
			"Use an original ZipGrade 50- or 100-question V2 PDF from zipgrade.com/forms/ "
			"or the supported ZipGrade100QuestionV3.pdf export."
		)
	if ink not in INK_COLORS:
		raise ValueError("Choose black or extra-dark-blue for the overlay ink.")
	reader = pypdf.PdfReader(io.BytesIO(blank_pdf))
	blank_page = reader.pages[0]
	page_size = (float(blank_page.mediabox.width), float(blank_page.mediabox.height))
	fields = ((layout.class_name, class_name), (layout.title, title), (layout.date, date))
	overlays = _draw_overlays(students, layout, page_size, comment, fields, INK_COLORS[ink], include_answer_key)
	if atkinson_numbers and layout.number_digit_width is not None:
		blank_page = _restyle_numbering(blank_page, layout.number_digit_width)
	writer = pypdf.PdfWriter()
	for overlay in overlays.pages:
		# Keep each page's merged content stream independent of the blank and other sheets.
		page = writer.add_page(blank_page, excluded_keys=("/Contents",))
		page.merge_page(blank_page)
		page.merge_page(overlay)
		page.compress_content_streams()

	output_path.parent.mkdir(parents=True, exist_ok=True)
	with tempfile.TemporaryDirectory(dir=output_path.parent) as directory:
		draft = pathlib.Path(directory) / "packet.pdf"
		draft.touch(mode=0o600)
		with draft.open("wb") as handle:
			writer.write(handle)
		draft.replace(output_path)
	student_count = len(writer.pages) - int(include_answer_key)
	return student_count
