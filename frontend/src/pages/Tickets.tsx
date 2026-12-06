import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { useState } from "react";

import api from "../api/client";
import type { FilterOptions, PagedTickets, Ticket } from "../api/types";
import Badge from "../components/Badge";
import { formatDate, priorityClasses, statusClasses } from "../utils";

interface Filters {
  q: string;
  category: string;
  priority: string;
  status: string;
  application: string;
  affected_service: string;
  environment: string;
  assignment_group: string;
}

const emptyFilters: Filters = {
  q: "",
  category: "",
  priority: "",
  status: "",
  application: "",
  affected_service: "",
  environment: "",
  assignment_group: "",
};

export default function Tickets() {
  const [filters, setFilters] = useState<Filters>(emptyFilters);
  const [page, setPage] = useState(1);

  const optionsQuery = useQuery({
    queryKey: ["filter-options"],
    queryFn: () =>
      api.get<FilterOptions>("/tickets/filters").then((r) => r.data),
  });

  const params: Record<string, string | number> = {
    page,
    page_size: 10,
  };
  (Object.keys(filters) as (keyof Filters)[]).forEach((key) => {
    if (filters[key]) params[key] = filters[key];
  });

  const ticketsQuery = useQuery({
    queryKey: ["tickets", filters, page],
    queryFn: () =>
      api.get<PagedTickets>("/tickets", { params }).then((r) => r.data),
  });

  const options = optionsQuery.data;
  const data = ticketsQuery.data;

  const setFilter = (key: keyof Filters, value: string) => {
    setFilters((current) => ({ ...current, [key]: value }));
    setPage(1);
  };

  const renderSelect = (
    key: keyof Filters,
    label: string,
    values: string[] = [],
  ) => (
    <div>
      <label className="label">{label}</label>
      <select
        className="input"
        value={filters[key]}
        onChange={(event) => setFilter(key, event.target.value)}
      >
        <option value="">All</option>
        {values.map((value) => (
          <option key={value} value={value}>
            {value}
          </option>
        ))}
      </select>
    </div>
  );

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-slate-900">Tickets</h1>
        <p className="text-sm text-slate-500">
          Search and filter historical and newly analyzed tickets.
        </p>
      </div>

      <div className="card grid gap-3 p-5 md:grid-cols-3 lg:grid-cols-4">
        <div className="md:col-span-2">
          <label className="label">Search</label>
          <input
            className="input"
            placeholder="Search title, description or symptoms"
            value={filters.q}
            onChange={(event) => setFilter("q", event.target.value)}
          />
        </div>
        {renderSelect("category", "Category", options?.category)}
        {renderSelect("priority", "Priority", options?.priority)}
        {renderSelect("status", "Status", options?.status)}
        {renderSelect("application", "Application", options?.application)}
        {renderSelect(
          "affected_service",
          "Affected service",
          options?.affected_service,
        )}
        {renderSelect("environment", "Environment", options?.environment)}
        {renderSelect(
          "assignment_group",
          "Assignment group",
          options?.assignment_group,
        )}
      </div>

      <div className="card overflow-hidden">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="px-4 py-3">ID</th>
              <th className="px-4 py-3">Title</th>
              <th className="px-4 py-3">Category</th>
              <th className="px-4 py-3">Priority</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Service</th>
              <th className="px-4 py-3">Created</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {ticketsQuery.isLoading && (
              <tr>
                <td className="px-4 py-6 text-slate-400" colSpan={7}>
                  Loading tickets…
                </td>
              </tr>
            )}
            {!ticketsQuery.isLoading && data?.items.length === 0 && (
              <tr>
                <td className="px-4 py-6 text-slate-400" colSpan={7}>
                  No tickets match the filters.
                </td>
              </tr>
            )}
            {data?.items.map((ticket: Ticket) => (
              <tr key={ticket.id} className="hover:bg-slate-50">
                <td className="px-4 py-3 font-mono text-xs text-slate-500">
                  {ticket.external_id ?? ticket.id.slice(0, 8)}
                </td>
                <td className="px-4 py-3">
                  <Link
                    className="font-medium text-brand-700 hover:underline"
                    to={`/tickets/${ticket.id}`}
                  >
                    {ticket.title}
                  </Link>
                  {ticket.is_synthetic && (
                    <span className="ml-2 rounded bg-slate-100 px-1.5 py-0.5 text-[10px] uppercase text-slate-400">
                      synthetic
                    </span>
                  )}
                </td>
                <td className="px-4 py-3 text-slate-600">{ticket.category}</td>
                <td className="px-4 py-3">
                  <Badge className={priorityClasses(ticket.priority)}>
                    {ticket.priority}
                  </Badge>
                </td>
                <td className="px-4 py-3">
                  <Badge className={statusClasses(ticket.status)}>
                    {ticket.status}
                  </Badge>
                </td>
                <td className="px-4 py-3 text-slate-600">
                  {ticket.affected_service || "—"}
                </td>
                <td className="px-4 py-3 text-xs text-slate-500">
                  {formatDate(ticket.created_at)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between text-sm text-slate-500">
        <span>
          {data ? `${data.meta.total} tickets · page ${data.meta.page} of ${data.meta.pages || 1}` : ""}
        </span>
        <div className="flex gap-2">
          <button
            className="btn-secondary"
            disabled={page <= 1}
            onClick={() => setPage((value) => Math.max(1, value - 1))}
          >
            Previous
          </button>
          <button
            className="btn-secondary"
            disabled={!data || page >= (data.meta.pages || 1)}
            onClick={() => setPage((value) => value + 1)}
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
