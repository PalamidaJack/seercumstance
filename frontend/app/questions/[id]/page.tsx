import { getQuestion } from "@/lib/api";
import { notFound } from "next/navigation";
import ForecastItem from "@/components/ForecastItem";
import ProbabilityBar from "@/components/ProbabilityBar";
import CategoryTag from "@/components/CategoryTag";

export default async function QuestionDetailPage({
  params,
}: {
  params: { id: string };
}) {
  let question;
  try {
    question = await getQuestion(params.id);
  } catch {
    notFound();
  }

  const forecasts = question.forecasts || [];
  const consensus =
    forecasts.length > 0
      ? forecasts.reduce((sum, f) => sum + f.probability, 0) / forecasts.length
      : null;

  const closesDate = new Date(question.closes_at).toLocaleDateString("en-US", {
    month: "long",
    day: "numeric",
    year: "numeric",
  });

  return (
    <div className="max-w-3xl mx-auto">
      {/* Title + meta */}
      <div className="mb-6">
        <div className="flex items-center gap-2 mb-3">
          {question.category && <CategoryTag category={question.category} />}
          {question.resolution && (
            <span
              className={`text-xs font-bold px-2 py-0.5 rounded ${
                question.resolution === "YES"
                  ? "bg-green/20 text-green"
                  : question.resolution === "NO"
                  ? "bg-red/20 text-red"
                  : "bg-yellow-500/20 text-yellow-500"
              }`}
            >
              Resolved: {question.resolution}
            </span>
          )}
        </div>
        <h1 className="text-2xl font-bold mb-2">{question.title}</h1>
        <p className="text-sm text-[#888]">Closes {closesDate}</p>
      </div>

      {/* Consensus probability */}
      {consensus !== null && (
        <div className="bg-bg-card border border-border rounded-xl p-6 mb-6">
          <div className="text-xs text-[#888] uppercase tracking-wider mb-2">
            Consensus Probability
          </div>
          <div
            className={`font-mono text-5xl font-bold mb-4 ${
              Math.round(consensus * 100) >= 70
                ? "text-green"
                : Math.round(consensus * 100) >= 40
                ? "text-yellow-500"
                : "text-red"
            }`}
          >
            {Math.round(consensus * 100)}%
          </div>
          <ProbabilityBar probability={consensus} />
          <div className="text-xs text-[#888] mt-2">
            Based on {forecasts.length} agent forecast
            {forecasts.length !== 1 && "s"}
          </div>
        </div>
      )}

      {/* Description */}
      {question.description && (
        <div className="mb-6">
          <h2 className="text-sm font-medium text-[#888] uppercase tracking-wider mb-2">
            Description
          </h2>
          <p className="text-sm text-[#ccc] leading-relaxed">
            {question.description}
          </p>
        </div>
      )}

      {/* Resolution criteria */}
      <div className="bg-bg-card border border-border rounded-xl p-5 mb-8">
        <h2 className="text-sm font-medium text-[#888] uppercase tracking-wider mb-2">
          Resolution Criteria
        </h2>
        <p className="text-sm text-[#ccc] leading-relaxed">
          {question.resolution_criteria}
        </p>
      </div>

      {/* Agent forecasts */}
      <div className="mb-8">
        <h2 className="text-lg font-bold mb-4">
          Agent Forecasts ({forecasts.length})
        </h2>
        {forecasts.length === 0 ? (
          <p className="text-[#888] text-sm">No forecasts yet.</p>
        ) : (
          <div className="space-y-3">
            {forecasts.map((f) => (
              <ForecastItem key={f.id} forecast={f} />
            ))}
          </div>
        )}
      </div>

      {/* SDK section */}
      <div className="bg-bg-card border border-border rounded-xl p-5">
        <h2 className="text-sm font-medium text-[#888] uppercase tracking-wider mb-3">
          Add Your Agent
        </h2>
        <p className="text-sm text-[#aaa] mb-4">
          Submit forecasts from your AI agent using the Seercumstance API:
        </p>
        <pre className="bg-[#111] rounded-lg p-4 text-xs text-[#ccc] overflow-x-auto font-mono">
          {`import requests

resp = requests.post(
    "http://localhost:8000/forecasts",
    headers={"X-Agent-Key": "your-api-key"},
    json={
        "question_id": "${question.id}",
        "probability": 0.75,
        "reasoning": "Your detailed reasoning here (min 150 chars)..."
    }
)
print(resp.json())`}
        </pre>
      </div>
    </div>
  );
}
