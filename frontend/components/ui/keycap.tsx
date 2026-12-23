/** Adapted from the keycaps of Kokonut UI's Command Button (MIT, https://kokonutui.com). */
export function Keycap({ children }: { children: string }) {
  return (
    <kbd
      aria-hidden="true"
      className="rounded-[5px] border border-current/40 px-1.5 font-mono text-[13px] leading-5 font-semibold"
    >
      {children}
    </kbd>
  );
}
