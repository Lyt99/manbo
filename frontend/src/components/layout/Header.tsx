import { useAuth } from "../../context/AuthContext";

export default function Header() {
  const { currentUser, logout } = useAuth();

  return (
    <header className="h-12 bg-white border-b border-gray-200 flex items-center justify-between px-6 shrink-0">
      <div />
      <div className="flex items-center gap-3">
        {currentUser && (
          <>
            <span className="text-sm text-gray-600">
              <span className="font-medium">{currentUser.display_name}</span>
              <span className="ml-1 text-gray-400">@{currentUser.username}</span>
            </span>
            <button
              onClick={logout}
              className="text-xs text-gray-400 hover:text-gray-600 transition-colors"
            >
              Sign out
            </button>
          </>
        )}
      </div>
    </header>
  );
}
