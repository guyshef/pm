# Code Review

Reviewed against the project goals in AGENTS.md and the current plan stage (Part 2 complete, Part 3 next).

---

## Bugs

### 1. `backend/Dockerfile` — `uv sync` will fail at build time — FIXED

~~`uv sync` requires a `uv.lock` lockfile, which does not exist in the repo.~~
Fixed: changed to `uv pip install --system fastapi "uvicorn[standard]"`. Installs dependencies directly into the system Python — no lockfile or package build required. `pyproject.toml` `[build-system]` block (broken hatchling config) also removed as the backend is not a distributable package.

### 2. `backend/docker-compose.yml` — volume mount conflicts with `uv` virtualenv — FIXED

~~The compose file mounts the host `backend/` directory over `/app`, which shadows the `.venv` that `uv sync` creates inside the container.~~
Fixed as a side-effect of Bug 1: packages are now installed to the system Python, not a `.venv`, so the volume mount no longer conflicts. Also removed the obsolete `version: '3.8'` key from the compose file.

---

## Issues for upcoming parts

### 3. `frontend/next.config.ts` — static export not configured

Part 3 requires Next.js to produce static files for FastAPI to serve. The config is currently empty. It will need `output: 'export'` before the build is usable by the backend.

### 4. `frontend/src/components/KanbanColumn.tsx` — rename fires on every keystroke

The column title `<input>` calls `onRename` on every `onChange`. This is fine while state is local, but once wired to the backend API (Part 7) it will send a request on every keypress. Will need debouncing or an on-blur commit at that stage.

---

## Minor code quality

### 5. `frontend/src/components/KanbanBoard.tsx` — unnecessary `useMemo`

```tsx
const cardsById = useMemo(() => board.cards, [board.cards]);
```

This memo performs no transformation — it returns the same object reference. `const cardsById = board.cards` is equivalent and clearer.

### 6. `KanbanCard.tsx` and `KanbanCardPreview.tsx` — duplicated markup

The two components share nearly identical JSX (title, details, shadow, padding). The only difference is `KanbanCardPreview` omits the delete button. Not urgent for MVP, but worth extracting a shared base card component before the AI chat work (Part 10) adds more card states.

### 7. `scripts/start.sh` / `start.bat` / `stop.sh` / `stop.bat` — legacy `docker-compose` CLI — FIXED

~~All scripts use `docker-compose` (Compose v1, standalone binary).~~
Fixed: all four scripts updated to `docker compose` (Compose v2).

---

## Test coverage gaps

### 8. No drag-and-drop unit test

`moveCard` is well-tested in `kanban.test.ts`, but the drag interaction in `KanbanBoard` (the `handleDragEnd` handler) has no unit-level coverage. Testing dnd-kit interactions in jsdom is non-trivial, so this is acceptable for now, but the E2E drag test below carries the full weight of this.

### 9. E2E drag test uses raw mouse coordinates (fragile)

`kanban.spec.ts` moves a card by computing `boundingBox()` coordinates and using `page.mouse` directly. This is sensitive to layout changes (column widths, viewport size, scroll position). Playwright's `dragTo()` or the drag API would be more robust for future-proofing.

### 10. No backend tests exist yet

`backend/app/main.py` has no tests. This is expected at Part 2 but should be addressed in Part 6. The `pyproject.toml` also has no test dependencies (e.g. `pytest`, `httpx`) declared.

---

## What is working well

- **Data model** (`kanban.ts`): Clean separation of `BoardData`, `Column`, and `Card`. `moveCard` is a pure function, well-structured, and fully unit-tested.
- **Component decomposition**: `KanbanBoard` → `KanbanColumn` → `KanbanCard` / `NewCardForm` is a logical hierarchy with clear prop interfaces.
- **Styling**: CSS custom properties in `globals.css` match the defined color scheme precisely. Tailwind v4 `@theme inline` is used correctly.
- **`NewCardForm`**: Handles open/close state, resets on submit and cancel, guards against empty title.
- **Test IDs**: `data-testid` attributes on columns and cards make both unit and E2E tests reliable and readable.
- **`KanbanCard` delete button**: Uses `aria-label` with the card title, making it accessible and testable by name.
- **Playwright config**: `webServer` block auto-manages the dev server cleanly; `reuseExistingServer: true` avoids conflicts with a running dev server.
