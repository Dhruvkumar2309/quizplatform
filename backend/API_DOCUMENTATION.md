# GK Quiz Platform API

All API routes use `/api/`. Protected routes use `Authorization: Token <token>`.

## Authentication

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/auth/register/` | Public | Create a student account. Public input cannot create an admin. |
| POST | `/auth/login/` | Public | Return a DRF token and user details. |
| POST | `/auth/logout/` | Authenticated | Invalidate the current token. |
| GET | `/auth/me/` | Authenticated | Return the current user. |

## Categories and Questions

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET/POST | `/categories/` | Authenticated/Admin for POST | List active categories or create one. |
| GET/PATCH/DELETE | `/categories/<id>/` | Authenticated/Admin for writes | Retrieve, update, or deactivate a category. |
| GET/POST | `/categories/questions/` | Authenticated/Admin for POST | List safe question data or create a question. |
| GET/PATCH/DELETE | `/categories/questions/<id>/` | Authenticated/Admin for writes | Retrieve or manage a question. |
| POST | `/categories/questions/import/` | Admin | Import CSV/XLSX questions and return an import summary. |

Admin question writes require `options` with positions 1-4 and exactly one `is_correct: true`. Student question responses omit explanations and correctness flags.

## Quiz Attempts

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/quizzes/start/` | Student | Send `category_ids` and `question_count` (10, 20, or 30); the backend selects questions. |
| GET | `/quizzes/attempts/<id>/` | Owning student | Retrieve the attempt and safe question data. |
| POST | `/quizzes/attempts/<id>/answer/<question_id>/` | Owning student | Send `option_id`; return authoritative correctness, feedback, score, and progress. |
| POST | `/quizzes/attempts/<id>/complete/` | Owning student | Complete an attempt after all questions are answered. |
| POST | `/quizzes/attempts/<id>/abandon/` | Owning student | Mark an active attempt abandoned when the quiz page is exited. |

## Student statistics

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/leaderboard/` | Student | Rank completed attempts by total points, accuracy, and then email. |
| GET | `/leaderboard/me/` | Student | Return completed-attempt summary and history. |
| GET | `/leaderboard/categories/` | Student | Return category performance. |

## Admin analytics

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/admin/dashboard/` | Admin | Return totals, completed attempts, and average accuracy. |
| GET | `/admin/students/?semester=<number>` | Admin | Return student-wise performance, optionally filtered by semester. |
| GET | `/admin/students/<id>/` | Admin | Return one student's profile and attempt history. |
| GET | `/admin/categories/` | Admin | Return category-wise completed-attempt performance. |
| GET | `/admin/attempts/?category=<id>` | Admin | Return attempt history, optionally filtered by category. |

The Django admin at `/admin/` remains available for managing users, profiles, categories, questions/options, and attempts. CSV/XLSX columns are `category, question, option1, option2, option3, option4, correct_option, explanation`.
