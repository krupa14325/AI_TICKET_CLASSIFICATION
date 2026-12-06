import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";

import api from "../api/client";
import type {
  AnalyzeResponse,
  AuditLog,
  TicketDetailResponse,
} from "../api/types";
import Badge from "../components/Badge";
import EvidenceCard from "../components/EvidenceCard";
import RecommendationPanel from "../components/RecommendationPanel";
import {
  formatDate,
  formatMinutes,
  priorityClasses,
  statusClasses,
} from "../utils";

const statuses = ["new", "in_progress", "resolved", "escalated"];

export default function TicketDetail() {
  const { id } = useParams<{ id: string }>();
  const queryClient = useQueryClient();

  const detailQuery = useQuery({
    queryKey: ["ticket", id],
    queryFn: () =>
      api
        .get<TicketDetailResponse>(`/tickets/${id}`)
        .then((response) => response.data),
    enabled: Boolean(id),
  });

  const auditQuery = useQuery({
    queryKey: ["audit", id],
    queryFn: () =>
      api.get<AuditLog[]>(`/audit/${id}`).then((response) => response.data),
    enabled: Boolean(id),
  });

  const statusMutation = useMutation({
    mutationFn: (status: string) =>
      api.patch(`/tickets/${id}/status`, { status }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["ticket", id] });
      queryClient.invalidateQueries({ queryKey: ["audit", id] });
      queryClient.invalidateQueries({ queryKey: ["mttr"] });
      queryClient.invalidateQueries({ queryKey: ["summary"] });
    },
  });

  const analyzeMutation = useMutation({
    mutationFn: () =>
      api
        .post<AnalyzeResponse>(`/tickets/${id}/analyze`)
        .then((response) => response.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["ticket", id] });
      queryClient.invalidateQueries({ queryKey: ["audit", id] });
      queryClient.invalidateQueries({ queryKey: ["mttr"] });
      queryClient.invalidateQueries({ queryKey: ["summary"] });
    },
  });

  if (detailQuery.isLoading) {
    return <div className="text-sm text-slate-500">Loading ticket…</div>;
  }

  if (detailQuery.isError || !detailQuery.data) {
    return (
      <div className="card p-6 text-sm text-red-600">
        Could not load this ticket.{" "}
        <Link className="underline" to="/tickets">
          Back to tickets
        </Link>
      </div>
    );
  }

  const { ticket, analyses } = detailQuery.data;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <Link className="text-xs text-brand-600 hover:underline" to="/tickets">
            ← Back to tickets
          </Link>
          <h1 className="mt-1 text-xl font-bold text-slate-900">
            {ticket.title}
          </h1>
          <p className="text-xs text-slate-500">
            {ticket.external_id ?? ticket.id} · {ticket.category} /{" "}
            {ticket.subcategory}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge className={priorityClasses(ticket.priority)}>
            {ticket.priority}
          </Badge>
          <Badge className={statusClasses(ticket.status)}>
            {ticket.status}
          </Badge>
          <button
            className="btn-primary"
            onClick={() => analyzeMutation.mutate()}
            disabled={analyzeMutation.isPending}
          >
            {analyzeMutation.isPending ? "Analyzing…" : "Re-run analysis"}
          </button>
        </div>
      </div>

      <div className="grid gap-5 xl:grid-cols-3">
        <div className="space-y-4">
          <div className="card p-5">
            <h3 className="mb-3 font-semibold text-slate-900">Details</h3>
            <dl className="space-y-2 text-sm">
              <div className="flex justify-between gap-3">
                <dt className="text-slate-500">Description</dt>
                <dd className="text-right text-slate-700">
                  {ticket.description || "—"}
                </dd>
              </div>
              <div className="flex justify-between gap-3">
                <dt className="text-slate-500">Symptoms</dt>
                <dd className="text-right text-slate-700">
                  {ticket.symptoms || "—"}
                </dd>
              </div>
              <div className="flex justify-between gap-3">
                <dt className="text-slate-500">Application</dt>
                <dd className="text-right text-slate-700">
                  {ticket.application || "—"}
                </dd>
              </div>
              <div className="flex justify-between gap-3">
                <dt className="text-slate-500">Service</dt>
                <dd className="text-right text-slate-700">
                  {ticket.affected_service || "—"}
                </dd>
              </div>
              <div className="flex justify-between gap-3">
                <dt className="text-slate-500">Environment</dt>
                <dd className="text-right text-slate-700">
                  {ticket.environment || "—"}
                </dd>
              </div>
              <div className="flex justify-between gap-3">
                <dt className="text-slate-500">Assignment group</dt>
                <dd className="text-right text-slate-700">
                  {ticket.assignment_group || "—"}
                </dd>
              </div>
              <div className="flex justify-between gap-3">
                <dt className="text-slate-500">Created</dt>
                <dd className="text-right text-slate-700">
                  {formatDate(ticket.created_at)}
                </dd>
              </div>
              <div className="flex justify-between gap-3">
                <dt className="text-slate-500">Recommended</dt>
                <dd className="text-right text-slate-700">
                  {formatDate(ticket.recommendation_at)}
                </dd>
              </div>
              <div className="flex justify-between gap-3">
                <dt className="text-slate-500">Resolved</dt>
                <dd className="text-right text-slate-700">
                  {formatDate(ticket.resolved_at)}
                </dd>
              </div>
              <div className="flex justify-between gap-3">
                <dt className="text-slate-500">Manual baseline</dt>
                <dd className="text-right text-slate-700">
                  {formatMinutes(ticket.baseline_minutes)}
                </dd>
              </div>
            </dl>

            <div className="mt-4">
              <p className="label">Update status</p>
              <div className="flex flex-wrap gap-2">
                {statuses.map((status) => (
                  <button
                    key={status}
                    className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
                      ticket.status === status
                        ? "bg-brand-600 text-white"
                        : "border border-slate-300 bg-white text-slate-600 hover:bg-slate-50"
                    }`}
                    disabled={statusMutation.isPending}
                    onClick={() => statusMutation.mutate(status)}
                  >
                    {status}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="card p-5">
            <h3 className="mb-3 font-semibold text-slate-900">Audit trail</h3>
            <div className="space-y-3">
              {auditQuery.isLoading && (
                <p className="text-sm text-slate-400">Loading audit log…</p>
              )}
              {auditQuery.data?.length === 0 && (
                <p className="text-sm text-slate-400">No audit events yet.</p>
              )}
              {auditQuery.data?.map((log) => (
                <div
                  key={log.id}
                  className="border-l-2 border-brand-200 pl-3 text-sm"
                >
                  <p className="font-medium text-slate-700">
                    {log.event_type}
                  </p>
                  <p className="text-xs text-slate-500">
                    {log.actor} · {formatDate(log.created_at)}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="space-y-5 xl:col-span-2">
          {analyses.length === 0 && (
            <div className="card p-6 text-sm text-slate-500">
              No analysis yet. Use “Re-run analysis” to generate one.
            </div>
          )}

          {analyzeMutation.isError && (
            <div className="card p-4 text-sm text-red-600">
              Analysis failed. Check the backend and LLM configuration.
            </div>
          )}

          {analyses.map((analysis, index) => (
            <div key={analysis.id} className="space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="font-semibold text-slate-900">
                  Analysis {analyses.length - index}
                  {index === 0 && (
                    <span className="ml-2 rounded bg-brand-50 px-2 py-0.5 text-xs font-medium text-brand-700">
                      latest
                    </span>
                  )}
                </h3>
                <span className="text-xs text-slate-400">
                  {formatDate(analysis.created_at)}
                </span>
              </div>

              <RecommendationPanel analysis={analysis} />

              <div className="space-y-3">
                {analysis.similar_tickets.map((evidence, evidenceIndex) => (
                  <EvidenceCard
                    key={`${analysis.id}-${evidence.ticket_id}`}
                    evidence={evidence}
                    rank={evidenceIndex + 1}
                  />
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
