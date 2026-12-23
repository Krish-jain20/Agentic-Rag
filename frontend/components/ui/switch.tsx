"use client";

import { motion } from "motion/react";

const GLIDE = { type: "spring", stiffness: 260, damping: 32 } as const;

/** Buttons in one bar. The dark piece slides to the chosen one. */
export function Switch<T extends string>(props: { name: string; options: readonly (readonly [T, string])[]; value: T; onChange: (value: T) => void }) {
  return (
    <fieldset className="bg-paper shadow-near flex w-fit flex-wrap rounded-[14px] p-1">
      <legend className="sr-only">{props.name}</legend>
      {props.options.map(([value, label]) => (
        <button
          key={value}
          type="button"
          aria-pressed={value === props.value}
          onClick={() => props.onChange(value)}
          className="aria-pressed:text-paper relative min-h-11 rounded-[10px] px-4 font-semibold transition-colors duration-200"
        >
          {value === props.value && <motion.span layoutId={props.name} className="bg-night absolute inset-0 rounded-[10px]" transition={GLIDE} />}
          <span className="relative">{label}</span>
        </button>
      ))}
    </fieldset>
  );
}
