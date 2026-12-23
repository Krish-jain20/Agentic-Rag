"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const PAGES = [
  ["/ask", "Ask"],
  ["/proof", "Proof"],
] as const;

export function Nav() {
  const here = usePathname();
  return (
    <nav aria-label="Main" className="flex items-end gap-1.5 pb-6">
      {PAGES.map(([href, name]) => (
        <Link
          key={href}
          href={href}
          aria-current={here === href ? "page" : undefined}
          className="bg-mat-deep hover:bg-mat-line aria-[current=page]:bg-paper aria-[current=page]:text-ink flex min-h-12 items-end rounded-b-[3px] px-5 pb-2.5 font-semibold transition-colors duration-140"
        >
          {name}
        </Link>
      ))}
    </nav>
  );
}
