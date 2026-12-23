import type { Metadata } from "next";
import type { ReactNode } from "react";
import "@fontsource-variable/anybody/standard.css";
import "@fontsource-variable/atkinson-hyperlegible-next/index.css";
import "@fontsource/ibm-plex-mono/400.css";
import "@fontsource/ibm-plex-mono/600.css";
import "./globals.css";
import { Nav } from "@/components/nav";

export const metadata: Metadata = {
  title: { default: "Quintal knowledge desk", template: "%s | Quintal knowledge desk" },
  description: "Ask company documents a question and see which page proves each part of the answer.",
};

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="flex min-h-dvh flex-col">
        <a href="#main" className="btn btn-main absolute left-4 z-50 -translate-y-24 focus:translate-y-4">
          Skip to content
        </a>
        <div className="mx-auto w-full max-w-[1280px] grow px-4 pb-16 sm:px-[3vw]">
          <Nav />
          <main id="main">{children}</main>
        </div>
        <footer className="bg-mat-deep px-4 py-6 text-[15px] sm:px-[3vw]">
          <p className="mx-auto max-w-[1220px]">
            Quintal Market is a fictional company and all its documents are synthetic. This site is a portfolio project.
          </p>
        </footer>
      </body>
    </html>
  );
}
