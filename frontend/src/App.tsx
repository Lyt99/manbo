import { BrowserRouter, Route, Routes, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import LoginPage from "./components/auth/LoginPage";
import AdminSetupPage from "./components/auth/AdminSetupPage";
import CardList from "./components/cards/CardList";
import CardDetail from "./components/cards/CardDetail";
import CardEditor from "./components/cards/CardEditor";
import GraphView from "./components/graph/GraphView";
import RandomBrowse from "./components/cards/RandomBrowse";
import AdminPanel from "./components/users/AdminPanel";
import Sidebar from "./components/layout/Sidebar";
import Header from "./components/layout/Header";

function AppShell() {
  const { currentUser, setupRequired, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <p className="text-gray-400">Loading…</p>
      </div>
    );
  }

  if (setupRequired) {
    return (
      <Routes>
        <Route path="/setup" element={<AdminSetupPage />} />
        <Route path="*" element={<Navigate to="/setup" replace />} />
      </Routes>
    );
  }

  if (!currentUser) {
    return (
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    );
  }

  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      <div className="flex flex-col flex-1 overflow-hidden">
        <Header />
        <main className="flex-1 overflow-auto p-6">
          <Routes>
            <Route path="/" element={<Navigate to="/cards" replace />} />
            <Route path="/cards" element={<CardList />} />
            <Route path="/cards/new" element={<CardEditor />} />
            <Route path="/cards/:id" element={<CardDetail />} />
            <Route path="/cards/:id/edit" element={<CardEditor />} />
            <Route path="/graph" element={<GraphView />} />
            <Route path="/random" element={<RandomBrowse />} />
            <Route path="/admin" element={<AdminPanel />} />
            <Route path="*" element={<Navigate to="/cards" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppShell />
      </AuthProvider>
    </BrowserRouter>
  );
}
