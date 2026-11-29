# Courses Table Documentation

## Description

Each `Course` represents a learning course that contains information such as the course title, tagline, description, minimum and maximum suitable age/grade for enrollment, level number, number of exercises and projects, and more.
Each `Course` can have one or more `Assignments`.

**Actual table name in database:** `courses`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `track` | belongsTo | `Track` | `courses.track_id` → `tracks.id` | The learning track this course belongs to. |
| `assignments` | morphMany | `Assignment` | `assignments.assignmentable_type` = `course`, `assignments.assignmentable_id` → `courses.id` | The chapters/assignments that belong to this course. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the course |
| `track_id` | Foreign Key | `UInt64` | Identifier of the learning track |
| `maximum_required_grade_id` | Foreign Key | `Nullable(UInt64)` | Maximum required educational grade to access the course |
| `slug` | - | `String` | String identifier used in course URLs |
| `available_for_role` | Category | `String` | JSON object defining which user roles can view the course |
| `is_enabled` | - | `Bool` | Indicates whether the course is visible to regular users |
| `use_microlearning` | - | `Bool` | Indicates whether the course is a microlearning course |
| `show_next_course_in_roadmap` | - | `Bool` | Indicates whether the next-level course should be displayed at the end of the roadmap page |
| `title` | Field containing JSON | `String` | Course title |
| `tagline` | Field containing JSON | `String` | Course subtitle/tagline |
| `description` | Field containing JSON | `String` | Description of the course |
| `sessions_count` | Quantity | `Nullable(UInt32)` | Number of sessions required to complete the course *(deprecated — should be removed)* |
| `session_minutes` | - | `Nullable(UInt32)` | Duration of each class session in minutes *(deprecated — should be removed)* |
| `projects_count` | Quantity | `Nullable(UInt32)` | Number of projects included in the course |
| `final_project_title` | Title | `Nullable(String)` | Final project title *(deprecated — should be removed)* |
| `final_project_description` | Description | `Nullable(String)` | Description of the final project *(deprecated — should be removed)* |
| `prerequisites_description` | Description | `Nullable(String)` | Description of course prerequisites *(deprecated — should be removed)* |
| `topics` | - | `Nullable(String)` | Course syllabus/topics |
| `ai_instructions` | Category | `Nullable(String)` | System prompt text used by Juia AI within the course |
| `level` | - | `Nullable(Int16)` | Course level number |
| `is_main_course` | - | `Nullable(Bool)` | Indicates whether the course is a main course or a branch/sub-course |
| `is_starter` | - | `Bool` | Indicates whether the course is a starter course (free and accessible without login) |
| `is_draft` | - | `Bool` | Indicates whether the course is in draft mode |
| `show_in_track_page` | - | `Bool` | Indicates whether the course should be displayed on the learning track page |
| `show_in_dashboard` | - | `Bool` | Indicates whether the course should be displayed in the user dashboard |
| `has_certificate` | - | `Bool` | Indicates whether a certificate is issued for the course |
| `has_ai_question` | - | `Bool` | Indicates whether AI mentor questions are enabled for the course |
| `roadmap_certificate_image` | Category | `Nullable(String)` | Determines whether the certificate image is shown on the course roadmap page |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record last update timestamp |
| `quera_college_id` | - | `UInt32` | Course identifier in Quera College *(deprecated — should be removed)* |
| `self_study_quera_college_id` | - | `Nullable(UInt32)` | Self-study course identifier in Quera College *(deprecated — should be removed)* |
| `order` | - | `UInt32` | Display order |
| `minimum_required_grade_id` | Foreign Key | `Nullable(UInt64)` | Minimum required educational grade to access the course |

