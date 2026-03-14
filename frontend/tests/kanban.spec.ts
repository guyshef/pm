import { expect, test } from "@playwright/test";

// Helper: set auth in localStorage before page load
async function signIn(page: import("@playwright/test").Page) {
  await page.addInitScript(() => localStorage.setItem("authenticated", "1"));
}

// --- Auth tests ---

test("login page loads at /", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeVisible();
  await expect(page.getByRole("button", { name: /sign in/i })).toBeVisible();
});

test("redirects to /board after successful login", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Username").fill("user");
  await page.getByLabel("Password").fill("password");
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL("**/board");
  await expect(page.locator('[data-testid^="column-"]')).toHaveCount(5);
});

test("shows error on wrong credentials", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Username").fill("user");
  await page.getByLabel("Password").fill("wrong");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page.getByText("Invalid username or password.")).toBeVisible();
});

test("redirects unauthenticated user from /board to /", async ({ page }) => {
  await page.goto("/board");
  await page.waitForURL("/");
  await expect(page.getByRole("button", { name: /sign in/i })).toBeVisible();
});

test("sign out returns to login", async ({ page }) => {
  await signIn(page);
  await page.goto("/board");
  await page.getByRole("button", { name: /sign out/i }).click();
  await page.waitForURL("/");
  await expect(page.getByRole("button", { name: /sign in/i })).toBeVisible();
});

// --- Kanban tests (require auth) ---

test("loads the kanban board", async ({ page }) => {
  await signIn(page);
  await page.goto("/board");
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeVisible();
  await expect(page.locator('[data-testid^="column-"]')).toHaveCount(5);
});

test("adds a card to a column", async ({ page }) => {
  await signIn(page);
  await page.goto("/board");
  const firstColumn = page.locator('[data-testid^="column-"]').first();
  await firstColumn.getByRole("button", { name: /add a card/i }).click();
  await firstColumn.getByPlaceholder("Card title").fill("Playwright card");
  await firstColumn.getByPlaceholder("Details").fill("Added via e2e.");
  await firstColumn.getByRole("button", { name: /add card/i }).click();
  await expect(firstColumn.getByText("Playwright card")).toBeVisible();
});

test("moves a card between columns", async ({ page }) => {
  await signIn(page);
  await page.goto("/board");
  const card = page.getByTestId("card-card-1");
  const targetColumn = page.getByTestId("column-col-review");
  const cardBox = await card.boundingBox();
  const columnBox = await targetColumn.boundingBox();
  if (!cardBox || !columnBox) {
    throw new Error("Unable to resolve drag coordinates.");
  }

  await page.mouse.move(
    cardBox.x + cardBox.width / 2,
    cardBox.y + cardBox.height / 2
  );
  await page.mouse.down();
  await page.mouse.move(
    columnBox.x + columnBox.width / 2,
    columnBox.y + 120,
    { steps: 12 }
  );
  await page.mouse.up();
  await expect(targetColumn.getByTestId("card-card-1")).toBeVisible();
});
