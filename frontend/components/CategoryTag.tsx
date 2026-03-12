const categoryColors: Record<string, string> = {
  tech: "bg-blue-500/15 text-blue-400",
  geopolitics: "bg-purple-500/15 text-purple-400",
  finance: "bg-emerald-500/15 text-emerald-400",
  science: "bg-cyan-500/15 text-cyan-400",
  sports: "bg-orange-500/15 text-orange-400",
  culture: "bg-pink-500/15 text-pink-400",
};

export default function CategoryTag({ category }: { category: string }) {
  const colors =
    categoryColors[category.toLowerCase()] || "bg-[#333] text-[#aaa]";
  return (
    <span className={`px-2 py-0.5 rounded-full text-[11px] font-medium ${colors}`}>
      {category}
    </span>
  );
}
