import csv
import io
from dataclasses import dataclass

from django.db import transaction

from .models import Category, Question, QuestionOption, normalize_question_text


@dataclass
class ImportSummary:
    total_rows: int = 0
    imported: int = 0
    duplicates_skipped: int = 0
    invalid_rows: int = 0
    errors: list = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []

    def as_dict(self):
        return {
            'total_rows': self.total_rows,
            'imported': self.imported,
            'duplicates_skipped': self.duplicates_skipped,
            'invalid_rows': self.invalid_rows,
            'errors': self.errors,
        }


def _rows_from_upload(upload):
    name = upload.name.lower()
    if name.endswith('.csv'):
        content = upload.read().decode('utf-8-sig')
        return csv.DictReader(io.StringIO(content))
    if name.endswith('.xlsx'):
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise ValueError('XLSX import requires the openpyxl package.') from exc
        workbook = load_workbook(upload, read_only=True, data_only=True)
        sheet = workbook.active
        rows = sheet.iter_rows(values_only=True)
        headers = [str(value or '').strip().casefold() for value in next(rows)]
        return [dict(zip(headers, row)) for row in rows]
    raise ValueError('Only CSV and XLSX files are supported.')


def import_questions(upload):
    rows = _rows_from_upload(upload)
    summary = ImportSummary()
    seen = set()
    required = {'category', 'question', 'option1', 'option2', 'option3', 'option4', 'correct_option', 'explanation'}
    first_row = True

    with transaction.atomic():
        for row_number, row in enumerate(rows, start=2):
            summary.total_rows += 1
            row = {str(key).strip().casefold(): (str(value).strip() if value is not None else '') for key, value in row.items()}
            if first_row and not required.issubset(row):
                raise ValueError(f'Missing required columns: {sorted(required - set(row))}')
            first_row = False
            try:
                if not required.issubset(row) or any(not row.get(field) for field in required - {'explanation'}):
                    raise ValueError('Required fields are missing.')
                normalized = normalize_question_text(row['question'])
                if normalized in seen or Question.objects.filter(normalized_text=normalized).exists():
                    summary.duplicates_skipped += 1
                    continue
                category = Category.objects.get(name__iexact=row['category'], is_active=True)
                correct_option = int(row['correct_option'])
                if correct_option not in (1, 2, 3, 4):
                    raise ValueError('correct_option must be 1, 2, 3, or 4.')
                question = Question.objects.create(
                    category=category,
                    text=row['question'],
                    explanation=row.get('explanation', ''),
                )
                QuestionOption.objects.bulk_create([
                    QuestionOption(question=question, position=position, text=row[f'option{position}'], is_correct=position == correct_option)
                    for position in range(1, 5)
                ])
                seen.add(normalized)
                summary.imported += 1
            except Category.DoesNotExist:
                summary.invalid_rows += 1
                summary.errors.append({'row': row_number, 'error': 'Category does not exist.'})
            except (TypeError, ValueError) as exc:
                summary.invalid_rows += 1
                summary.errors.append({'row': row_number, 'error': str(exc)})
    return summary.as_dict()
