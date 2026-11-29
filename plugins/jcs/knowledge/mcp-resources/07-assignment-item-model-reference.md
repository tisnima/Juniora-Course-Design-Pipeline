# Assignment Items Table Documentation

## Description

`Assignment Items` represent the lessons and exercises within course assignments/chapters.

**Actual table name in database:** `assignment_items`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignment` | belongsTo | `Assignment` | `assignment_items.assignment_id` → `assignments.id` | The assignment/chapter that owns this item. |
| `itemable` | morphTo | `Problem` | `assignment_items.itemable_type` + `assignment_items.itemable_id` | The related exercise entity. When `itemable_type` is `problem`, the item is an exercise; otherwise it is a lesson. |
| `assignmentItemSections` | hasMany | `AssignmentItemSection` | `assignment_item_sections.assignment_item_id` → `assignment_items.id` | The microlearning sections of this item. |
| `assignmentItemSubsections` | hasManyThrough | `AssignmentItemSubsection` (through `AssignmentItemSection`) | via `assignment_item_sections.assignment_item_id` → `assignment_item_subsections.assignment_item_section_id` | All microlearning subsections of this item across its sections. |
| `formProblems` | morphToMany | `FormProblem` | pivot `form_problemables` (`form_problemable_type` = `assignment_item`) | Form-based questions embedded in this item. |
| `assignmentItemMultiChoiceQuestions` | morphToMany | `AssignmentItemMultiChoiceQuestion` | pivot `assignment_item_multi_choice_questionables` (type = `assignment_item`) | Multi-choice questions embedded in this item. |
| `assignmentItemInteractiveQuestions` | morphToMany | `AssignmentItemInteractiveQuestion` | pivot `assignment_item_interactive_questionables` (type = `assignment_item`) | Interactive questions embedded in this item. |
| `assignmentItemCompletionQuestions` | morphToMany | `AssignmentItemCompletionQuestion` | pivot `assignment_item_completion_questionables` (type = `assignment_item`) | Fill-in-the-blank questions embedded in this item. |
| `assignmentItemCodeCompletionQuestions` | morphToMany | `AssignmentItemCodeCompletionQuestion` | pivot `assignment_item_code_completion_questionables` (type = `assignment_item`) | Code completion questions embedded in this item. |
| `assignmentItemDatasets` | morphToMany | `AssignmentItemDataset` | pivot `assignment_item_datasetables` (type = `assignment_item`) | Datasets/charts embedded in this item. |
| `assignmentItemChatbots` | morphToMany | `AssignmentItemChatbot` | pivot `assignment_item_chatbotables` (type = `assignment_item`) | Chatbots embedded in this item. |
| `blockPyEditors` | morphToMany | `BlockPyEditor` | pivot `block_py_editorables` (type = `assignment_item`) | BlockPy editors embedded in this item. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the lesson/exercise |
| `assignment_id` | Foreign Key | `UInt64` | Identifier of the assignment/chapter the item belongs to |
| `order` | - | `UInt32` | Display order |
| `title` | Field containing JSON | `String` | Title of the lesson/exercise |
| `icon` | Category | `Nullable(String)` | Icon name for the lesson/exercise. Current possible values are: `b-book` (lesson), `b-command` (exercise), `b-project` (project), or `b-video` (video) |
| `score` | Score | `UInt32` | Score of the lesson/exercise (currently only used in code battles) |
| `description` | Field containing JSON | `String` | Content of the lesson/exercise |
| `solution` | Category | `Nullable(String)` | Solution content of the lesson/exercise. Currently displayed only in block-based exercises as a button in the corner of the block editor |
| `teacher_solution` | - | `Nullable(String)` | Teacher-specific solution content, visible only to users with the teacher role |
| `teacher_assistant` | Category | `Nullable(String)` | Teaching assistant content used to help instructors teach the course, visible only to admins |
| `is_enabled` | - | `Bool` | Indicates whether the lesson/exercise is visible to regular users |
| `has_editor` | - | `Bool` | For lessons, specifies whether a code editor should be displayed |
| `min_grade` | Foreign Key | `Nullable(UInt32)` | If set, specifies the minimum educational grade required to view the lesson/exercise |
| `max_grade` | Foreign Key | `Nullable(UInt32)` | If set, specifies the maximum educational grade allowed to view the lesson/exercise |
| `ai_pre_prompt` | - | `Nullable(String)` | Text inserted before the user's question in prompts sent to Juia AI |
| `ai_post_prompt` | - | `Nullable(String)` | Text inserted after the user's question in prompts sent to Juia AI |
| `itemable_type` | Category | `Nullable(String)` | If set, the value is always `problem`. In this case, `itemable_id` specifies the related `Problem` identifier, and the Assignment Item is considered an exercise rather than a lesson |
| `itemable_id` | Foreign Key | `Nullable(UInt64)` | Identifier of the related `Problem` entity |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Lesson/exercise creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Lesson/exercise last update timestamp |

