import { render, screen, waitFor, within, act } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, vi } from "vitest";
import { KanbanBoard } from "@/components/KanbanBoard";
import { initialData } from "@/lib/kanban";

function mockFetch() {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockImplementation(async (url: string, options?: RequestInit) => {
      const method = options?.method ?? "GET";
      if (method === "GET") {
        return { ok: true, status: 200, json: () => Promise.resolve(initialData) };
      }
      if (method === "DELETE") {
        return { ok: true, status: 204 };
      }
      if (typeof url === "string" && url.includes("/api/chat")) {
        return {
          ok: true,
          status: 200,
          json: () => Promise.resolve({ reply: "Mock AI reply", board: initialData }),
        };
      }
      return { ok: true, status: 201, json: () => Promise.resolve({}) };
    })
  );
}

const getFirstColumn = () => screen.getAllByTestId(/column-/i)[0];

describe("KanbanBoard", () => {
  beforeEach(() => mockFetch());
  afterEach(() => vi.unstubAllGlobals());

  it("renders five columns", async () => {
    render(<KanbanBoard />);
    await waitFor(() => expect(screen.getAllByTestId(/column-/i)).toHaveLength(5));
  });

  it("renames a column", async () => {
    render(<KanbanBoard />);
    await waitFor(() => screen.getAllByTestId(/column-/i));
    const column = getFirstColumn();
    const input = within(column).getByLabelText("Column title");
    await userEvent.clear(input);
    await userEvent.type(input, "New Name");
    expect(input).toHaveValue("New Name");
  });

  it("opens chat sidebar and sends a message", async () => {
    render(<KanbanBoard />);
    await waitFor(() => screen.getAllByTestId(/column-/i));

    await userEvent.click(screen.getByTestId("chat-toggle"));
    expect(screen.getByTestId("chat-sidebar")).toBeInTheDocument();

    const input = screen.getByTestId("chat-input");
    await userEvent.type(input, "Hello AI");
    await userEvent.click(screen.getByRole("button", { name: /send/i }));

    await waitFor(() => screen.getByText("Mock AI reply"));
  });

  it("adds and removes a card", async () => {
    render(<KanbanBoard />);
    await waitFor(() => screen.getAllByTestId(/column-/i));
    const column = getFirstColumn();

    await userEvent.click(within(column).getByRole("button", { name: /add a card/i }));
    await userEvent.type(within(column).getByPlaceholderText(/card title/i), "New card");
    await userEvent.type(within(column).getByPlaceholderText(/details/i), "Notes");
    await userEvent.click(within(column).getByRole("button", { name: /add card/i }));

    expect(within(column).getByText("New card")).toBeInTheDocument();

    await userEvent.click(
      within(column).getByRole("button", { name: /delete new card/i })
    );
    expect(within(column).queryByText("New card")).not.toBeInTheDocument();
  });
});
