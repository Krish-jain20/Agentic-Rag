"use client";

import { useLayoutEffect, useRef } from "react";

/** Adapted from Kokonut UI (MIT, https://kokonutui.com): a text box that grows with its text. */
export function useAutoResizeTextarea(value: string, maxHeight: number) {
  const ref = useRef<HTMLTextAreaElement>(null);
  useLayoutEffect(() => {
    const box = ref.current;
    if (!box) return;
    box.style.height = "0px";
    box.style.height = `${Math.min(box.scrollHeight, maxHeight)}px`;
  }, [value, maxHeight]);
  return ref;
}
