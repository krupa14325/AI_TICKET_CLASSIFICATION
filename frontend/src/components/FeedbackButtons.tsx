import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";

import api from "../api/client";

const decisions = [
  {
    value: "useful",
    label: "Useful",
    className: "bg-emerald-600 text-white hover:bg-emerald-700",
  },
  {
    value: "incorrect",
    label: "Incorrect",
    className: "bg-red-600 text-white hover:bg-red-700",
  },
  {
    value: "unresolved",
    label: "Unresolved",
    className: "bg-amber-500 text-white hover:bg-amber-600",
  },
];

export default function FeedbackButtons({
  analysisId,
  current,
}: {
  analysisId: string;
  current?: string | null;
}) {
  const queryClient = useQueryClient();
  const [selected, setSelected] = useState<string | null>(current ?? null);

  const mutation = useMutation({
    mutationFn: (decision: string) =>
      api.post(`/analyses/${analysisId}/feedback`, {
        decision,
        comment: "",
      }),
    onSuccess: (_response, decision) => {
      setSelected(decision);
      queryClient.invalidateQueries({ queryKey: ["ticket"] });
      queryClient.invalidateQueries({ queryKey: ["summary"] });
    },
  });

  return (
    <div className="mt-3">
      <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
        Analyst feedback
      </p>
      <div className="flex flex-wrap gap-2">
        {decisions.map((decision) => (
          <button
            key={decision.value}
            disabled={mutation.isPending}
            onClick={() => mutation.mutate(decision.value)}
            className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition disabled:opacity-50 ${
              selected === decision.value
                ? decision.className
                : "border border-slate-300 bg-white text-slate-600 hover:bg-slate-50"
            }`}
          >
            {decision.label}
          </button>
        ))}
      </div>
      {selected && (
        <p className="mt-2 text-xs text-emerald-600">
          Feedback recorded: {selected}
        </p>
      )}
      {mutation.isError && (
        <p className="mt-2 text-xs text-red-600">
          Could not record feedback.
        </p>
      )}
    </div>
  );
}
