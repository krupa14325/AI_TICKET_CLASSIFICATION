import type { Classification } from "../api/types";
import { priorityClasses } from "../utils";
import Badge from "./Badge";
import ConfidenceBar from "./ConfidenceBar";

export default function ClassificationGrid({
  classification,
}: {
  classification: Classification;
}) {
  return (
    <div className="card p-5">
      <div className="mb-4 flex items-center justify-between">
        <h3 className="font-semibold text-slate-900">Classification</h3>
        <Badge className={priorityClasses(classification.priority)}>
          {classification.priority} priority
        </Badge>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <p className="label">Category</p>
          <p className="font-medium text-slate-800">
            {classification.category}
          </p>
        </div>
        <div>
          <p className="label">Subcategory</p>
          <p className="font-medium text-slate-800">
            {classification.subcategory}
          </p>
        </div>
        <div>
          <p className="label">Priority</p>
          <p className="font-medium text-slate-800">
            {classification.priority}
          </p>
        </div>
        <div>
          <p className="label">Intent</p>
          <p className="font-medium text-slate-800">
            {classification.intent}
          </p>
        </div>
      </div>

      <div className="mt-4">
        <ConfidenceBar
          value={classification.confidence}
          label="Classification confidence"
        />
      </div>

      {classification.rationale && (
        <p className="mt-3 text-xs text-slate-500">
          {classification.rationale}
        </p>
      )}
    </div>
  );
}
