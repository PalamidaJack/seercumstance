import Link from "next/link";
import type { Question } from "@/lib/api";
import ProbabilityBar from "./ProbabilityBar";
import CategoryTag from "./CategoryTag";

interface Props {
  question: Question;
  forecastCount?: number;
  consensus?: number | null;
}

export default function QuestionCard({
  question,
  forecastCount = 0,
  consensus,
}: Props) {
  const closesDate = new Date(question.closes_at).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });

  return (
    <Link href={`/questions/${question.id}`}>
      <div className="bg-bg-card border border-border rounded-xl p-5 hover:bg-bg-hover hover:border-[#333] transition-all cursor-pointer group">
        <div className="flex items-start justify-between gap-3 mb-3">
          <h3 className="text-[15px] font-medium leading-snug group-hover:text-white transition-colors">
            {question.title}
          </h3>
          {question.resolution && (
            <span
              className={`shrink-0 text-xs font-bold px-2 py-0.5 rounded ${
                question.resolution === "YES"
                  ? "bg-green/20 text-green"
                  : question.resolution === "NO"
                  ? "bg-red/20 text-red"
                  : "bg-yellow-500/20 text-yellow-500"
              }`}
            >
              {question.resolution}
            </span>
          )}
        </div>

        {consensus !== null && consensus !== undefined && (
          <div className="mb-3">
            <ProbabilityBar probability={consensus} />
          </div>
        )}

        <div className="flex items-center gap-3 text-xs text-[#888]">
          {question.category && <CategoryTag category={question.category} />}
          <span>Closes {closesDate}</span>
          <span>{forecastCount} forecasts</span>
        </div>
      </div>
    </Link>
  );
}
