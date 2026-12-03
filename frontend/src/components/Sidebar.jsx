import {
  BrainCircuit,
  LayoutDashboard,
  Files,
  MessageSquare,
} from "lucide-react";

import { NavLink } from "react-router-dom";

const navigationItems = [
  {
    name: "Dashboard",
    icon: LayoutDashboard,
    path: "/dashboard",
  },
  {
    name: "Documents",
    icon: Files,
    path: "/documents",
  },
  {
    name: "AI Chat",
    icon: MessageSquare,
    path: "/chat",
  },
];

function Sidebar() {
  return (
    <aside className="flex h-screen w-[250px] shrink-0 flex-col border-r border-white/10 bg-[#18212B] px-4 py-6 text-slate-300">

      {/* Brand */}
      <div className="mb-10 flex items-center gap-3 px-2">
        <div className="rounded-xl border border-white/10 bg-white/5 p-2 backdrop-blur-md">
          <BrainCircuit size={25} className="text-slate-100" />
        </div>

        <div>
          <h1 className="text-lg font-semibold tracking-wide text-white">
            Nexus
          </h1>

          <p className="text-[10px] tracking-[2px] text-slate-400">
            AI WORKSPACE
          </p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex flex-col gap-2">

        <p className="mb-2 px-3 text-[10px] font-semibold tracking-[2px] text-slate-500">
          WORKSPACE
        </p>

        {navigationItems.map((item) => {
          const Icon = item.icon;

          return (
            <NavLink
              key={item.name}
              to={item.path}
              className={({ isActive }) =>
                `group flex items-center gap-3 rounded-lg border px-3 py-3 text-sm transition-all duration-200 active:scale-[0.98] ${
                  isActive
                    ? "border-white/10 bg-white/10 text-white shadow-sm"
                    : "border-transparent text-slate-400 hover:border-white/5 hover:bg-white/5 hover:text-white"
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <Icon
                    size={18}
                    className={`transition-transform duration-200 ${
                      isActive
                        ? "text-slate-100"
                        : "group-hover:scale-110"
                    }`}
                  />

                  <span>{item.name}</span>

                  {isActive && (
                    <span className="ml-auto h-1.5 w-1.5 rounded-full bg-slate-200" />
                  )}
                </>
              )}
            </NavLink>
          );
        })}

      </nav>

      {/* Footer */}
      <div className="mt-auto border-t border-white/10 pt-4">

        <div className="mb-2 flex items-center gap-2">
          <span className="h-2 w-2 rounded-full bg-emerald-400" />

          <span className="text-xs text-slate-400">
            System Online
          </span>
        </div>

        <p className="text-xs text-slate-500">
          Nexus AI v1.0.0
        </p>

      </div>

    </aside>
  );
}

export default Sidebar;
