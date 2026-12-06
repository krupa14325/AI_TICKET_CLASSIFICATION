import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import api from "../api/client";
import type { Mttr, Summary } from "../api/types";
import { formatMinutes } from "../utils";

const PIE_COLORS = ["#2563eb", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"];

export default function Dashboard() {
  const mttrQuery = useQuery({
    queryKey: ["mttr"],
    queryFn: () => api.get<Mttr>("/metrics/mttr").then((r) => r.data),
  });
  const summaryQuery = useQuery({
    queryKey: ["summary"],
    queryFn: () => api.get<Summary>("/metrics/summary").then((r) => r.data),
  });

  const mttr = mttrQuery.data;
  const summary = summaryQuery.data;

  const categoryData =
    mttr?.by_category.map((item) => ({
      name: item.category,
      assistant: item.avg_mttr_minutes ?? 0,
      baseline: item.avg_baseline_minutes ?? 0,
    })) ?? [];

  const statusData = summary
    ? Object.entries(summary.status_counts).map(([name, value]) => ({
        name,
        value,
      }))
    : [];

  const stats = [
    {
      label: "Avg MTTR (assistant)",
      value: formatMinutes(mttr?.avg_mttr_minutes),
      hint: `${mttr?.resolved_tickets ?? 0} resolved tickets`,
    },
    {
      label: "Avg manual baseline",
      value: formatMinutes(mttr?.avg_baseline_minutes),
      hint: "Synthetic baseline",
    },
    {
      label: "MTTR improvement",
      value:
        mttr?.improvement_percent != null
          ? `${mttr.improvement_percent}%`
          : "—",
      hint: "Assistant vs baseline",
    },
    {
      label: "Time to recommendation",
      value: formatMinutes(mttr?.avg_time_to_recommendation_minutes),
      hint: "Created → recommended",
    },
    {
      label: "Escalation rate",
      value:
        summary?.escalation_rate_percent != null
          ? `${summary.escalation_rate_percent}%`
          : "—",
      hint: `${summary?.total_analyses ?? 0} analyses`,
    },
    {
      label: "LLM answer rate",
      value:
        summary?.llm_answer_rate_percent != null
          ? `${summary.llm_answer_rate_percent}%`
          : "—",
      hint: "Gemini-grounded answers",
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-slate-900">Dashboard</h1>
        <p className="text-sm text-slate-500">
          MTTR and assistant quality metrics over synthetic ticket data.
        </p>
      </div>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-3">
        {stats.map((stat) => (
          <div key={stat.label} className="card p-5">
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
              {stat.label}
            </p>
            <p className="mt-2 text-2xl font-bold text-slate-900">
              {stat.value}
            </p>
            <p className="mt-1 text-xs text-slate-400">{stat.hint}</p>
          </div>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <div className="card p-5 lg:col-span-2">
          <h3 className="mb-4 font-semibold text-slate-900">
            MTTR by category (minutes)
          </h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={categoryData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Bar
                  dataKey="baseline"
                  name="Manual baseline"
                  fill="#cbd5e1"
                  radius={[4, 4, 0, 0]}
                />
                <Bar
                  dataKey="assistant"
                  name="With assistant"
                  fill="#2563eb"
                  radius={[4, 4, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-5">
          <h3 className="mb-4 font-semibold text-slate-900">
            Tickets by status
          </h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={statusData}
                  dataKey="value"
                  nameKey="name"
                  outerRadius={90}
                  label
                >
                  {statusData.map((entry, index) => (
                    <Cell
                      key={entry.name}
                      fill={PIE_COLORS[index % PIE_COLORS.length]}
                    />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="card p-5">
        <h3 className="mb-3 font-semibold text-slate-900">
          Feedback distribution
        </h3>
        <div className="flex flex-wrap gap-4 text-sm">
          {Object.entries(summary?.feedback_counts ?? {}).length === 0 && (
            <span className="text-slate-400">No feedback recorded yet.</span>
          )}
          {Object.entries(summary?.feedback_counts ?? {}).map(
            ([decision, count]) => (
              <div
                key={decision}
                className="rounded-lg border border-slate-200 px-4 py-2"
              >
                <span className="font-semibold capitalize text-slate-700">
                  {decision}
                </span>
                <span className="ml-2 text-slate-500">{count}</span>
              </div>
            ),
          )}
        </div>
      </div>
    </div>
  );
}
