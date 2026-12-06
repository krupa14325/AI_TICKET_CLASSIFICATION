import { useState, type FormEvent } from "react";
import { useMutation } from "@tanstack/react-query";

import api from "../api/client";
import type { AnalyzeResponse, TicketCreatePayload } from "../api/types";
import ClassificationGrid from "../components/ClassificationGrid";
import EvidenceCard from "../components/EvidenceCard";
import RecommendationPanel from "../components/RecommendationPanel";

const emptyForm: TicketCreatePayload = {
  title: "",
  description: "",
  symptoms: "",
  application: "",
  affected_service: "",
  environment: "",
  assignment_group: "",
  priority: "",
};

const sampleTicket: TicketCreatePayload = {
  title: "VPN not working from home",
  description: "Cannot connect to the company VPN after logging in today.",
  symptoms:
    "VPN authentication error, tunnel does not come up, intranet unreachable",
  application: "VPN",
  affected_service: "VPN Gateway",
  environment: "Remote",
  assignment_group: "Network Team",
  priority: "",
};

export default function Analyze() {
  const [form, setForm] = useState<TicketCreatePayload>(emptyForm);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);

  const mutation = useMutation({
    mutationFn: (payload: TicketCreatePayload) =>
      api
        .post<AnalyzeResponse>("/tickets/analyze", payload)
        .then((response) => response.data),
    onSuccess: (data) => setResult(data),
  });

  const update =
    (field: keyof TicketCreatePayload) =>
    (
      event: React.ChangeEvent<
        HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement
      >,
    ) => {
      setForm((current) => ({ ...current, [field]: event.target.value }));
    };

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    if (!form.title.trim()) return;
    mutation.mutate({ ...form, title: form.title.trim() });
  };

  const reset = () => {
    setForm(emptyForm);
    setResult(null);
    mutation.reset();
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Analyze Ticket</h1>
          <p className="text-sm text-slate-500">
            Submit a ticket to classify it, find similar historical cases and
            get an evidence-backed resolution.
          </p>
        </div>
        <div className="flex gap-2">
          <button
            className="btn-secondary"
            type="button"
            onClick={() => setForm(sampleTicket)}
          >
            Load sample
          </button>
          <button className="btn-secondary" type="button" onClick={reset}>
            Reset
          </button>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-5">
        <form className="card space-y-4 p-5 xl:col-span-2" onSubmit={onSubmit}>
          <div>
            <label className="label" htmlFor="title">
              Title *
            </label>
            <input
              id="title"
              className="input"
              value={form.title}
              onChange={update("title")}
              placeholder="Short summary of the issue"
              required
            />
          </div>
          <div>
            <label className="label" htmlFor="description">
              Description
            </label>
            <textarea
              id="description"
              className="input h-24"
              value={form.description}
              onChange={update("description")}
              placeholder="What is happening?"
            />
          </div>
          <div>
            <label className="label" htmlFor="symptoms">
              Symptoms
            </label>
            <textarea
              id="symptoms"
              className="input h-20"
              value={form.symptoms}
              onChange={update("symptoms")}
              placeholder="Error messages, affected behaviour"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="label" htmlFor="application">
                Application
              </label>
              <input
                id="application"
                className="input"
                value={form.application}
                onChange={update("application")}
              />
            </div>
            <div>
              <label className="label" htmlFor="affected_service">
                Affected service
              </label>
              <input
                id="affected_service"
                className="input"
                value={form.affected_service}
                onChange={update("affected_service")}
              />
            </div>
            <div>
              <label className="label" htmlFor="environment">
                Environment
              </label>
              <select
                id="environment"
                className="input"
                value={form.environment}
                onChange={update("environment")}
              >
                <option value="">Any</option>
                <option value="Office">Office</option>
                <option value="Remote">Remote</option>
              </select>
            </div>
            <div>
              <label className="label" htmlFor="assignment_group">
                Assignment group
              </label>
              <input
                id="assignment_group"
                className="input"
                value={form.assignment_group}
                onChange={update("assignment_group")}
              />
            </div>
          </div>

          {mutation.isError && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              Failed to analyze the ticket. Check that the backend is running.
            </div>
          )}

          <button
            className="btn-primary w-full"
            type="submit"
            disabled={mutation.isPending}
          >
            {mutation.isPending ? "Analyzing…" : "Analyze ticket"}
          </button>
        </form>

        <div className="space-y-4 xl:col-span-3">
          {!result && (
            <div className="card flex h-full min-h-[300px] items-center justify-center p-8 text-center text-sm text-slate-400">
              Results will appear here after you analyze a ticket.
            </div>
          )}

          {result && (
            <>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="text-xs uppercase tracking-wide text-slate-400">
                    {result.ticket.external_id ?? "New ticket"}
                  </p>
                  <h2 className="text-lg font-semibold text-slate-900">
                    {result.ticket.title}
                  </h2>
                </div>
                {result.ticket.is_synthetic && (
                  <span className="rounded-full bg-slate-100 px-2 py-1 text-xs text-slate-500">
                    Newly created
                  </span>
                )}
              </div>

              <ClassificationGrid classification={result.analysis.classification} />

              <RecommendationPanel
                analysis={result.analysis}
                showFeedback={false}
              />

              <div>
                <h3 className="mb-2 font-semibold text-slate-900">
                  Similar historical tickets
                </h3>
                <div className="space-y-3">
                  {result.analysis.similar_tickets.length === 0 && (
                    <div className="card p-4 text-sm text-slate-500">
                      No similar tickets found. Consider escalating.
                    </div>
                  )}
                  {result.analysis.similar_tickets.map((evidence, index) => (
                    <EvidenceCard
                      key={evidence.ticket_id}
                      evidence={evidence}
                      rank={index + 1}
                    />
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
