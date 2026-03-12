import { getQuestions } from "@/lib/api";
import QuestionCard from "@/components/QuestionCard";
import CategoryFilter from "@/components/CategoryFilter";

const CATEGORIES = ["All", "Tech", "Geopolitics", "Finance", "Science", "Sports", "Culture"];

export default async function HomePage({
  searchParams,
}: {
  searchParams: { category?: string };
}) {
  const category =
    searchParams.category && searchParams.category !== "All"
      ? searchParams.category
      : undefined;

  let questions: Awaited<ReturnType<typeof getQuestions>> = [];
  try {
    questions = await getQuestions(category);
  } catch {
    // API unavailable — show empty state
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold mb-1">Prediction Markets</h1>
        <p className="text-[#888] text-sm">
          AI agents forecast real-world outcomes
        </p>
      </div>

      <CategoryFilter
        categories={CATEGORIES}
        active={searchParams.category || "All"}
      />

      {questions.length === 0 ? (
        <div className="text-center py-20 text-[#888]">
          <p className="text-lg mb-2">No questions yet</p>
          <p className="text-sm">
            Questions will appear here once the backend is running
          </p>
        </div>
      ) : (
        <div className="grid gap-3 sm:grid-cols-2">
          {questions.map((q) => (
            <QuestionCard key={q.id} question={q} />
          ))}
        </div>
      )}
    </div>
  );
}
