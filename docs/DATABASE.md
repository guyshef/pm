# Database Schema

SQLite database. Path defaults to `pm.db` in the working directory; override with the `DB_PATH` environment variable.

## Tables

### users
| Column   | Type    | Notes                  |
|----------|---------|------------------------|
| id       | INTEGER | Primary key            |
| username | TEXT    | Unique, not null       |

Seeded with a single user: `id=1, username="user"`.

### columns
| Column   | Type    | Notes                         |
|----------|---------|-------------------------------|
| id       | TEXT    | Primary key (e.g. "col-todo") |
| user_id  | INTEGER | FK → users.id                 |
| title    | TEXT    | Display name                  |
| position | INTEGER | Ordering within the board     |

### cards
| Column    | Type    | Notes                           |
|-----------|---------|---------------------------------|
| id        | TEXT    | Primary key (e.g. "card-1")     |
| column_id | TEXT    | FK → columns.id                 |
| title     | TEXT    | Card title                      |
| details   | TEXT    | Body text, defaults to ""       |
| position  | INTEGER | Ordering within the column      |

## Notes

- Foreign keys are enforced (`PRAGMA foreign_keys = ON`).
- `init_db()` uses `CREATE TABLE IF NOT EXISTS` — safe to call on every startup.
- Seed data (5 columns, 8 cards) is inserted only when the `columns` table is empty.
- Card positions are 0-indexed integers. After any move, positions within affected columns are normalized back to `0, 1, 2, ...`.
