# Phase 1 Backend Review

This document records the current implementation only.

## 1. Django Models

The project defines six application models. Django's built-in `auth.User` model is also used; it has not been replaced.

### `accounts.StudentProfile`

- `id`: `BigAutoField`, primary key, automatically generated.
- `user`: `OneToOneField` to Django's configured `AUTH_USER_MODEL` (`auth.User`), `on_delete=CASCADE`, reverse name `student_profile`.
- `enrollment_id`: `CharField(max_length=80)`, `blank=True`, default is an empty string when omitted, not nullable.
- `semester`: `PositiveSmallIntegerField`, `null=True`, `blank=True`, default is `None`.
- `created_at`: `DateTimeField(auto_now_add=True)`, set when created.
- `updated_at`: `DateTimeField(auto_now=True)`, updated when saved.

Indexes and constraints:

- The `semester` field has a database index.
- The one-to-one relationship makes each user have at most one student profile.

### Django built-in `auth.User`

The project uses Django's existing user model for identity, passwords, staff status, and superuser status. The project does not define or replace this model. Its standard Django fields include `username`, `first_name`, `last_name`, `email`, `password`, `is_staff`, `is_active`, `is_superuser`, `last_login`, `date_joined`, groups, and user permissions.

### `quizzes.Category`

- `id`: `BigAutoField`, primary key, automatically generated.
- `name`: `CharField(max_length=100)`, required, not nullable, no explicit default.
- `normalized_name`: `CharField(max_length=100)`, `unique=True`, `editable=False`, not nullable, populated during `save()` from the normalized category name.
- `description`: `TextField`, `blank=True`, default is an empty string when omitted, not nullable.
- `is_active`: `BooleanField`, default `True`, not nullable.
- `created_at`: `DateTimeField(auto_now_add=True)`.
- `updated_at`: `DateTimeField(auto_now=True)`.

Relationships, indexes, and constraints:

- A category has many related `Question` objects through `Question.category` and reverse name `questions`.
- A category has many related `QuizAttempt` objects through the attempt many-to-many relationship and reverse name `attempts`.
- `name` is unique.
- `normalized_name` is unique.
- No additional database index is declared for `Category`.

### `quizzes.Question`

- `id`: `BigAutoField`, primary key, automatically generated.
- `category`: `ForeignKey` to `Category`, `on_delete=PROTECT`, reverse name `questions`.
- `text`: `TextField`, required, not nullable.
- `normalized_text`: `CharField(max_length=64)`, `unique=True`, `editable=False`, not nullable, populated during `save()` with a SHA-256 digest.
- `explanation`: `TextField`, `blank=True`, default is an empty string when omitted, not nullable.
- `is_active`: `BooleanField`, default `True`, not nullable.
- `created_at`: `DateTimeField(auto_now_add=True)`.
- `updated_at`: `DateTimeField(auto_now=True)`.

Relationships, indexes, and constraints:

- Each question belongs to one category.
- A question has many `QuestionOption` objects through reverse name `options`.
- A question has many `AttemptQuestion` records through reverse name `attempt_questions`.
- `normalized_text` is unique across the question table.
- A composite index exists on `category` and `is_active`.
- Category deletion is protected while questions reference it.

### `quizzes.QuestionOption`

- `id`: `BigAutoField`, primary key, automatically generated.
- `question`: `ForeignKey` to `Question`, `on_delete=CASCADE`, reverse name `options`.
- `text`: `CharField(max_length=500)`, required, not nullable.
- `position`: `PositiveSmallIntegerField`, required, not nullable.
- `is_correct`: `BooleanField`, default `False`, not nullable.

Relationships, indexes, and constraints:

- Each option belongs to one question.
- A question can have many options.
- Options are ordered by `position`.
- A unique constraint prevents duplicate `(question, position)` pairs.
- There is no database constraint that independently limits a question to four options or one correct option.

### `attempts.QuizAttempt`

- `id`: `BigAutoField`, primary key, automatically generated.
- `student`: `ForeignKey` to Django's `auth.User`, `on_delete=CASCADE`, reverse name `quiz_attempts`.
- `categories`: `ManyToManyField` to `Category`, reverse name `attempts`.
- `requested_questions`: `PositiveSmallIntegerField`, required, not nullable.
- `status`: `CharField(max_length=20)`, choices `active`, `completed`, or `abandoned`, default `active`.
- `score`: `PositiveIntegerField`, default `0`, not nullable.
- `answered_questions`: `PositiveIntegerField`, default `0`, not nullable.
- `correct_answers`: `PositiveIntegerField`, default `0`, not nullable.
- `accuracy`: `DecimalField(max_digits=5, decimal_places=2)`, default `0`, not nullable.
- `started_at`: `DateTimeField(auto_now_add=True)`.
- `completed_at`: `DateTimeField`, `null=True`, `blank=True`, default `None`.
- `updated_at`: `DateTimeField(auto_now=True)`.

Relationships, indexes, and constraints:

- Each attempt belongs to one student.
- Each attempt can be associated with multiple categories.
- Each attempt has many `AttemptQuestion` records through reverse name `attempt_questions`.
- A composite index exists on `student` and `status`.
- A composite index exists on `status` and `completed_at`.
- `refresh_score()` calculates answered count, correct count, score, and accuracy from recorded answers.

### `attempts.AttemptQuestion`

- `id`: `BigAutoField`, primary key, automatically generated.
- `attempt`: `ForeignKey` to `QuizAttempt`, `on_delete=CASCADE`, reverse name `attempt_questions`.
- `question`: `ForeignKey` to `Question`, `on_delete=PROTECT`, reverse name `attempt_questions`.
- `position`: `PositiveSmallIntegerField`, required, not nullable.

Relationships, indexes, and constraints:

- Each record connects one attempt to one question that appeared in that attempt.
- Records are ordered by `position`.
- A unique constraint prevents the same question from appearing twice in one attempt.
- A unique constraint prevents duplicate positions within one attempt.
- Question deletion is protected while an attempt references it.
- Each record can have one `AttemptAnswer` through the reverse name `answer`.

### `attempts.AttemptAnswer`

- `id`: `BigAutoField`, primary key, automatically generated.
- `attempt_question`: `OneToOneField` to `AttemptQuestion`, `on_delete=CASCADE`, reverse name `answer`.
- `selected_option`: `ForeignKey` to `QuestionOption`, `on_delete=PROTECT`, reverse name `attempt_answers`.
- `is_correct`: `BooleanField`, required, not nullable.
- `answered_at`: `DateTimeField(auto_now_add=True)`.

Relationships, indexes, and constraints:

- Each attempt question can have at most one answer.
- The selected option is protected from deletion while it is referenced.
- An index exists on `is_correct` and `answered_at`.

## 2. User, Student, and Admin Design

- User identity is Django's built-in `auth.User` model.
- Passwords use Django's password hashing through `User.objects.create_user()`.
- Public registration creates a normal Django user with `is_staff=False` by default and creates a related `StudentProfile`.
- Public registration accepts email, password, first name, last name, enrollment ID, and semester. The submitted `is_staff` value is not part of the registration serializer fields and cannot create an admin.
- The email is used as the user's `username` during public registration. Login authenticates using the submitted email as the username value.
- Student-specific information is stored in `StudentProfile`, not directly on the user model.
- `semester` is a nullable, optional `PositiveSmallIntegerField` on `StudentProfile`. There is no separate semester table.
- Admin users are identified by Django's `User.is_staff` flag. Superusers are managed through Django's admin/superuser mechanism.
- The student permission requires an authenticated user who is not staff. The admin permission requires an authenticated user who is staff.

## 3. Quiz Database Relationships

- `Category -> Question`: one category has many questions. `Question.category` is a protected foreign key.
- `Question -> QuestionOption`: one question has many options. Options are deleted with their question.
- `QuizAttempt -> Category`: an attempt has a many-to-many relationship with the selected categories.
- `QuizAttempt -> AttemptQuestion`: an attempt has one `AttemptQuestion` record for each selected question.
- `AttemptQuestion -> Question`: each attempt-question record references the question shown in that attempt.
- `AttemptQuestion -> AttemptAnswer`: each attempt-question record has zero or one answer because `AttemptAnswer.attempt_question` is one-to-one.
- `AttemptAnswer -> QuestionOption`: the answer stores the option selected by the student and the calculated correctness value.
- Score is stored on `QuizAttempt.score` and equals the number of correct answers.
- Accuracy is stored on `QuizAttempt.accuracy` and is calculated as correct answers divided by answered questions multiplied by 100. It is zero when no questions have been answered.
- `QuizAttempt` also stores total requested questions, answered questions, correct answers, status, and timestamps.

## 4. Question Validation

The DRF `QuestionSerializer` requires:

- Exactly four options.
- Exactly one option with `is_correct=True`.
- Option positions sorted exactly as `[1, 2, 3, 4]`.

The serializer creates the question and its options together. On update, supplied options replace the existing options.

`Question.clean()` also checks that a persisted question has exactly four options and exactly one correct option. The current implementation does not call `full_clean()` automatically from `Question.save()`, and there is no database-level constraint enforcing the count or correct-option rule. The import path creates four options with one correct option after validating the import row.

Student-facing question serializers omit both `explanation` and `is_correct`. The answer endpoint returns correctness, the correct option, and explanation after submission.

## 5. Duplicate Question Detection

Normalization is implemented in `normalize_question_text()`:

1. Trim leading and trailing whitespace.
2. Replace runs of whitespace with one space using `re.sub(r'\\s+', ' ', ...)`.
3. Convert to lowercase using `casefold()`.
4. Encode the normalized text as UTF-8.
5. Store the SHA-256 hexadecimal digest as the 64-character `Question.normalized_text` value.

Database detection:

- `Question.normalized_text` is unique in the database.
- The importer checks `Question.objects.filter(normalized_text=normalized).exists()` before inserting a row.

CSV/XLSX internal detection:

- The importer keeps a `seen` set of normalized question digests for rows already imported during the current upload.
- A duplicate within the same file is counted in `duplicates_skipped` and is not inserted.
- A duplicate already in the database is also counted in `duplicates_skipped` and is not inserted.

The importer returns `total_rows`, `imported`, `duplicates_skipped`, `invalid_rows`, and row-level `errors`.

## 6. Quiz Question-Selection Algorithm

`create_attempt()` validates the selected active categories, then calls `select_questions()`.

`select_questions()`:

1. Accepts only question counts `10`, `20`, or `30`.
2. Loads active questions belonging to the selected categories.
3. Returns an error if fewer eligible questions exist than requested.
4. Finds questions the student previously answered incorrectly by following `Question -> AttemptQuestion -> QuizAttempt.student -> AttemptAnswer.is_correct=False`.
5. Assigns weight `3` to previously incorrect questions and weight `1` to other eligible questions.
6. Uses `random.choices()` to select one question according to the weights.
7. Removes the selected question from the remaining weighted list.
8. Repeats until the requested number of questions is selected.

Removing each selected question from the weighted list prevents duplicates within the selected list. The database also has a unique `(attempt, question)` constraint as a second protection.

Previously incorrect questions are mixed with other questions; the implementation does not select only incorrect questions.

## 7. Authentication and Permissions

- DRF uses `TokenAuthentication` as the configured authentication class.
- Registration is public and returns a token.
- Login is public and returns an existing or new token.
- Logout deletes the authenticated user's token.
- `/api/auth/me/` requires authentication.
- Student-only endpoints use `IsStudent`.
- Admin-only endpoints use `IsAdmin`.
- Category and question read endpoints require authentication. Their write operations require a staff user through `IsAdminOrReadOnly` and the view logic.
- Student attempt querysets are filtered by `student=request.user`, so students can retrieve, answer, complete, or abandon only their own attempts.
- The default DRF permission is `IsAuthenticated`.
- Development CORS allows `http://localhost:5173` and `http://127.0.0.1:5173`.

## 8. API Endpoint List

All routes are under `/api/`. Token-protected requests use `Authorization: Token <token>`.

### Authentication

- `POST /api/auth/register/`: public student registration.
- `POST /api/auth/login/`: public login and token response.
- `POST /api/auth/logout/`: invalidate the current token.
- `GET /api/auth/me/`: return the authenticated user.

### Categories and questions

- `GET, POST /api/categories/`: list active categories or create a category.
- `GET, PATCH, PUT, DELETE /api/categories/<id>/`: retrieve, update, or deactivate a category.
- `GET, POST /api/categories/questions/`: list safe question data or create a question.
- `GET, PATCH, PUT, DELETE /api/categories/questions/<id>/`: retrieve, update, or deactivate a question.
- `POST /api/categories/questions/import/`: admin CSV/XLSX import.

### Quiz attempts

- `POST /api/quizzes/start/`: start an attempt with `category_ids` and `question_count`.
- `GET /api/quizzes/attempts/<id>/`: retrieve an owned attempt.
- `POST /api/quizzes/attempts/<id>/answer/<question_id>/`: submit an option and receive authoritative feedback.
- `POST /api/quizzes/attempts/<id>/complete/`: complete an attempt after all questions are answered.
- `POST /api/quizzes/attempts/<id>/abandon/`: abandon an active attempt.

### Student statistics

- `GET /api/leaderboard/`: completed-attempt leaderboard.
- `GET /api/leaderboard/me/`: current student's completed-attempt summary and history.
- `GET /api/leaderboard/categories/`: current student's category performance.

### Admin analytics

- `GET /api/admin/dashboard/`: totals and average accuracy.
- `GET /api/admin/students/`: student performance; accepts an optional `semester` query parameter.
- `GET /api/admin/students/<id>/`: one student's profile and attempt history.
- `GET /api/admin/categories/`: category-wise completed-attempt performance.
- `GET /api/admin/attempts/`: attempt history; accepts an optional `category` query parameter.

### Django admin

- `/admin/`: Django admin interface for users, student profiles, categories, questions/options, and attempts.

## 9. Migration Files Created

The application migration files created are:

- `backend/accounts/migrations/0001_initial.py`
  - Creates `StudentProfile`.
- `backend/quizzes/migrations/0001_initial.py`
  - Creates `Category`, `Question`, and `QuestionOption`.
  - Adds the question category/active index.
  - Adds the unique question-option position constraint.
- `backend/attempts/migrations/0001_initial.py`
  - Creates `QuizAttempt`, `AttemptQuestion`, and `AttemptAnswer`.
  - Adds attempt and answer indexes.
  - Adds unique attempt-question and attempt-position constraints.

Django's built-in migrations and DRF token migrations were also applied, but they were not created by this project implementation.

## 10. Tests and Current Status

Test modules created:

- `backend/accounts/tests.py`
  - Student registration.
  - Password hashing.
  - Public registration cannot create an admin.
  - Login token response.
- `backend/quizzes/tests.py`
  - Admin question creation.
  - Student-safe question responses.
  - Four-option/one-correct validation.
  - CSV duplicate handling.
  - XLSX import.
  - Previously incorrect question weighting.
- `backend/attempts/tests.py`
  - Invalid question-count rejection.
  - Backend-selected unique questions.
  - Safe question data in attempts.
  - Attempt ownership protection.
  - Answer submission and score update.
  - Abandonment.

Current validation status:

- `python manage.py check`: passed with no issues.
- `python manage.py makemigrations --check --dry-run`: passed with no changes detected.
- `python manage.py test accounts quizzes attempts`: passed, 13 tests successful.
- `git diff --check`: passed during the implementation validation.

## 11. Known Warnings, Limitations, TODOs, and Unresolved Issues

- The project uses Django's built-in `auth.User` rather than a custom email-based user model. Email is copied into the built-in `username` field during public registration.
- Existing Django users created outside the public registration flow may not have a `StudentProfile`. The implementation does not include a signal or data migration to create profiles automatically for existing users.
- `Question.clean()` is not automatically invoked by `save()`. The serializer enforces option rules for API question writes, and the importer creates valid four-option questions, but direct model saves are not independently protected by a database constraint.
- The importer handles row errors inside one transaction but catches row-level validation exceptions, so valid rows before or after invalid rows can still be committed. It is not an all-or-nothing import for invalid rows.
- XLSX import uses the first worksheet only.
- The importer expects the exact columns `category`, `question`, `option1`, `option2`, `option3`, `option4`, `correct_option`, and `explanation`.
- The question normalization digest is global across all categories, so the same normalized question text is treated as a duplicate even if it is assigned to different categories.
- The selection weight is fixed at `3` for previously incorrect questions and `1` for other questions. The implementation does not track repeated wrong-answer counts or adapt the weight over time.
- There is no time limit, consistent with the current requirements.
- Abandonment depends on the client calling the abandon endpoint. There is no backend mechanism that can perfectly detect a browser tab closing, and no background cleanup job for stale active attempts is implemented.
- An attempt can be completed only after all requested questions have been answered.
- The current completion and abandonment endpoints do not implement a separate browser-session heartbeat or automatic expiry.
- The React frontend has not been modified in this Phase 1 implementation. Frontend tab-exit notification and UI integration remain for a later phase.
- The leaderboard ranks by total completed-attempt points, then average accuracy, then email. The current implementation does not apply a minimum-attempt threshold.
- Production security settings are not part of this Phase 1 implementation. The existing settings still use development configuration such as `DEBUG=True`, an in-file development secret key, empty `ALLOWED_HOSTS`, and development CORS origins.
- No production deployment configuration was created.

