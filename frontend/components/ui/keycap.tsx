/** Adapted from the keycaps of Kokonut UI's Command Button (MIT, https://kokonutui.com). */
export function Keycap({ children }: { children: string }) {
  return (
    <kbd
      aria-hidden="true"
      className="border-ink/40 rounded-[3px] border border-b-[3px] px-1.5 font-mono text-[13px] leading-5 font-semibold"
    >
      {children}
    </kbd>
  );
}
