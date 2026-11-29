# Assignment Item Chatbots Table Documentation

## Description

`Assignment Item Chatbots` represent chatbot configurations used within learning content.

**Actual table name in database:** `assignment_item_chatbots`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItems` | morphedByMany | `AssignmentItem` | pivot `assignment_item_chatbotables` (`assignment_item_chatbotable_type` = `assignment_item`) | The assignment items (lessons/exercises) where this chatbot is embedded. |
| `assignmentItemSubsections` | morphedByMany | `AssignmentItemSubsection` | pivot `assignment_item_chatbotables` (type = `assignment_item_subsection`) | The microlearning subsections where this chatbot is embedded. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the chatbot |
| `slug` | - | `String` | String identifier used in URLs |
| `title` | Field containing JSON | `Nullable(String)` | Chatbot title |
| `description` | Field containing JSON | `Nullable(String)` | Chatbot description |
| `model` | Category | `String` | Name of the LLM model used by the chatbot |
| `use_threads` | - | `Bool` | Indicates whether the chatbot considers conversation history |
| `instructions` | Field containing JSON | `Nullable(String)` | System prompt for the chatbot |
| `show_instructions` | - | `Bool` | Indicates whether the system prompt is visible |
| `is_instructions_editable` | - | `Bool` | Indicates whether the system prompt is editable |
| `temperature` | - | `Float64` | Sampling temperature of the chatbot |
| `show_temperature` | - | `Bool` | Indicates whether temperature is shown |
| `is_temperature_editable` | - | `Bool` | Indicates whether temperature is editable |
| `has_retrieval` | - | `Bool` | Indicates whether retrieval is enabled |
| `is_retrievals_editable` | - | `Bool` | Indicates whether retrieval settings are editable |
| `retrievals` | Field containing JSON | `Nullable(String)` | Retrieval configuration data |
| `is_publishable` | - | `Bool` | Indicates whether projects can be created from this chatbot |
| `is_public` | - | `Bool` | Indicates whether the chatbot is publicly accessible via URL |
| `messages_count_limit` | - | `UInt32` | Maximum number of messages allowed per user (admin exempt) |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Chatbot creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Chatbot last update timestamp |

---

# Assignment Item Chatbotables Table Documentation

## Description

`Assignment Item Chatbotables` stores the relationships between chatbots and learning content items such as assignment items and assignment item subsections.
This table acts as the polymorphic pivot for the many-to-many relationship between `AssignmentItemChatbot` and either `AssignmentItem` or `AssignmentItemSubsection`.

**Actual table name in database:** `assignment_item_chatbotables`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `assignmentItemChatbot` | belongsTo | `AssignmentItemChatbot` | `assignment_item_chatbotables.assignment_item_chatbot_id` → `assignment_item_chatbots.id` | The chatbot referenced by this pivot record. |
| `assignmentItemChatbotable` | morphTo | `AssignmentItem` \| `AssignmentItemSubsection` | `assignment_item_chatbotables.assignment_item_chatbotable_type` + `assignment_item_chatbotables.assignment_item_chatbotable_id` | The learning content item the chatbot is attached to. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the record |
| `assignment_item_chatbot_id` | Foreign Key | `UInt64` | Identifier of the related chatbot |
| `assignment_item_chatbotable_type` | Category | `String` | Type of the related model. Current possible values: `assignment_item` or `assignment_item_subsection` |
| `assignment_item_chatbotable_id` | Foreign Key | `UInt64` | Identifier of the related model instance |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Record last update timestamp |

