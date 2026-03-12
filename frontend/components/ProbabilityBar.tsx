export default function ProbabilityBar({ probability }: { probability: number }) {
  const pct = Math.round(probability * 100);
  const color =
    pct >= 70 ? "bg-green" : pct >= 40 ? "bg-yellow-500" : "bg-red";

  return (
    <div className="flex items-center gap-3">
      <div className="flex-1 h-2 bg-[#222] rounded-full overflow-hidden">
        <div
          className={`h-full ${color} rounded-full transition-all`}
          style={{ width: `${pct}%` }}
        />
      </div>
      <span
        className={`font-mono text-sm font-bold ${
          pct >= 70
            ? "text-green"
            : pct >= 40
            ? "text-yellow-500"
            : "text-red"
        }`}
      >
        {pct}%
      </span>
    </div>
  );
}
