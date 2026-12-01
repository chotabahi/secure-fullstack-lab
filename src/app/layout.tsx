import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Secure Fullstack Lab",
  description:
    "A security-first fullstack reference implementation: Next.js, TypeScript, hardened CI/CD.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}