import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "SecureCheck — a calm read on your site's security",
  description:
    "Passive, authorised website assessment: TLS, headers, cookies, DNS and dependency risk, explained in plain language.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
