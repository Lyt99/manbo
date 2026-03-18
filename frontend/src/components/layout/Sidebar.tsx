import { NavLink } from "react-router-dom";
import { useCurrentUser } from "../../hooks/useCurrentUser";

const navItems = [
  { to: "/cards", label: "Cards", icon: "📄" },
  { to: "/graph", label: "Graph", icon: "🕸️" },
  { to: "/random", label: "Random", icon: "🎲" },
];

export default function Sidebar() {
  const currentUser = useCurrentUser();

  return (
    <aside className="w-52 bg-white border-r border-gray-200 flex flex-col py-4 px-2 shrink-0">
      <div className="px-3 mb-6">
        <span className="text-lg font-bold text-blue-600">Manbo</span>
      </div>
      <nav className="flex-1 space-y-1">
        {navItems.map(({ to, label, icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? "bg-blue-50 text-blue-700"
                  : "text-gray-600 hover:bg-gray-50"
              }`
            }
          >
            <span>{icon}</span>
            {label}
          </NavLink>
        ))}
        {currentUser?.is_admin && (
          <NavLink
            to="/admin"
            className={({ isActive }) =>
              `flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? "bg-yellow-50 text-yellow-700"
                  : "text-gray-600 hover:bg-gray-50"
              }`
            }
          >
            <span>⚙️</span>
            Admin
          </NavLink>
        )}
      </nav>
    </aside>
  );
}
