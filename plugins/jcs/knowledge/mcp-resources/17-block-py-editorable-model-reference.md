# BlockPy Editorables Table Documentation

## Description

`BlockPy Editorables` stores the relationships between BlockPy editors and learning content items such as assignment items and assignment item subsections.
This table acts as the polymorphic pivot for the many-to-many relationship between `BlockPyEditor` and either `AssignmentItem` or `AssignmentItemSubsection`.

**Actual table name in database:** `block_py_editorables`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `blockPyEditor` | belongsTo | `BlockPyEditor` | `block_py_editorables.block_py_editor_id` → `block_py_editors.id` | The BlockPy editor referenced by this pivot record. |
| `blockPyEditorable` | morphTo | `AssignmentItem` \| `AssignmentItemSubsection` | `block_py_editorables.block_py_editorable_type` + `block_py_editorables.block_py_editorable_id` | The learning content item the editor is attached to. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the record |
| `block_py_editor_id` | Foreign Key | `UInt64` | Identifier of the related BlockPy editor |
| `block_py_editorable_type` | Category | `String` | Type of the related model. Current possible values: `assignment_item` or `assignment_item_subsection` |
| `block_py_editorable_id` | Foreign Key | `UInt64` | Identifier of the related model instance |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record last update timestamp |

