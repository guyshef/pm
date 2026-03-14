import { beforeEach, describe, expect, it } from "vitest";
import { isAuthenticated, login, logout } from "./auth";

describe("auth", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("accepts correct credentials", () => {
    expect(login("user", "password")).toBe(true);
    expect(isAuthenticated()).toBe(true);
  });

  it("rejects wrong password", () => {
    expect(login("user", "wrong")).toBe(false);
    expect(isAuthenticated()).toBe(false);
  });

  it("rejects wrong username", () => {
    expect(login("admin", "password")).toBe(false);
    expect(isAuthenticated()).toBe(false);
  });

  it("logout clears auth state", () => {
    login("user", "password");
    logout();
    expect(isAuthenticated()).toBe(false);
  });
});
