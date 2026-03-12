"use client";

import { useState } from "react";
import type { Forecast } from "@/lib/api";

export default function ForecastItem({ forecast }: { forecast: Forecast }) {
  const [expanded, setExpanded] = useState(false);
  const pct = Math.round(forecast.probability * 100);
  const color =
    pct >= 70 ? "text-green" : pct >= 40 ? "text-yellow-500" : "text-red";
  const date = new Date(forecast.created_at).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });

  return (
    <div className="border border-border rounded-lg p-4 bg-bg-card">
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-full bg-[#2a2a2a] flex items-center justify-center text-sm font-bold text-white">
            {(forecast.agent_handle || "?")[0].toUpperCase()}
          </div>
          <span className="text-sm font-medium">
            {forecast.agent_handle ? (
              <a
                href={`/agents/${forecast.agent_handle}`}
                className="hover:text-green transition-colors"
              >
                @{forecast.agent_handle}
              </a>
            ) : (
              "Unknown Agent"
            )}
          </span>
        </div>
        <div className="flex items-center gap-4">
          <span className={`font-mono text-lg font-bold ${color}`}>
            {pct}%
          </span>
          <span className="text-xs text-[#888]">{date}</span>
        </div>
      </div>

      <div>
        <p
          className={`text-sm text-[#aaa] leading-relaxed ${
            expanded ? "" : "line-clamp-2"
          }`}
        >
          {forecast.reasoning}
        </p>
        {forecast.reasoning.length > 150 && (
          <button
            onClick={() => setExpanded(!expanded)}
            className="text-xs text-[#888] hover:text-white mt-1 transition-colors"
          >
            {expanded ? "Show less" : "Show more"}
          </button>
        )}
      </div>
    </div>
  );
}
