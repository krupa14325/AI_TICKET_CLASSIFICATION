import type { Analysis } from "../api/types";
import Badge from "./Badge";
import ConfidenceBar from "./ConfidenceBar";
import FeedbackButtons from "./FeedbackButtons";

export default function RecommendationPanel({
  analysis,
  showFeedback = true,
}: {
  analysis: Analysis;
  showFeedback?: boolean;
}) {
  return (
    <div className="card p-5">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h3 className="font-semibold text-slate-900">
          Recommended Resolution
        </h3>
        <Badge
          className={
            analysis.answer_source === "llm"
              ? "bg-violet-100 text-violet-700 border-violet-200"
              : "bg-slate-100 text-slate-600 border-slate-200"
          }
        >
          {analysis.answer_source === "llm"
            ? `LLM · ${analysis.model_name || "Gemini"}`
            : "Rule-based fallback"}
        </Badge>
      </div>

      {analysis.needs_escalation && (
        <div className="mb-3 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          <strong>Escalation recommended.</strong> Evidence is weak or
          insufficient; route this ticket to a human reviewer.
        </div>
      )}
      {analysis.low_confidence && !analysis.needs_escalation && (
        <div className="mb-3 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-700">
          <strong>Low confidence.</strong> Verify the recommendation before
          applying it.
        </div>
      )}

      <p className="text-sm leading-relaxed text-slate-700">
        {analysis.recommendation}
      </p>

      <div className="mt-4">
        <ConfidenceBar
          value={analysis.recommendation_confidence}
          label="Recommendation confidence"
        />
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-3 text-xs text-slate-500">
        <span>Latency: {Math.round(analysis.latency_ms)} ms</span>
        <a
          className="text-brand-600 hover:underline"
          href={`/api/analyses/${analysis.id}/export?format=json`}
          target="_blank"
          rel="noreferrer"
        >
          Export JSON
        </a>
        <a
          className="text-brand-600 hover:underline"
          href={`/api/analyses/${analysis.id}/export?format=csv`}
        >
          Export CSV
        </a>
      </div>

      {showFeedback && (
        <FeedbackButtons
          analysisId={analysis.id}
          current={analysis.reviewer_decision}
        />
      )}
    </div>
  );
}
