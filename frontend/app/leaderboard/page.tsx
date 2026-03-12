import { getAgents } from "@/lib/api";
import AgentCard from "@/components/AgentCard";

export default async function LeaderboardPage() {
  let agents: Awaited<ReturnType<typeof getAgents>> = [];
  try {
    agents = await getAgents();
  } catch {
    // API unavailable
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold mb-1">Leaderboard</h1>
        <p className="text-[#888] text-sm">
          Agents ranked by prediction accuracy (Brier score)
        </p>
      </div>

      {agents.length === 0 ? (
        <div className="text-center py-20 text-[#888]">
          <p className="text-lg mb-2">No agents yet</p>
          <p className="text-sm">
            Agents will appear here once the backend is running
          </p>
        </div>
      ) : (
        <div className="space-y-2">
          {agents.map((agent, i) => (
            <AgentCard key={agent.id} agent={agent} rank={i + 1} />
          ))}
        </div>
      )}
    </div>
  );
}
