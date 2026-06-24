"use client";

import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";

const labelCls =
  "block text-[11px] font-mono uppercase tracking-[0.16em] text-white/40 mb-1.5";
const fieldCls =
  "bg-black/40 border-white/15 text-white placeholder:text-white/30 focus-visible:ring-[#FF3D68]";

export function Field({
  label,
  value,
  onChange,
  textarea,
  rows = 3,
  placeholder,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  textarea?: boolean;
  rows?: number;
  placeholder?: string;
}) {
  return (
    <label className="block mb-4">
      <span className={labelCls}>{label}</span>
      {textarea ? (
        <Textarea
          value={value}
          rows={rows}
          placeholder={placeholder}
          onChange={(e) => onChange(e.target.value)}
          className={fieldCls}
        />
      ) : (
        <Input
          value={value}
          placeholder={placeholder}
          onChange={(e) => onChange(e.target.value)}
          className={fieldCls}
        />
      )}
    </label>
  );
}

/**
 * String[] editor — ek line = ek item. Typing natural rahe isliye
 * empty lines mid-edit allow hain; cleaning save ke time hoti hai.
 */
export function ListEditor({
  label,
  items,
  onChange,
}: {
  label: string;
  items: string[];
  onChange: (v: string[]) => void;
}) {
  return (
    <label className="block mb-4">
      <span className={labelCls}>
        {label} <span className="text-white/25 normal-case">(one per line)</span>
      </span>
      <Textarea
        value={items.join("\n")}
        rows={Math.max(2, items.length + 1)}
        onChange={(e) => onChange(e.target.value.split("\n"))}
        className={fieldCls}
      />
    </label>
  );
}

export function clean(items: string[]): string[] {
  return items.map((s) => s.trim()).filter(Boolean);
}

export function Panel({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div
      className={`rounded-xl border border-white/10 bg-black/40 backdrop-blur-md p-5 ${className}`}
    >
      {children}
    </div>
  );
}