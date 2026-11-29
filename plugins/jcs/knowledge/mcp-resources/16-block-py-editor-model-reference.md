# BlockPy Editors Table Documentation

## Description

Each `BlockPy Editor` represents a BlockPy editor instance that can be embedded inside `Assignment Item` content.
Usage details are documented in the Junyora content guidelines:

https://docs.google.com/document/d/1-4c01N9ZhNXWzOcT7trBZ2IHb9e9I7Z9Shp16XhCZEM/edit?usp=sharing

**Actual table name in database:** `block_py_editors`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItems` | morphedByMany | `AssignmentItem` | pivot `block_py_editorables` (`block_py_editorable_type` = `assignment_item`) | The assignment items (lessons/exercises) where this editor is embedded. |
| `assignmentItemSubsections` | morphedByMany | `AssignmentItemSubsection` | pivot `block_py_editorables` (type = `assignment_item_subsection`) | The microlearning subsections where this editor is embedded. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the editor |
| `slug` | - | `String` | String identifier used when embedding the editor in lesson content |
| `data` | Field containing JSON | `Nullable(String)` | Editor content/configuration |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Editor creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Editor last update timestamp |

