/**
 * Validates that a path is safe to use as an internal redirect target.
 * Blocks absolute URLs, protocol-relative URLs, backslash tricks and
 * control characters - the classic open-redirect vectors.
 */
export function safeInternalPath(input: string): string {
  const trimmed = input.trim();

  if (trimmed.length === 0) {
    throw new Error("Redirect path must not be empty");
  }
  if (!trimmed.startsWith("/")) {
    throw new Error("Redirect path must be relative to the site root");
  }
  if (trimmed.startsWith("//") || trimmed.startsWith("/\\")) {
    throw new Error("Protocol-relative redirects are not allowed");
  }
  if (trimmed.includes("\\") || trimmed.includes("\r") || trimmed.includes("\n")) {
    throw new Error("Backslashes and line breaks are not allowed in redirect paths");
  }
  if (/[\u0000-\u001f\u007f]/.test(trimmed)) {
    throw new Error("Control characters are not allowed in redirect paths");
  }

  return trimmed;
}