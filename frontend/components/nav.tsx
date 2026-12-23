"use client";

import { motion } from "motion/react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef } from "react";

const PAGES = [
  ["/", "Home"],
  ["/ask", "Ask"],
  ["/pipeline", "Search"],
  ["/proof", "Proof"],
  ["/reliability", "Reliability"],
  ["/security", "Security"],
  ["/how-it-works", "System"],
] as const;

export function Nav() {
  const here = usePathname();
  const list = useRef<HTMLUListElement>(null);
  // On a phone the list is wider than the screen, so the current page moves to its middle
  useEffect(() => {
    const current = list.current?.querySelector<HTMLElement>("[aria-current]");
    if (current) list.current!.scrollTo({ left: current.offsetLeft - (list.current!.clientWidth - current.offsetWidth) / 2 });
  }, [here]);
  return (
    <header className={`pointer-events-none top-0 z-40 ${here === "/" ? "sticky" : "relative"} px-4 pt-3 sm:px-[3vw]`}>
      <nav aria-label="Main" className="mx-auto flex max-w-[1320px] items-center justify-between">
        <p className="hidden text-[17px] text-(--print) font-semibold tracking-[-0.02em] sm:block">Quintal knowledge desk</p>
        <ul ref={list} className="bg-paper relative shadow-far pointer-events-auto flex max-w-full overflow-x-auto rounded-full p-1 [scrollbar-width:none] max-sm:mx-auto">
          {PAGES.map(([href, name]) => (
            <li key={href}>
              <Link
                href={href}
                aria-current={here === href ? "page" : undefined}
                className="aria-[current=page]:text-paper relative flex min-h-11 items-center rounded-full px-3.5 font-semibold sm:px-4 transition-colors duration-200"
              >
                {here === href && (
                  <motion.span layoutId="here" className="bg-night absolute inset-0 rounded-full" transition={{ type: "spring", stiffness: 380, damping: 34 }} />
                )}
                <span className="relative">{name}</span>
              </Link>
            </li>
          ))}
        </ul>
      </nav>
    </header>
  );
}
