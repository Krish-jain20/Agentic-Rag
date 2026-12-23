"use client";

import { type KeyboardEvent, useState } from "react";
import { Keycap } from "@/components/ui/keycap";
import { useAutoResizeTextarea } from "@/hooks/use-auto-resize-textarea";

const MAX = 500;

/** The structure follows Kokonut UI's AI Prompt (MIT), reduced to what this product really does. */
export function MessageBox(props: { busy: boolean; followUp: boolean; onAsk: (text: string) => void; onStop: () => void }) {
  const [text, setText] = useState("");
  const box = useAutoResizeTextarea(text, 160);
  const ready = text.trim().length > 0 && !props.busy;

  const send = () => {
    if (!ready) return;
    props.onAsk(text.trim());
    setText("");
  };
  const onKeyDown = (event: KeyboardEvent) => {
    if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
      event.preventDefault();
      send();
    }
  };

  return (
    <form
      onSubmit={(event) => {
        event.preventDefault();
        send();
      }}
      className="sheet has-[textarea:focus-visible]:outline-mark p-2 has-[textarea:focus-visible]:outline-3 has-[textarea:focus-visible]:outline-offset-3"
    >
      <label htmlFor="question" className="sr-only">
        Your question
      </label>
      <textarea
        id="question"
        ref={box}
        rows={1}
        value={text}
        maxLength={MAX}
        onChange={(event) => setText(event.target.value)}
        onKeyDown={onKeyDown}
        placeholder={props.followUp ? "Ask a follow-up" : "Ask about a policy, a number or an incident"}
        className="placeholder:text-ink-soft block w-full resize-none bg-transparent px-2 py-2 text-lg outline-none"
      />
      <div className="flex items-center gap-3 pl-2">
        <p className="text-ink-soft mr-auto text-sm">
          {text.length > MAX - 100 ? `${MAX - text.length} characters left` : "Do not enter personal data."}
        </p>
        {props.busy ? (
          <button type="button" className="btn" onClick={props.onStop}>
            Stop
          </button>
        ) : (
          <button type="submit" className="btn btn-main" disabled={!ready}>
            Ask <Keycap>Enter</Keycap>
          </button>
        )}
      </div>
    </form>
  );
}
