import type { Evidence } from "../api/types";
import Badge from "./Badge";
import ConfidenceBar from "./ConfidenceBar";

export default function EvidenceCard({
  evidence,
  rank,
}: {
  evidence: Evidence;
  rank: number;
}) {
  return (
    <div className="card p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="flex items-center gap-2">
            <Badge className="bg-brand-50 text-brand-700 border-brand-200">
              #{rank}
            </Badge>
            <span className="font-mono text-xs text-slate-500">
              {evidence.external_id ?? evidence.ticket_id.slice(0, 8)}
            </span>
          </div>
          <h4 className="mt-1 font-semibold text-slate-900">
            {evidence.title}
          </h4>
        </div>
        <span className="whitespace-nowrap text-sm font-bold text-brand-700">
          {evidence.similarity.toFixed(1)}%
        </span>
      </div>

      <div className="my-3">
        <ConfidenceBar value={evidence.similarity} label="Similarity" />
      </div>

      {evidence.matched_fields?.length > 0 && (
        <div className="mb-2 flex flex-wrap gap-1">
          {evidence.matched_fields.map((field) => (
            <Badge
              key={field}
              className="bg-slate-100 text-slate-600 border-slate-200"
            >
              {field.replace("_", " ")}
            </Badge>
          ))}
        </div>
      )}

      <p className="text-sm text-slate-600">{evidence.excerpt}</p>

      {evidence.resolution && (
        <p className="mt-2 text-sm">
          <span className="font-semibold text-slate-700">Resolution: </span>
          <span className="text-slate-600">{evidence.resolution}</span>
        </p>
      )}

      <p className="mt-2 text-xs italic text-slate-500">{evidence.reason}</p>
    </div>
  );
}
