import { describe, expect, it } from "vitest";
import { safeInternalPath } from "./validate";

describe("safeInternalPath", () => {
  it("accepts ordinary internal paths", () => {
    expect(safeInternalPath("/dashboard")).toBe("/dashboard");
    expect(safeInternalPath("/settings/profile?tab=security")).toBe(
      "/settings/profile?tab=security",
    );
  });

  it("trims surrounding whitespace", () => {
    expect(safeInternalPath("  /ok  ")).toBe("/ok");
  });

  it("rejects empty input", () => {
    expect(() => safeInternalPath("")).toThrow();
    expect(() => safeInternalPath("   ")).toThrow();
  });

  it("rejects absolute and protocol-relative URLs (open redirects)", () => {
    expect(() => safeInternalPath("https://evil.example")).toThrow();
    expect(() => safeInternalPath("//evil.example")).toThrow();
    expect(() => safeInternalPath("/\\evil.example")).toThrow();
  });

  it("rejects header-splitting and control characters", () => {
    expect(() => safeInternalPath("/a\r\nLocation: https://evil.example")).toThrow();
    expect(() => safeInternalPath("/a\u0000b")).toThrow();
  });

  it("rejects backslash tricks", () => {
    expect(() => safeInternalPath("/a\\b")).toThrow();
  });
});