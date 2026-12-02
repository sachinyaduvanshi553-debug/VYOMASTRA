import React from "react";

interface StatusBadgeProps {
  status: string;
  label?: string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, label }) => {
  const normalized = status.toUpperCase();
  let classes = "border-[#788596]/40 bg-[#171F2C] text-[#788596]";

  if (normalized === "ONLINE" || normalized === "CONNECTED" || normalized === "OK") {
    classes = "border-[#78B99A]/40 bg-[#78B99A]/10 text-[#78B99A]";
  } else if (normalized.includes("NOT_INITIALISED") || normalized.includes("NOT INITIALISED")) {
    classes = "border-[#E5A94D]/40 bg-[#E5A94D]/10 text-[#E5A94D]";
  } else if (normalized.includes("NOT_TRAINED") || normalized.includes("NOT TRAINED")) {
    classes = "border-[#C6A66B]/40 bg-[#C6A66B]/10 text-[#C6A66B]";
  } else if (normalized.includes("NOT_CONNECTED") || normalized.includes("UNAVAILABLE")) {
    classes = "border-[#D76C70]/40 bg-[#D76C70]/10 text-[#D76C70]";
  }

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded border px-2 py-0.5 font-mono text-[11px] font-medium tracking-wider uppercase ${classes}`}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {label ?? status}
    </span>
  );
};
