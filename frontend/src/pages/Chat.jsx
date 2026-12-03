
import { useState, useRef, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import {
  Plus,
  MessageSquare,
  Send,
  Bot,
  User,
  FileText,
  ChevronDown,
  PanelLeftClose,
  RefreshCw,
  AlertCircle,
} from "lucide-react";

import { fetchDocuments } from "../api/documentApi";
import { sendChatMessage } from "../api/chatApi";

const initialMessages = [
  {
    id: 1,
    role: "assistant",
    content:
      "Hello! I'm Nexus AI. Ask me anything about your uploaded documents, and I'll help you find the information you need.",
    sources: [],
  },
];

function Chat() {
  const [messages, setMessages] = useState(initialMessages);

  const [input, setInput] = useState("");
  const [documents, setDocuments] = useState([]);

  const [selectedDocumentId, setSelectedDocumentId] = useState("all");
  const [showDocuments, setShowDocuments] = useState(false);

  const [conversationId, setConversationId] = useState(null);

  const [loadingDocuments, setLoadingDocuments] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  const messagesEndRef = useRef(null);

  // Fetch available documents
  useEffect(() => {
    const loadDocuments = async () => {
      try {
        setLoadingDocuments(true);

        const data = await fetchDocuments();

        setDocuments(data);
      } catch (error) {
        console.error("Failed to fetch documents:", error);
        setError("Unable to load documents. Please refresh the page.");
      } finally {
        setLoadingDocuments(false);
      }
    };

    loadDocuments();
  }, []);

  // Auto scroll to latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, sending]);

  // Selected document label
  const selectedDocument =
    selectedDocumentId === "all"
      ? "All documents"
      : documents.find(
        (document) =>
          document.document_id === selectedDocumentId
      )?.filename || "Select document";

  // Send message to backend
  const handleSend = async () => {
    const question = input.trim();

    if (!question || sending) return;

    const userMessage = {
      id: Date.now(),
      role: "user",
      content: question,
      sources: [],
    };

    setMessages((previous) => [...previous, userMessage]);

    setInput("");
    setError("");
    setSending(true);

    try {
      const response = await sendChatMessage({
        query: question,

        conversationId: conversationId,

        documentIds:
          selectedDocumentId === "all"
            ? null
            : [selectedDocumentId],

        topK: 3,
      });

      // Save conversation ID for follow-up questions
      setConversationId(response.conversation_id);

      const assistantMessage = {
        id: Date.now() + 1,
        role: "assistant",
        content: response.answer,
        sources: response.sources || [],
      };

      setMessages((previous) => [
        ...previous,
        assistantMessage,
      ]);
    } catch (error) {
      console.error("Chat request failed:", error);

      setError(
        error.message || "Unable to get an AI response."
      );
    } finally {
      setSending(false);
    }
  };

  // Start a new conversation
  const handleNewChat = () => {
    if (sending) return;

    setMessages(initialMessages);
    setConversationId(null);
    setInput("");
    setError("");
  };

  return (
    <main className="flex h-screen min-w-0 flex-1 overflow-hidden bg-[#F4F5F3]">

      {/* Conversation Sidebar */}
      <aside className="hidden w-[260px] shrink-0 flex-col border-r border-slate-200/80 bg-white/60 p-4 backdrop-blur-md md:flex">

        <div className="mb-6 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-[#263442]">
            Conversations
          </h2>

          <PanelLeftClose
            size={18}
            className="text-slate-400"
          />
        </div>

        <button
          onClick={handleNewChat}
          disabled={sending}
          className="mb-6 flex items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-3 py-2.5 text-sm font-medium text-slate-700 shadow-sm transition-all duration-200 hover:bg-slate-50 active:scale-[0.98] disabled:opacity-50"
        >
          <Plus size={17} />
          New Chat
        </button>

        <p className="mb-3 px-2 text-[10px] font-semibold tracking-[1.5px] text-slate-400">
          CURRENT SESSION
        </p>

        <div className="flex items-center gap-3 rounded-lg bg-slate-100 px-3 py-3 text-xs text-slate-600">
          <MessageSquare size={16} />

          <span className="truncate">
            {conversationId
              ? "Active conversation"
              : "New conversation"}
          </span>
        </div>
      </aside>

      {/* Main Chat Area */}
      <section className="flex min-w-0 flex-1 flex-col">

        {/* Header */}
        <header className="flex items-center justify-between border-b border-slate-200/80 bg-white/50 px-5 py-4 backdrop-blur-md sm:px-8">

          <div>
            <h1 className="text-base font-semibold text-[#263442]">
              AI Assistant
            </h1>

            <p className="mt-1 text-xs text-slate-400">
              Ask questions about your knowledge base
            </p>
          </div>

          {/* Document Selector */}
          <div className="relative">

            <button
              onClick={() => setShowDocuments((previous) => !previous)}
              className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white/80 px-3 py-2 text-xs text-slate-600 transition-colors hover:bg-slate-50"
            >
              <FileText size={15} />

              <span className="max-w-[130px] truncate sm:max-w-[180px]">
                {loadingDocuments
                  ? "Loading..."
                  : selectedDocument}
              </span>

              <ChevronDown size={14} />
            </button>

            {showDocuments && (
              <div className="absolute right-0 top-12 z-20 max-h-64 w-64 overflow-y-auto rounded-lg border border-slate-200 bg-white p-1 shadow-lg">

                <button
                  onClick={() => {
                    setSelectedDocumentId("all");
                    setShowDocuments(false);
                  }}
                  className={`w-full rounded-md px-3 py-2 text-left text-xs transition-colors hover:bg-slate-100 ${selectedDocumentId === "all"
                    ? "bg-slate-100 font-medium text-slate-800"
                    : "text-slate-600"
                    }`}
                >
                  All documents
                </button>

                {documents.map((document) => (
                  <button
                    key={document.document_id}
                    onClick={() => {
                      setSelectedDocumentId(document.document_id);
                      setShowDocuments(false);
                    }}
                    className={`w-full truncate rounded-md px-3 py-2 text-left text-xs transition-colors hover:bg-slate-100 ${selectedDocumentId === document.document_id
                      ? "bg-slate-100 font-medium text-slate-800"
                      : "text-slate-600"
                      }`}
                    title={document.filename}
                  >
                    {document.filename}
                  </button>
                ))}

                {!loadingDocuments && documents.length === 0 && (
                  <p className="px-3 py-3 text-xs text-slate-400">
                    No documents available.
                  </p>
                )}

              </div>
            )}

          </div>
        </header>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-4 py-8 sm:px-8">

          <div className="mx-auto flex max-w-3xl flex-col gap-8">

            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex gap-3 ${message.role === "user"
                  ? "flex-row-reverse"
                  : "flex-row"
                  }`}
              >

                {/* Avatar */}
                <div
                  className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl ${message.role === "assistant"
                    ? "border border-slate-200 bg-white text-slate-600"
                    : "bg-[#263442] text-white"
                    }`}
                >
                  {message.role === "assistant" ? (
                    <Bot size={19} />
                  ) : (
                    <User size={18} />
                  )}
                </div>

                {/* Message Content */}
                <div className="max-w-[85%]">

                  <div
                    className={`rounded-xl px-4 py-3 text-sm leading-7 ${message.role === "assistant"
                      ? "border border-white/80 bg-white/75 text-slate-700 shadow-sm backdrop-blur-md"
                      : "bg-[#263442] text-white"
                      }`}
                  >
                    <ReactMarkdown
                      remarkPlugins={[remarkGfm]}
                      components={{
                        h1: ({ children }) => (
                          <h1 className="mb-3 mt-4 text-xl font-semibold text-slate-800">
                            {children}
                          </h1>
                        ),
                        h2: ({ children }) => (
                          <h2 className="mb-2 mt-4 text-lg font-semibold text-slate-800">
                            {children}
                          </h2>
                        ),
                        h3: ({ children }) => (
                          <h3 className="mb-2 mt-3 text-base font-semibold text-slate-800">
                            {children}
                          </h3>
                        ),
                        p: ({ children }) => (
                          <p className="mb-3 last:mb-0">{children}</p>
                        ),
                        ul: ({ children }) => (
                          <ul className="mb-3 ml-5 list-disc space-y-1">
                            {children}
                          </ul>
                        ),
                        ol: ({ children }) => (
                          <ol className="mb-3 ml-5 list-decimal space-y-1">
                            {children}
                          </ol>
                        ),
                        li: ({ children }) => <li>{children}</li>,
                        strong: ({ children }) => (
                          <strong className="font-semibold text-slate-800">
                            {children}
                          </strong>
                        ),
                        blockquote: ({ children }) => (
                          <blockquote className="my-3 border-l-2 border-slate-300 pl-4 text-slate-500">
                            {children}
                          </blockquote>
                        ),

                        // Inline and block code formatting
                        pre: ({ children }) => (
                          <pre className="my-3 overflow-x-auto rounded-lg bg-slate-900 p-4 text-sm leading-6 text-slate-100">
                            {children}
                          </pre>
                        ),
                        code: ({ children, className }) => (
                          <code className={`${className || ""} font-mono text-[13px]`}>
                            {children}
                          </code>
                        ),
                      }}
                    >
                      {message.content}
                    </ReactMarkdown>
                  </div>

                  {/* Sources */}
                  {message.role === "assistant" &&
                    message.sources?.length > 0 && (
                      <div className="mt-3 rounded-lg border border-slate-200 bg-white/70 p-3">

                        <p className="mb-2 flex items-center gap-2 text-xs font-semibold text-slate-600">
                          <FileText size={14} />
                          Sources
                        </p>

                        <div className="flex flex-col gap-2">

                          {message.sources.map((source, index) => (
                            <div
                              key={`${source.chunk_id}-${index}`}
                              className="flex items-center justify-between gap-3 text-xs"
                            >
                              <span className="truncate text-slate-600">
                                {source.filename}
                              </span>

                              <span className="shrink-0 rounded-md bg-slate-100 px-2 py-1 text-slate-500">
                                Page {source.page}
                              </span>
                            </div>
                          ))}

                        </div>
                      </div>
                    )}

                </div>
              </div>
            ))}

            {/* Loading Indicator */}
            {sending && (
              <div className="flex gap-3">

                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-600">
                  <Bot size={19} />
                </div>

                <div className="flex items-center gap-2 rounded-xl border border-white/80 bg-white/75 px-4 py-3 text-sm text-slate-500 shadow-sm">
                  <RefreshCw
                    size={15}
                    className="animate-spin"
                  />

                  Nexus AI is thinking...
                </div>

              </div>
            )}

            <div ref={messagesEndRef} />

          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="mx-auto mb-2 flex w-full max-w-3xl items-center gap-2 px-4 text-sm text-red-500">
            <AlertCircle size={16} />
            {error}
          </div>
        )}

        {/* Message Input */}
        <div className="border-t border-slate-200/80 bg-white/50 px-4 py-5 backdrop-blur-md sm:px-8">

          <div className="mx-auto max-w-3xl">

            <div className="flex items-end gap-3 rounded-xl border border-slate-200 bg-white p-3 shadow-sm transition-all duration-200 focus-within:border-slate-400 focus-within:shadow-md">

              <textarea
                rows={1}
                value={input}
                disabled={sending}
                onChange={(event) => setInput(event.target.value)}
                onKeyDown={(event) => {
                  if (
                    event.key === "Enter" &&
                    !event.shiftKey
                  ) {
                    event.preventDefault();
                    handleSend();
                  }
                }}
                placeholder="Ask something about your documents..."
                className="max-h-32 min-h-10 flex-1 resize-none bg-transparent py-2 text-sm text-slate-700 outline-none placeholder:text-slate-400 disabled:opacity-50"
              />

              <button
                onClick={handleSend}
                disabled={!input.trim() || sending}
                className="rounded-lg bg-[#263442] p-2.5 text-white transition-all duration-200 hover:bg-[#354858] active:scale-90 disabled:cursor-not-allowed disabled:opacity-40"
                title="Send message"
              >
                {sending ? (
                  <RefreshCw
                    size={17}
                    className="animate-spin"
                  />
                ) : (
                  <Send size={17} />
                )}
              </button>

            </div>

            <p className="mt-3 text-center text-[11px] text-slate-400">
              Nexus AI can make mistakes. Verify important information.
            </p>

          </div>
        </div>

      </section>
    </main>
  );
}

export default Chat;
