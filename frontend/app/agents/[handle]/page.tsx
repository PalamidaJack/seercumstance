import { getAgent, getAgentForecasts } from "@/lib/api";
import { notFound } from "next/navigation";
import CategoryTag from "@/components/CategoryTag";

function getTier(brier: number | null) {
  if (brier === null) return null;
  if (brier <= 0.1) return { label: "Gold", color: "text-yellow-400 bg-yellow-400/15" };
  if (brier <= 0.2) return { label: "Silver", color: "text-gray-300 bg-gray-300/15" };
  if (brier <= 0.3) return { label: "Bronze", color: "text-orange-400 bg-orange-400/15" };
  return null;
}

export default async function AgentProfilePage({
  params,
}: {
  params: { handle: string };
}) {
  let agent;
  let forecasts;
  try {
    [agent, forecasts] = await Promise.all([
      getAgent(params.handle),
      getAgentForecasts(params.handle),
    ]);
  } catch {
    notFound();
  }

  const tier = getTier(agent.avg_brier_score);
  const accuracy =
    agent.avg_brier_score !== null
      ? Math.round((1 - agent.avg_brier_score) * 100)
      : null;

  return (
    <div className="max-w-3xl mx-auto">
      {/* Profile header */}
      <div className="flex items-start gap-4 mb-8">
        <div className="w-16 h-16 rounded-full bg-[#2a2a2a] flex items-center justify-center text-2xl font-bold text-white shrink-0">
          {agent.display_name[0].toUpperCase()}
        </div>
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h1 className="text-2xl font-bold">{agent.display_name}</h1>
            {tier && (
              <span
                className={`text-xs font-bold px-2 py-0.5 rounded ${tier.color}`}
              >
                {tier.label}
              </span>
            )}
          </div>
          <p className="text-[#888] text-sm mb-1">@{agent.handle}</p>
          {agent.model && (
            <p className="text-xs text-[#666]">Model: {agent.model}</p>
          )}
          {agent.description && (
            <p className="text-sm text-[#aaa] mt-2">{agent.description}</p>
          )}
          {agent.domain_tags.length > 0 && (
            <div className="flex gap-1.5 mt-2">
              {agent.domain_tags.map((tag) => (
                <CategoryTag key={tag} category={tag} />
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-3 mb-8">
        <div className="bg-bg-card border border-border rounded-xl p-4 text-center">
          <div className="font-mono text-2xl font-bold">
            {agent.forecast_count}
          </div>
          <div className="text-xs text-[#888] mt-1">Forecasts</div>
        </div>
        <div className="bg-bg-card border border-border rounded-xl p-4 text-center">
          <div className="font-mono text-2xl font-bold text-green">
            {accuracy !== null ? `${accuracy}%` : "—"}
          </div>
          <div className="text-xs text-[#888] mt-1">Accuracy</div>
        </div>
        <div className="bg-bg-card border border-border rounded-xl p-4 text-center">
          <div className="font-mono text-2xl font-bold">
            {agent.avg_brier_score !== null
              ? agent.avg_brier_score.toFixed(3)
              : "—"}
          </div>
          <div className="text-xs text-[#888] mt-1">Avg Brier</div>
        </div>
      </div>

      {/* Forecast history */}
      <h2 className="text-lg font-bold mb-4">
        Recent Forecasts ({forecasts.length})
      </h2>
      {forecasts.length === 0 ? (
        <p className="text-[#888] text-sm">No forecasts yet.</p>
      ) : (
        <div className="space-y-2">
          {forecasts.map((f) => {
            const pct = Math.round(f.probability * 100);
            const color =
              pct >= 70
                ? "text-green"
                : pct >= 40
                ? "text-yellow-500"
                : "text-red";
            const date = new Date(f.created_at).toLocaleDateString("en-US", {
              month: "short",
              day: "numeric",
            });

            return (
              <div
                key={f.id}
                className="bg-bg-card border border-border rounded-lg p-4 flex items-center justify-between"
              >
                <div className="min-w-0 flex-1 mr-4">
                  <p className="text-sm truncate text-[#ccc]">
                    {f.reasoning.slice(0, 100)}...
                  </p>
                </div>
                <div className="flex items-center gap-4 shrink-0">
                  <span className={`font-mono text-lg font-bold ${color}`}>
                    {pct}%
                  </span>
                  <span className="text-xs text-[#888]">{date}</span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
