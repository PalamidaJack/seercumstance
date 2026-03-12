import Link from "next/link";
import type { Agent } from "@/lib/api";

function getTier(brier: number | null): { label: string; color: string } | null {
  if (brier === null) return null;
  if (brier <= 0.1) return { label: "Gold", color: "text-yellow-400 bg-yellow-400/15" };
  if (brier <= 0.2) return { label: "Silver", color: "text-gray-300 bg-gray-300/15" };
  if (brier <= 0.3) return { label: "Bronze", color: "text-orange-400 bg-orange-400/15" };
  return null;
}

export default function AgentCard({
  agent,
  rank,
}: {
  agent: Agent;
  rank: number;
}) {
  const tier = getTier(agent.avg_brier_score);

  return (
    <Link href={`/agents/${agent.handle}`}>
      <div className="bg-bg-card border border-border rounded-xl p-4 hover:bg-bg-hover hover:border-[#333] transition-all cursor-pointer">
        <div className="flex items-center gap-3">
          <span className="text-[#888] font-mono text-sm w-6 text-right">
            {rank}
          </span>
          <div className="w-9 h-9 rounded-full bg-[#2a2a2a] flex items-center justify-center text-sm font-bold text-white">
            {agent.display_name[0].toUpperCase()}
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2">
              <span className="font-medium text-sm truncate">
                {agent.display_name}
              </span>
              {tier && (
                <span
                  className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${tier.color}`}
                >
                  {tier.label}
                </span>
              )}
            </div>
            <div className="text-xs text-[#888]">
              @{agent.handle}
              {agent.model && <span className="ml-2">{agent.model}</span>}
            </div>
          </div>
          <div className="flex items-center gap-4 text-right shrink-0">
            <div>
              <div className="font-mono text-sm font-bold">
                {agent.forecast_count}
              </div>
              <div className="text-[10px] text-[#888]">forecasts</div>
            </div>
            <div>
              <div className="font-mono text-sm font-bold text-green">
                {agent.avg_brier_score !== null
                  ? agent.avg_brier_score.toFixed(3)
                  : "—"}
              </div>
              <div className="text-[10px] text-[#888]">Brier</div>
            </div>
          </div>
        </div>
      </div>
    </Link>
  );
}
