# Tracks Table Documentation

## Description

The `Tracks` model is used to store information about learning paths.
It includes data such as title, description, suitable age range, and other metadata related to educational tracks.

**Actual table name in database:** `tracks`

---

## Relationships

| Method | Type | Related Model | Foreign Key / Pivot | Description |
|---|---|---|---|---|
| `courses` | hasMany | `Course` | `courses.track_id` → `tracks.id` | The courses that belong to this learning track. |

---

## Fields

| Field Name | Field Type | Data Type | Description |
|---|---|---|---|
| `id` | Entity Key | `UInt64` | Unique identifier of the learning track |
| `dark_image` | Category | `Nullable(String)` | Image displayed in dark mode |
| `slug` | Category | `String` | String identifier used in URLs for the learning track |
| `title` | Field containing JSON | `String` | Title of the learning track |
| `tagline` | Field containing JSON | `String` | Subtitle of the learning track |
| `has_placement_option_in_purchase_page` | - | `Bool` | Indicates whether the track has placement testing (no longer used; should be removed) |
| `features` | Category | `Nullable(String)` | Track features (no longer used; should be removed) |
| `is_visible` | - | `Bool` | Indicates whether the learning track is visible on the website |
| `description` | Field containing JSON | `String` | Description of the learning track |
| `second_description` | Description | `Nullable(String)` | Secondary description of the learning track |
| `main_courses_description` | Description | `Nullable(String)` | Description of main courses in the track |
| `side_courses_description` | Description | `Nullable(String)` | Description of side courses in the track |
| `content` | Category | `Nullable(String)` | Information about the content included in the learning track |
| `age_from` | Category | `Nullable(String)` | Minimum suitable age for the learning track |
| `age_up_to` | Category | `Nullable(String)` | Maximum suitable age for the learning track |
| `projects_count` | Category | `Nullable(String)` | Number of projects in the learning track |
| `created_at` | Creation Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Track creation timestamp |
| `updated_at` | Updated Timestamp | `Nullable(DateTime64(3, 'Asia/Tehran'))` | Track last update timestamp |
| `price` | - | `Float64` | Price of the learning track |
| `bg_color` | - | `Nullable(String)` | Background color of the track |
| `image` | Category | `Nullable(String)` | Image displayed in light mode |
| `desktop_illustration` | - | `Nullable(String)` | Desktop illustration for the track page (deprecated; should be removed) |
| `mobile_illustration` | - | `Nullable(String)` | Mobile illustration for the track page (deprecated; should be removed) |
| `order` | - | `UInt32` | Display order of the track |

