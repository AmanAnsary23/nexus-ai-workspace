
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import Documents from "./pages/Documents";
import Chat from "./pages/Chat";

function AppLayout() {
  return (
    <div className="flex h-screen overflow-hidden">
      <Sidebar />

      <div className="min-w-0 flex-1 overflow-y-auto">
        <Routes>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/documents" element={<Documents />} />
          <Route path="/chat" element={<Chat />} />

          <Route
            path="/history"
            element={
              <div className="p-8">
                <h1 className="text-2xl font-semibold">
                  Conversation History
                </h1>
                <p className="mt-2 text-sm text-slate-500">
                  Conversation history will be available here.
                </p>
              </div>
            }
          />

          <Route
            path="*"
            element={<Navigate to="/dashboard" replace />}
          />
        </Routes>
      </div>
    </div>
  );
}

function App() {
  return (
    <BrowserRouter>
      <AppLayout />
    </BrowserRouter>
  );
}

export default App;
