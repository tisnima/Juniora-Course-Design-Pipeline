# Assignment Item Subsections Table Documentation

## Description

`Assignment Item Subsections` represent the subsections of microlearning lessons.

**Actual table name in database:** `assignment_item_subsections`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItemSection` | belongsTo | `AssignmentItemSection` | `assignment_item_subsections.assignment_item_section_id` → `assignment_item_sections.id` | The section that owns this subsection. |
| `formProblems` | morphToMany | `FormProblem` | pivot `form_problemables` (`form_problemable_type` = `assignment_item_subsection`) | Form-based questions embedded in this subsection. |
| `assignmentItemMultiChoiceQuestions` | morphToMany | `AssignmentItemMultiChoiceQuestion` | pivot `assignment_item_multi_choice_questionables` (type = `assignment_item_subsection`) | Multi-choice questions embedded in this subsection. |
| `assignmentItemInteractiveQuestions` | morphToMany | `AssignmentItemInteractiveQuestion` | pivot `assignment_item_interactive_questionables` (type = `assignment_item_subsection`) | Interactive questions embedded in this subsection. |
| `assignmentItemCompletionQuestions` | morphToMany | `AssignmentItemCompletionQuestion` | pivot `assignment_item_completion_questionables` (type = `assignment_item_subsection`) | Fill-in-the-blank questions embedded in this subsection. |
| `assignmentItemCodeCompletionQuestions` | morphToMany | `AssignmentItemCodeCompletionQuestion` | pivot `assignment_item_code_completion_questionables` (type = `assignment_item_subsection`) | Code completion questions embedded in this subsection. |
| `assignmentItemDatasets` | morphToMany | `AssignmentItemDataset` | pivot `assignment_item_datasetables` (type = `assignment_item_subsection`) | Datasets/charts embedded in this subsection. |
| `assignmentItemChatbots` | morphToMany | `AssignmentItemChatbot` | pivot `assignment_item_chatbotables` (type = `assignment_item_subsection`) | Chatbots embedded in this subsection. |
| `blockPyEditors` | morphToMany | `BlockPyEditor` | pivot `block_py_editorables` (type = `assignment_item_subsection`) | BlockPy editors embedded in this subsection. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the subsection |
| `assignment_item_section_id` | Foreign Key | `UInt64` | Identifier of the section that this subsection belongs to |
| `title` | Field containing JSON | `String` | Subsection title (displayed only to admins in the course content editing page) |
| `description` | Field containing JSON | `String` | Content of the subsection |
| `order` | - | `UInt32` | Display order |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Subsection creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Subsection last update timestamp |

