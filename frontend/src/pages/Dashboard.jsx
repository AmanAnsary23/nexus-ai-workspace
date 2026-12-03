
import { useEffect, useState } from "react";
import {
  FileText,
  Database,
  ArrowUpRight,
  RefreshCw,
} from "lucide-react";
import { fetchDocuments } from "../api/documentApi";
import { useNavigate } from "react-router-dom";

function Dashboard() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const navigate = useNavigate();

  const loadDocuments = async () => {
    try {
      setError("");
      setLoading(true);

      const data = await fetchDocuments();
      setDocuments(data);
    } catch (err) {
      setError(err.message || "Failed to load dashboard data.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDocuments();
  }, []);

  const totalDocuments = documents.length;

  const totalChunks = documents.reduce(
    (total, document) => total + (document.total_chunks || 0),
    0
  );

  const stats = [
    {
      title: "Total Documents",
      value: totalDocuments,
      description: "Documents in your workspace",
      icon: FileText,
    },
    {
      title: "Knowledge Base",
      value: totalChunks,
      description: "Indexed text chunks",
      icon: Database,
    },
  ];

  const recentDocuments = [...documents].slice(-5).reverse();

  return (
    <main className="min-h-screen flex-1 overflow-y-auto bg-[#F4F5F3] p-8">

      {/* Header */}
      <header className="mb-10 flex items-center justify-between">
        <div>
          <p className="mb-2 text-sm text-slate-500">
            Workspace / Overview
          </p>

          <h1 className="text-2xl font-semibold tracking-tight text-[#202B35]">
            Dashboard
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Manage your documents and knowledge base.
          </p>
        </div>

        <div className="rounded-xl border border-white/80 bg-white/70 px-4 py-2 shadow-sm backdrop-blur-md">
          <span className="text-sm text-slate-600">
            Nexus AI Workspace
          </span>
        </div>
      </header>

      {/* Statistics */}
      <section className="mb-10">
        <div className="mb-5">
          <h2 className="text-base font-semibold text-[#263442]">
            Workspace Overview
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            A quick look at your workspace.
          </p>
        </div>

        {error && (
          <div className="mb-5 flex items-center justify-between rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            <span>{error}</span>
            <button
              onClick={loadDocuments}
              className="flex items-center gap-2 font-medium hover:text-red-900"
            >
              <RefreshCw size={15} />
              Retry
            </button>
          </div>
        )}

        <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
          {stats.map((stat) => {
            const Icon = stat.icon;

            return (
              <div
                key={stat.title}
                className="group rounded-xl border border-white/80 bg-white/75 p-5 shadow-sm backdrop-blur-md transition-all duration-200 hover:-translate-y-1 hover:shadow-md"
              >
                <div className="mb-5 flex items-center justify-between">
                  <span className="text-sm text-slate-500">
                    {stat.title}
                  </span>

                  <div className="rounded-lg bg-slate-100 p-2 text-slate-600 transition-colors group-hover:bg-slate-200">
                    <Icon size={19} />
                  </div>
                </div>

                <h3 className="text-3xl font-semibold tracking-tight text-[#202B35]">
                  {loading ? "..." : stat.value}
                </h3>

                <p className="mt-2 text-xs text-slate-400">
                  {stat.description}
                </p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Recent Activity */}
      <section className="grid grid-cols-1 gap-5">

        {/* Recent Documents */}
        <div className="rounded-xl border border-white/80 bg-white/75 p-6 shadow-sm backdrop-blur-md">
          <div className="mb-6 flex items-center justify-between">
            <div>
              <h2 className="font-semibold text-[#263442]">
                Recent Documents
              </h2>
              <p className="mt-1 text-xs text-slate-500">
                Your recently added knowledge sources.
              </p>
            </div>

            <button
              onClick={() => navigate("/documents")}
              className="text-slate-400 transition-colors hover:text-slate-800"
              title="View all documents"
            >
              <ArrowUpRight size={19} />
            </button>
          </div>

          {loading ? (
            <p className="py-6 text-center text-sm text-slate-400">
              Loading documents...
            </p>
          ) : recentDocuments.length === 0 ? (
            <div className="py-6 text-center">
              <FileText size={24} className="mx-auto mb-2 text-slate-300" />
              <p className="text-sm text-slate-500">
                No documents uploaded yet.
              </p>
              <button
                onClick={() => navigate("/documents")}
                className="mt-3 text-sm font-medium text-slate-700 hover:text-slate-900"
              >
                Upload your first document
              </button>
            </div>
          ) : (
            <div className="space-y-3">
              {recentDocuments.map((document) => (
                <div
                  key={document.document_id}
                  className="flex items-center gap-3 rounded-lg border border-slate-100 p-4"
                >
                  <div className="rounded-lg bg-slate-100 p-3 text-slate-600">
                    <FileText size={20} />
                  </div>

                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-medium text-slate-700">
                      {document.filename}
                    </p>
                    <p className="mt-1 text-xs text-slate-400">
                      {document.total_chunks} indexed chunks
                    </p>
                  </div>

                  <span className="text-xs text-emerald-600">
                    Indexed
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>
    </main>
  );
}

export default Dashboard;
