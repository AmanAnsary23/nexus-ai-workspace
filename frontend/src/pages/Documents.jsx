import { useCallback, useEffect, useRef, useState } from "react";
import { Trash2 } from "lucide-react";
import {
  FileText,
  Search,
  Database,
  CheckCircle2,
  RefreshCw,
  Upload,
  FilePlus2,
  X,
} from "lucide-react";

import {
  fetchDocuments,
  uploadDocument,
  deleteDocument
} from "../api/documentApi";

function Documents() {
  const [documents, setDocuments] = useState([]);
  const [searchQuery, setSearchQuery] = useState("");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState("");
  const [uploadSuccess, setUploadSuccess] = useState("");

  const fileInputRef = useRef(null);

  // Fetch documents from backend
  const loadDocuments = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const data = await fetchDocuments();
      setDocuments(data);
    } catch (error) {
      setError(error.message || "Unable to load documents.");
    } finally {
      setLoading(false);
    }
  }, []);

  // Load documents when component mounts
  useEffect(() => {
    loadDocuments();
  }, [loadDocuments]);

  // Search documents
  const filteredDocuments = documents.filter((document) =>
    document.filename
      .toLowerCase()
      .includes(searchQuery.toLowerCase())
  );

  // Calculate total chunks
  const totalChunks = documents.reduce(
    (total, document) => total + document.total_chunks,
    0
  );

  // Validate selected PDF
  const handleFileSelect = (file) => {
    if (!file) return;

    const isPdf =
      file.type === "application/pdf" ||
      file.name.toLowerCase().endsWith(".pdf");

    if (!isPdf) {
      setSelectedFile(null);
      setUploadError("Please select a PDF file.");

      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }

      return;
    }

    setUploadError("");
    setUploadSuccess("");
    setSelectedFile(file);
  };

  // Handle file input
  const handleInputChange = (event) => {
    const file = event.target.files?.[0];
    handleFileSelect(file);
  };

  // Upload document to backend
  const handleAddDocument = async () => {
    if (!selectedFile || uploading) return;

    try {
      setUploading(true);
      setUploadError("");
      setUploadSuccess("");

      const result = await uploadDocument(selectedFile);

      setUploadSuccess(
        result.message || "Document uploaded successfully."
      );

      setSelectedFile(null);

      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }

      // Refresh document list after successful upload
      await loadDocuments();

    } catch (error) {
      setUploadError(
        error.message || "Document upload failed."
      );
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (documentId) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this document?"
    );

    if (!confirmed) return;

    try {
      setError("");

      await deleteDocument(documentId);

      await loadDocuments();

    } catch (error) {
      setError(error.message || "Failed to delete document.");
    }
  };

  // Remove selected file
  const handleRemoveSelectedFile = () => {
    setSelectedFile(null);
    setUploadError("");

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  return (
    <main className="min-h-screen flex-1 overflow-y-auto bg-[#F4F5F3] p-8">

      {/* Header */}
      <header className="mb-9">
        <p className="mb-2 text-sm text-slate-500">
          Workspace / Documents
        </p>

        <h1 className="text-2xl font-semibold tracking-tight text-[#202B35]">
          Documents
        </h1>

        <p className="mt-1 text-sm text-slate-500">
          Manage your documents and knowledge sources.
        </p>
      </header>

      {/* Statistics */}
      <section className="mb-7 grid grid-cols-1 gap-4 sm:grid-cols-2">

        <div className="flex items-center gap-4 rounded-xl border border-white/80 bg-white/75 p-5 shadow-sm backdrop-blur-md">
          <div className="rounded-lg bg-slate-100 p-3 text-slate-600">
            <FileText size={22} />
          </div>

          <div>
            <p className="text-sm text-slate-500">
              Total Documents
            </p>

            <h2 className="mt-1 text-2xl font-semibold text-[#202B35]">
              {loading ? "..." : documents.length}
            </h2>
          </div>
        </div>

        <div className="flex items-center gap-4 rounded-xl border border-white/80 bg-white/75 p-5 shadow-sm backdrop-blur-md">
          <div className="rounded-lg bg-slate-100 p-3 text-slate-600">
            <Database size={22} />
          </div>

          <div>
            <p className="text-sm text-slate-500">
              Indexed Chunks
            </p>

            <h2 className="mt-1 text-2xl font-semibold text-[#202B35]">
              {loading ? "..." : totalChunks}
            </h2>
          </div>
        </div>

      </section>

      {/* Upload Section */}
      <section className="mb-8 rounded-xl border border-slate-200 bg-white/70 p-6 shadow-sm">

        <div className="mb-5">
          <h2 className="font-semibold text-[#263442]">
            Upload Document
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Add PDF documents to your knowledge base.
          </p>
        </div>

        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,application/pdf"
          onChange={handleInputChange}
          className="hidden"
        />

        {/* Drag and Drop Area */}
        <div
          onDragOver={(event) => event.preventDefault()}
          onDrop={(event) => {
            event.preventDefault();

            const file = event.dataTransfer.files?.[0];
            handleFileSelect(file);
          }}
          onClick={() => fileInputRef.current?.click()}
          className="flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-slate-50/70 px-5 py-10 text-center transition-all duration-200 hover:border-slate-500 hover:bg-slate-100/80"
        >
          <div className="mb-3 rounded-xl border border-white bg-white p-3 text-slate-600 shadow-sm">
            <Upload size={23} />
          </div>

          <p className="text-sm font-medium text-slate-700">
            Click to browse or drag and drop
          </p>

          <p className="mt-2 text-xs text-slate-400">
            PDF files only
          </p>
        </div>

        {/* Selected File */}
        {selectedFile && (
          <div className="mt-4 flex items-center justify-between gap-3 rounded-lg border border-slate-200 bg-slate-50 p-3">

            <div className="flex min-w-0 items-center gap-3">
              <FileText
                size={20}
                className="shrink-0 text-slate-500"
              />

              <p className="truncate text-sm text-slate-700">
                {selectedFile.name}
              </p>
            </div>

            <button
              onClick={handleRemoveSelectedFile}
              disabled={uploading}
              className="text-slate-400 transition-colors hover:text-red-500 disabled:opacity-40"
              aria-label="Remove selected file"
            >
              <X size={18} />
            </button>

          </div>
        )}

        {/* Upload Error */}
        {uploadError && (
          <p className="mt-3 text-sm text-red-500">
            {uploadError}
          </p>
        )}

        {/* Upload Success */}
        {uploadSuccess && (
          <p className="mt-3 text-sm text-emerald-600">
            {uploadSuccess}
          </p>
        )}

        {/* Upload Button */}
        <div className="mt-4 flex justify-end">
          <button
            onClick={handleAddDocument}
            disabled={!selectedFile || uploading}
            className="flex items-center gap-2 rounded-lg bg-[#263442] px-4 py-2.5 text-sm font-medium text-white transition-all duration-200 hover:bg-[#354858] active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-40"
          >
            {uploading ? (
              <RefreshCw size={17} className="animate-spin" />
            ) : (
              <FilePlus2 size={17} />
            )}

            {uploading ? "Uploading..." : "Add Document"}
          </button>
        </div>

      </section>


      {/* Document List */}
      <section className="rounded-xl border border-white/80 bg-white/75 p-6 shadow-sm backdrop-blur-md">

        <div className="mb-6 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">

          <div>
            <h2 className="font-semibold text-[#263442]">
              All Documents
            </h2>

            <p className="mt-1 text-xs text-slate-500">
              Your uploaded knowledge sources.
            </p>
          </div>

          {/* Search */}
          <div className="relative">
            <Search
              size={17}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />

            <input
              type="text"
              placeholder="Search documents..."
              value={searchQuery}
              onChange={(event) => setSearchQuery(event.target.value)}
              className="w-full rounded-lg border border-slate-200 bg-white py-2 pl-9 pr-3 text-sm outline-none transition-colors focus:border-slate-400 sm:w-64"
            />
          </div>

        </div>

        {/* Loading */}
        {loading && (
          <div className="flex flex-col items-center py-12">
            <RefreshCw
              size={24}
              className="animate-spin text-slate-400"
            />

            <p className="mt-3 text-sm text-slate-500">
              Loading documents...
            </p>
          </div>
        )}

        {/* Fetch Error */}
        {!loading && error && (
          <div className="py-10 text-center">

            <p className="text-sm text-red-500">
              {error}
            </p>

            <button
              onClick={loadDocuments}
              className="mt-4 rounded-lg bg-[#263442] px-4 py-2 text-sm text-white transition-colors hover:bg-[#354858]"
            >
              Try Again
            </button>

          </div>
        )}

        {/* Documents Table */}
        {!loading && !error && (
          <div className="overflow-x-auto">

            <table className="w-full min-w-[650px] text-left">

              <thead>
                <tr className="border-b border-slate-100 text-xs text-slate-400">
                  <th className="pb-4 font-medium">DOCUMENT</th>
                  <th className="pb-4 font-medium">CHUNKS</th>
                  <th className="pb-4 font-medium">STATUS</th>
                  <th className="pb-4 font-medium">DOCUMENT ID</th>
                  <th className="pb-4 text-right font-medium">ACTION</th>
                </tr>
              </thead>

              <tbody>

                {filteredDocuments.map((document) => (
                  <tr
                    key={document.document_id}
                    className="border-b border-slate-100 last:border-0 transition-colors hover:bg-slate-50/70"
                  >

                    {/* Document Name */}
                    <td className="py-4">
                      <div className="flex items-center gap-3">

                        <div className="rounded-lg bg-slate-100 p-2 text-slate-600">
                          <FileText size={19} />
                        </div>

                        <p className="text-sm font-medium text-slate-700">
                          {document.filename}
                        </p>

                      </div>
                    </td>

                    {/* Chunks */}
                    <td className="py-4 text-sm text-slate-600">
                      {document.total_chunks}
                    </td>

                    {/* Status */}
                    <td className="py-4">
                      <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-2.5 py-1 text-xs text-emerald-700">
                        <CheckCircle2 size={13} />
                        Indexed
                      </span>
                    </td>

                    {/* Document ID */}
                    <td className="py-4 text-xs text-slate-400">
                      {document.document_id}
                    </td>

                    {/* Delete Action */}
                    <td className="py-4 text-right">
                      <button
                        onClick={() => handleDelete(document.document_id)}
                        className="rounded-lg p-2 text-slate-400 transition-all duration-200 hover:bg-red-50 hover:text-red-500 active:scale-90"
                        aria-label={`Delete ${document.filename}`}
                        title="Delete document"
                      >
                        <Trash2 size={17} />
                      </button>
                    </td>

                  </tr>
                ))}

                {/* Empty State */}
                {filteredDocuments.length === 0 && (
                  <tr>
                    <td colSpan="5" className="py-10 text-center">

                      <FileText
                        size={24}
                        className="mx-auto mb-2 text-slate-300"
                      />

                      <p className="text-sm text-slate-500">
                        No documents found.
                      </p>

                    </td>
                  </tr>
                )}

              </tbody>

            </table>
          </div>
        )}

      </section>


    </main>
  );
}

export default Documents;
