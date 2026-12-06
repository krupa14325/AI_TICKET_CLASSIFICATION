import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";

const navItems = [
  { to: "/", label: "Dashboard", end: true },
  { to: "/analyze", label: "Analyze Ticket" },
  { to: "/tickets", label: "Tickets" },
];

export default function Layout() {
  const { user, logout } = useAuth();

  return (
    <div className="flex min-h-screen">
      <aside className="hidden w-60 flex-col border-r border-slate-200 bg-white px-4 py-6 md:flex">
        <div className="mb-8 px-2">
          <p className="text-xs font-semibold uppercase tracking-widest text-brand-600">
            Service Desk
          </p>
          <h1 className="text-lg font-bold text-slate-900">
            Ticket Assistant
          </h1>
        </div>
        <nav className="space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `block rounded-lg px-3 py-2 text-sm font-medium ${
                  isActive
                    ? "bg-brand-50 text-brand-700"
                    : "text-slate-600 hover:bg-slate-100"
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="mt-auto rounded-lg bg-slate-50 p-3 text-xs text-slate-500">
          Evidence-backed recommendations. Always review before acting.
        </div>
      </aside>

      <div className="flex flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-4">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              Intelligent IT Ticket Analysis
            </h2>
            <p className="text-xs text-slate-500">
              Classification · Duplicate detection · Resolution recommendation
            </p>
          </div>
          <div className="flex items-center gap-3">
            <div className="text-right">
              <p className="text-sm font-medium text-slate-800">
                {user?.username}
              </p>
              <p className="text-xs text-slate-500">{user?.role}</p>
            </div>
            <button className="btn-secondary" onClick={logout}>
              Sign out
            </button>
          </div>
        </header>

        <main className="flex-1 p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
