import { useState } from "react";
import type { ValidationCheck } from "../types";

interface Props {
  checks: ValidationCheck[];
}

export function ValidationSection({ checks }: Props) {
  const [expanded, setExpanded] = useState(false);

  const fails = checks.filter((c) => c.severity === "FAIL");
  const warns = checks.filter((c) => c.severity === "WARN");
  const passes = checks.filter((c) => c.severity === "PASS");

  if (checks.length === 0) return null;

  const categories = [...new Set(checks.map((c) => c.category))];

  return (
    <div className="mt-4 border border-gray-200 rounded-xl overflow-hidden">
      <button
        type="button"
        className="w-full flex items-center justify-between px-4 py-3 bg-gray-50 hover:bg-gray-100 transition-colors"
        onClick={() => setExpanded((v) => !v)}
      >
        <span className="text-sm font-bold text-gray-800">
          Checklist ABNT / NBR
        </span>
        <span className="flex items-center gap-2 text-xs">
          {fails.length > 0 && (
            <span className="px-2 py-0.5 bg-red-100 text-red-700 rounded-full font-semibold">
              {fails.length} FAIL
            </span>
          )}
          {warns.length > 0 && (
            <span className="px-2 py-0.5 bg-amber-100 text-amber-700 rounded-full font-semibold">
              {warns.length} WARN
            </span>
          )}
          <span className="px-2 py-0.5 bg-green-100 text-green-700 rounded-full font-semibold">
            {passes.length} OK
          </span>
          <span className="ml-1 text-gray-400">{expanded ? "▲" : "▼"}</span>
        </span>
      </button>

      {expanded && (
        <div className="divide-y divide-gray-100">
          {categories.map((cat) => {
            const catChecks = checks.filter((c) => c.category === cat);
            return (
              <div key={cat} className="px-4 py-3">
                <p className="text-xs font-bold text-gray-500 uppercase tracking-wide mb-2">
                  {cat}
                </p>
                <div className="space-y-1.5">
                  {catChecks.map((check) => (
                    <div
                      key={check.check_id}
                      className="flex items-start gap-2"
                    >
                      <span
                        className={`mt-0.5 shrink-0 text-xs font-bold px-1.5 py-0.5 rounded ${
                          check.severity === "FAIL"
                            ? "bg-red-100 text-red-700"
                            : check.severity === "WARN"
                              ? "bg-amber-100 text-amber-700"
                              : "bg-green-100 text-green-700"
                        }`}
                      >
                        {check.check_id}
                      </span>
                      <div>
                        <p className="text-xs text-gray-700 leading-snug">
                          {check.description}
                        </p>
                        {check.detail && (
                          <p className="text-xs text-gray-400 mt-0.5">
                            {check.detail}
                          </p>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
