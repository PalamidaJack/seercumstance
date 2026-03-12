"use client";

import { useRouter } from "next/navigation";

export default function CategoryFilter({
  categories,
  active,
}: {
  categories: string[];
  active: string;
}) {
  const router = useRouter();

  return (
    <div className="flex gap-2 mb-6 flex-wrap">
      {categories.map((cat) => (
        <button
          key={cat}
          onClick={() =>
            router.push(cat === "All" ? "/" : `/?category=${cat}`)
          }
          className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
            active === cat
              ? "bg-white text-black"
              : "bg-[#1a1a1a] text-[#888] hover:text-white hover:bg-[#222]"
          }`}
        >
          {cat}
        </button>
      ))}
    </div>
  );
}
