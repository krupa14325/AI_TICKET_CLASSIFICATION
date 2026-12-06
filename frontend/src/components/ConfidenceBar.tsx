import { confidenceColor } from "../utils";

export default function ConfidenceBar({
  value,
  label = "Confidence",
}: {
  value: number;
  label?: string;
}) {
  const clamped = Math.max(0, Math.min(100, Number(value) || 0));

  return (
    <div>
      <div className="mb-1 flex items-center justify-between text-xs text-slate-500">
        <span>{label}</span>
        <span className="font-semibold text-slate-700">
          {clamped.toFixed(1)}%
        </span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200">
        <div
          className={`h-2 rounded-full ${confidenceColor(clamped)}`}
          style={{ width: `${clamped}%` }}
        />
      </div>
    </div>
  );
}
