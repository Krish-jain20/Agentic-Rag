import type { Metadata } from "next";
import type { ReactNode } from "react";
import "@fontsource-variable/google-sans-flex/wght.css";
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
        <Nav />
        <main id="main" className="grow">
          {children}
        </main>
        <footer className="night bg-night text-paper px-4 py-8 sm:px-[3vw]">
          <p className="mx-auto max-w-[1320px] text-[15px]">
            Quintal Market is a fictional company and all its documents are synthetic. The order database holds real, anonymised orders by Olist (Kaggle, CC BY-NC-SA 4.0). This site is a portfolio project.
          </p>
        </footer>
      </body>
    </html>
  );
}
