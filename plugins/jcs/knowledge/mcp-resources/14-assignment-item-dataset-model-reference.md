# Assignment Item Datasets Table Documentation

## Description

`Assignment Item Datasets` represent datasets displayed within lesson content.
These datasets support both table and chart visualizations.

**Actual table name in database:** `assignment_item_datasets`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItems` | morphedByMany | `AssignmentItem` | pivot `assignment_item_datasetables` (`assignment_item_datasetable_type` = `assignment_item`) | The assignment items (lessons/exercises) where this dataset is embedded. |
| `assignmentItemSubsections` | morphedByMany | `AssignmentItemSubsection` | pivot `assignment_item_datasetables` (type = `assignment_item_subsection`) | The microlearning subsections where this dataset is embedded. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the dataset |
| `slug` | - | `String` | String identifier used in dataset URLs |
| `data` | Field containing JSON | `String` | Dataset content |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Dataset creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Dataset last update timestamp |

---

# Assignment Item Datasetables Table Documentation

## Description

`Assignment Item Datasetables` stores the relationships between datasets and learning content items such as assignment items and assignment item subsections.
This table acts as the polymorphic pivot for the many-to-many relationship between `AssignmentItemDataset` and either `AssignmentItem` or `AssignmentItemSubsection`.

**Actual table name in database:** `assignment_item_datasetables`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItemDataset` | belongsTo | `AssignmentItemDataset` | `assignment_item_datasetables.assignment_item_dataset_id` → `assignment_item_datasets.id` | The dataset referenced by this pivot record. |
| `assignmentItemDatasetable` | morphTo | `AssignmentItem` \| `AssignmentItemSubsection` | `assignment_item_datasetables.assignment_item_datasetable_type` + `assignment_item_datasetables.assignment_item_datasetable_id` | The learning content item the dataset is attached to. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the record |
| `assignment_item_dataset_id` | Foreign Key | `UInt64` | Identifier of the related dataset |
| `assignment_item_datasetable_type` | Category | `String` | Type of the related model. Current possible values: `assignment_item` or `assignment_item_subsection` |
| `assignment_item_datasetable_id` | Foreign Key | `UInt64` | Identifier of the related model instance |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record last update timestamp |

