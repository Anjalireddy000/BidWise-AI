
import React, { useEffect, useState } from "react";
import {
  LayoutDashboard,
  FileText,
  Upload,
  Brain,
  History,
  Settings,
  Menu,
  X,
  Search,
  Bell,
  Moon,
  Sun,
  ArrowUpRight,
  FileCheck,
  Clock,
  CheckCircle,
  AlertCircle,
  Sparkles,
  Download,
  RefreshCw,
  Send,
  Plus,
  LoaderCircle,
} from "lucide-react";

const API = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const navigation = [
  { name: "Dashboard", icon: LayoutDashboard, path: "dashboard" },
  { name: "Upload RFP", icon: Upload, path: "upload" },
  { name: "RFP Analysis", icon: FileCheck, path: "analysis" },
  { name: "Proposal Generator", icon: Sparkles, path: "generator" },
  { name: "Proposal History", icon: History, path: "history" },
  { name: "Memory Insights", icon: Brain, path: "memory" },
  { name: "Settings", icon: Settings, path: "settings" },
];

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API}${path}`, options);

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed: ${response.status}`);
  }

  if (response.status === 204) return null;

  return response.json();
}

function App() {
  const [activePage, setActivePage] = useState("dashboard");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [darkMode, setDarkMode] = useState(false);
  const [backendStatus, setBackendStatus] = useState("checking");

  const [rfps, setRfps] = useState([]);
  const [proposals, setProposals] = useState([]);
  const [memory, setMemory] = useState([]);

  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);

  const [selectedRfp, setSelectedRfp] = useState("");
  const [proposalTitle, setProposalTitle] = useState("");
  const [proposalResult, setProposalResult] = useState(null);

  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [search, setSearch] = useState("");

  useEffect(() => {
    document.documentElement.classList.toggle("dark", darkMode);
  }, [darkMode]);

  useEffect(() => {
    checkBackend();
    loadRfps();
    loadProposals();
    loadMemory();
  }, []);

  async function checkBackend() {
    try {
      await apiRequest("/api/v1/health");
      setBackendStatus("connected");
    } catch {
      setBackendStatus("offline");
    }
  }

  async function loadRfps() {
    try {
      const data = await apiRequest("/api/v1/rfps");
      setRfps(Array.isArray(data) ? data : data?.rfps || []);
    } catch {
      setRfps([]);
    }
  }

  async function loadProposals() {
    try {
      const data = await apiRequest("/api/v1/proposals");
      setProposals(Array.isArray(data) ? data : data?.proposals || []);
    } catch {
      setProposals([]);
    }
  }

  async function loadMemory() {
    try {
      const data = await apiRequest("/api/v1/memory/insights");
      setMemory(Array.isArray(data) ? data : data?.insights || []);
    } catch {
      setMemory([]);
    }
  }

  function showError(message) {
    setError(message);
    setNotice("");
  }

  function showNotice(message) {
    setNotice(message);
    setError("");
  }

  async function uploadRfp(event) {
    event.preventDefault();

    if (!selectedFile) {
      showError("Please select a PDF or DOCX file.");
      return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);

    setUploading(true);
    setError("");
    setNotice("");

    try {
      const data = await apiRequest("/api/v1/rfps/upload", {
        method: "POST",
        body: formData,
      });

      showNotice("RFP uploaded successfully.");
      setSelectedFile(null);

      await loadRfps();

      if (data?.id) setSelectedRfp(String(data.id));
      setActivePage("analysis");
    } catch (err) {
      showError(`Upload failed: ${err.message}`);
    } finally {
      setUploading(false);
    }
  }

  async function analyzeRfp() {
    if (!selectedRfp) {
      showError("Select an uploaded RFP first.");
      return;
    }

    setAnalyzing(true);
    setError("");
    setNotice("");

    try {
      await apiRequest(`/api/v1/rfps/${selectedRfp}/analyze`, {
        method: "POST",
      });

      showNotice("RFP analysis completed.");
      await loadRfps();
    } catch (err) {
      showError(`Analysis failed: ${err.message}`);
    } finally {
      setAnalyzing(false);
    }
  }

  async function generateProposal(event) {
    event.preventDefault();

    if (!selectedRfp) {
      showError("Select an RFP before generating a proposal.");
      return;
    }

    setGenerating(true);
    setError("");
    setNotice("");
    setProposalResult(null);

    try {
      const data = await apiRequest("/api/v1/proposals/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          rfp_id: selectedRfp,
          title: proposalTitle,
        }),
      });

      setProposalResult(data);
      showNotice("Proposal generation request completed.");
      await loadProposals();
    } catch (err) {
      showError(`Proposal generation failed: ${err.message}`);
    } finally {
      setGenerating(false);
    }
  }

  function changePage(page) {
    setActivePage(page);
    setSidebarOpen(false);
    setError("");
    setNotice("");
  }

  const filteredRfps = rfps.filter((item) =>
    JSON.stringify(item).toLowerCase().includes(search.toLowerCase())
  );

  const filteredProposals = proposals.filter((item) =>
    JSON.stringify(item).toLowerCase().includes(search.toLowerCase())
  );

  const pageTitles = {
    dashboard: ["Dashboard", "Your proposal intelligence workspace"],
    upload: ["Upload RFP", "Add a new request for proposal document"],
    analysis: ["RFP Analysis", "Understand requirements before drafting"],
    generator: ["Proposal Generator", "Create a proposal using analyzed requirements"],
    history: ["Proposal History", "Review your previous proposal records"],
    memory: ["Memory Insights", "Explore available organizational lessons"],
    settings: ["Settings", "Manage your workspace preferences"],
  };

  return (
    <div className={`min-h-screen ${darkMode ? "dark" : ""}`}>
      <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-[#0B1120] dark:text-slate-100">

        {/* Mobile overlay */}
        {sidebarOpen && (
          <div
            className="fixed inset-0 z-40 bg-black/50 lg:hidden"
            onClick={() => setSidebarOpen(false)}
          />
        )}

        {/* Sidebar */}
        <aside
          className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-slate-200 bg-white transition-transform dark:border-slate-800 dark:bg-slate-950 lg:translate-x-0 ${
            sidebarOpen ? "translate-x-0" : "-translate-x-full"
          }`}
        >
          <div className="flex h-20 items-center justify-between border-b border-slate-200 px-6 dark:border-slate-800">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-white">
                <Brain size={23} />
              </div>
              <div>
                <h1 className="text-lg font-extrabold tracking-tight">
                  BidWise <span className="text-blue-600">AI</span>
                </h1>
                <p className="text-xs text-slate-500">Proposal Intelligence</p>
              </div>
            </div>

            <button
              className="lg:hidden"
              onClick={() => setSidebarOpen(false)}
              aria-label="Close sidebar"
            >
              <X size={20} />
            </button>
          </div>

          <div className="px-4 py-6">
            <p className="mb-3 px-3 text-xs font-bold uppercase tracking-wider text-slate-400">
              Workspace
            </p>

            <nav className="space-y-1">
              {navigation.map((item) => {
                const Icon = item.icon;
                const active = activePage === item.path;

                return (
                  <button
                    key={item.path}
                    onClick={() => changePage(item.path)}
                    className={`flex w-full items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition ${
                      active
                        ? "bg-blue-600 text-white shadow-lg shadow-blue-600/20"
                        : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
                    }`}
                  >
                    <Icon size={19} />
                    {item.name}
                  </button>
                );
              })}
            </nav>
          </div>

          <div className="mt-auto p-4">
            <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-900">
              <div className="flex items-center gap-2">
                <span
                  className={`h-2.5 w-2.5 rounded-full ${
                    backendStatus === "connected"
                      ? "bg-green-500"
                      : backendStatus === "offline"
                      ? "bg-red-500"
                      : "bg-amber-500"
                  }`}
                />
                <span className="text-xs font-semibold">
                  {backendStatus === "connected"
                    ? "Backend connected"
                    : backendStatus === "offline"
                    ? "Backend offline"
                    : "Checking backend..."}
                </span>
              </div>
              <p className="mt-2 text-xs text-slate-500">
                API connection status
              </p>
            </div>

            <p className="mt-4 text-center text-xs text-slate-400">
              BidWise AI · Hackathon Project
            </p>
          </div>
        </aside>

        {/* Main area */}
        <div className="lg:pl-64">
          {/* Navbar */}
          <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-slate-200 bg-white/90 px-4 backdrop-blur-xl dark:border-slate-800 dark:bg-slate-950/90 sm:px-8">
            <div className="flex items-center gap-4">
              <button
                className="rounded-lg p-2 hover:bg-slate-100 dark:hover:bg-slate-800 lg:hidden"
                onClick={() => setSidebarOpen(true)}
                aria-label="Open sidebar"
              >
                <Menu size={22} />
              </button>

              <div>
                <h2 className="text-lg font-bold">
                  {pageTitles[activePage][0]}
                </h2>
                <p className="hidden text-xs text-slate-500 sm:block">
                  {pageTitles[activePage][1]}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <div className="hidden items-center gap-2 rounded-xl border border-slate-200 px-3 py-2 dark:border-slate-800 md:flex">
                <Search size={16} className="text-slate-400" />
                <input
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Search records..."
                  className="w-36 bg-transparent text-sm outline-none"
                />
              </div>

              <button
                onClick={() => setDarkMode(!darkMode)}
                className="rounded-xl border border-slate-200 p-2.5 hover:bg-slate-100 dark:border-slate-800 dark:hover:bg-slate-800"
                aria-label="Toggle theme"
              >
                {darkMode ? <Sun size={18} /> : <Moon size={18} />}
              </button>

              <button
                onClick={() => {
                  checkBackend();
                  loadRfps();
                  loadProposals();
                  loadMemory();
                }}
                className="rounded-xl border border-slate-200 p-2.5 hover:bg-slate-100 dark:border-slate-800 dark:hover:bg-slate-800"
                title="Refresh data"
              >
                <RefreshCw size={18} />
              </button>

              <button
                className="relative rounded-xl border border-slate-200 p-2.5 dark:border-slate-800"
                aria-label="Notifications"
                title="Notifications"
              >
                <Bell size={18} />
              </button>
            </div>
          </header>

          <main className="mx-auto max-w-7xl p-4 sm:p-8">

            {/* Messages */}
            {error && (
              <div className="mb-5 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300">
                <AlertCircle size={19} />
                <span>{error}</span>
                <button className="ml-auto" onClick={() => setError("")}>
                  <X size={17} />
                </button>
              </div>
            )}

            {notice && (
              <div className="mb-5 flex items-center gap-3 rounded-xl border border-green-200 bg-green-50 p-4 text-sm text-green-700 dark:border-green-900 dark:bg-green-950/40 dark:text-green-300">
                <CheckCircle size={19} />
                {notice}
              </div>
            )}

            {/* Dashboard */}
            {activePage === "dashboard" && (
              <Dashboard
                rfps={rfps}
                proposals={proposals}
                onNavigate={changePage}
                onRefresh={() => {
                  loadRfps();
                  loadProposals();
                }}
              />
            )}

            {/* Upload */}
            {activePage === "upload" && (
              <section className="space-y-6">
                <SectionHeading
                  title="Upload a new RFP"
                  description="Upload a request for proposal document to begin the intelligence workflow."
                />

                <form onSubmit={uploadRfp}>
                  <div className="rounded-2xl border-2 border-dashed border-slate-300 bg-white p-8 text-center dark:border-slate-700 dark:bg-slate-900 sm:p-14">
                    <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-blue-50 text-blue-600 dark:bg-blue-950">
                      <Upload size={30} />
                    </div>

                    <h3 className="text-lg font-bold">
                      Upload your RFP document
                    </h3>

                    <p className="mt-2 text-sm text-slate-500">
                      Select a PDF or DOCX document from your computer.
                    </p>

                    <label className="mt-6 inline-flex cursor-pointer items-center gap-2 rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white hover:bg-blue-700">
                      <Plus size={17} />
                      Choose document
                      <input
                        type="file"
                        accept=".pdf,.docx"
                        className="hidden"
                        onChange={(e) =>
                          setSelectedFile(e.target.files?.[0] || null)
                        }
                      />
                    </label>

                    {selectedFile && (
                      <div className="mx-auto mt-5 flex max-w-md items-center justify-between rounded-xl border border-slate-200 p-3 text-left dark:border-slate-700">
                        <div className="flex items-center gap-3">
                          <FileText className="text-blue-600" />
                          <div>
                            <p className="text-sm font-semibold">
                              {selectedFile.name}
                            </p>
                            <p className="text-xs text-slate-500">
                              {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                            </p>
                          </div>
                        </div>
                        <button
                          type="button"
                          onClick={() => setSelectedFile(null)}
                          className="text-slate-400 hover:text-red-500"
                        >
                          <X size={18} />
                        </button>
                      </div>
                    )}
                  </div>

                  <div className="mt-5 flex justify-end">
                    <button
                      type="submit"
                      disabled={!selectedFile || uploading}
                      className="btn-primary"
                    >
                      {uploading ? (
                        <LoaderCircle className="animate-spin" size={18} />
                      ) : (
                        <Upload size={18} />
                      )}
                      {uploading ? "Uploading..." : "Upload RFP"}
                    </button>
                  </div>
                </form>

                <div className="rounded-xl border border-blue-100 bg-blue-50 p-5 dark:border-blue-900 dark:bg-blue-950/30">
                  <h4 className="font-semibold text-blue-800 dark:text-blue-300">
                    What happens next?
                  </h4>
                  <p className="mt-2 text-sm text-blue-700 dark:text-blue-200">
                    The backend processes the uploaded document. You can then
                    review requirements, deadlines, eligibility conditions,
                    deliverables, and other information extracted from the RFP.
                  </p>
                </div>
              </section>
            )}

            {/* RFP Analysis */}
            {activePage === "analysis" && (
              <section className="space-y-6">
                <SectionHeading
                  title="RFP Analysis"
                  description="Select an uploaded RFP and request its analysis."
                />

                <div className="card p-6">
                  <label className="mb-2 block text-sm font-semibold">
                    Select RFP
                  </label>

                  <select
                    value={selectedRfp}
                    onChange={(e) => setSelectedRfp(e.target.value)}
                    className="input-field"
                  >
                    <option value="">Choose an uploaded RFP</option>
                    {rfps.map((rfp) => (
                      <option key={rfp.id} value={rfp.id}>
                        {rfp.filename || rfp.file_name || rfp.title || `RFP #${rfp.id}`}
                      </option>
                    ))}
                  </select>

                  <button
                    onClick={analyzeRfp}
                    disabled={!selectedRfp || analyzing}
                    className="btn-primary mt-5"
                  >
                    {analyzing ? (
                      <LoaderCircle className="animate-spin" size={18} />
                    ) : (
                      <Sparkles size={18} />
                    )}
                    {analyzing ? "Analyzing..." : "Analyze RFP"}
                  </button>
                </div>

                <DataList
                  title="Uploaded RFP documents"
                  items={rfps}
                  empty="No RFP documents have been uploaded yet."
                  getTitle={(item) =>
                    item.filename || item.file_name || item.title || `RFP #${item.id}`
                  }
                  getSubtitle={(item) =>
                    item.status || item.created_at || "Uploaded document"
                  }
                />
              </section>
            )}

            {/* Proposal Generator */}
            {activePage === "generator" && (
              <section className="space-y-6">
                <SectionHeading
                  title="AI Proposal Generator"
                  description="Generate a proposal based on an uploaded RFP."
                />

                <form onSubmit={generateProposal} className="card space-y-5 p-6">
                  <div>
                    <label className="mb-2 block text-sm font-semibold">
                      Select analyzed RFP
                    </label>
                    <select
                      className="input-field"
                      value={selectedRfp}
                      onChange={(e) => setSelectedRfp(e.target.value)}
                    >
                      <option value="">Choose an RFP</option>
                      {rfps.map((rfp) => (
                        <option key={rfp.id} value={rfp.id}>
                          {rfp.filename || rfp.file_name || rfp.title || `RFP #${rfp.id}`}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="mb-2 block text-sm font-semibold">
                      Proposal title
                    </label>
                    <input
                      className="input-field"
                      placeholder="Enter a proposal title"
                      value={proposalTitle}
                      onChange={(e) => setProposalTitle(e.target.value)}
                    />
                  </div>

                  <div className="rounded-xl bg-blue-50 p-4 text-sm text-blue-800 dark:bg-blue-950/40 dark:text-blue-200">
                    <Sparkles size={18} className="mb-2" />
                    The proposal will be generated by the connected backend.
                    Review all generated claims and fill any missing information
                    before submission.
                  </div>

                  <button
                    type="submit"
                    disabled={!selectedRfp || generating}
                    className="btn-primary"
                  >
                    {generating ? (
                      <LoaderCircle className="animate-spin" size={18} />
                    ) : (
                      <Send size={18} />
                    )}
                    {generating ? "Generating..." : "Generate Proposal"}
                  </button>
                </form>

                {proposalResult && (
                  <div className="card p-6">
                    <h3 className="mb-4 text-lg font-bold">
                      Generation result
                    </h3>
                    <pre className="overflow-x-auto whitespace-pre-wrap text-sm text-slate-700 dark:text-slate-300">
                      {JSON.stringify(proposalResult, null, 2)}
                    </pre>
                  </div>
                )}
              </section>
            )}

            {/* History */}
            {activePage === "history" && (
              <section className="space-y-6">
                <SectionHeading
                  title="Proposal History"
                  description="View proposal records returned by your backend."
                />

                <DataList
                  title="Previous proposals"
                  items={filteredProposals}
                  empty="No proposal records are available yet."
                  getTitle={(item) =>
                    item.title || item.name || `Proposal #${item.id}`
                  }
                  getSubtitle={(item) =>
                    item.status || item.created_at || "Proposal record"
                  }
                />
              </section>
            )}

            {/* Memory */}
            {activePage === "memory" && (
              <section className="space-y-6">
                <SectionHeading
                  title="Memory Insights"
                  description="Review organizational lessons and insights returned by the memory service."
                />

                <div className="rounded-2xl border border-purple-200 bg-purple-50 p-6 dark:border-purple-900 dark:bg-purple-950/30">
                  <div className="flex items-center gap-3">
                    <div className="rounded-xl bg-purple-100 p-3 text-purple-700 dark:bg-purple-900 dark:text-purple-200">
                      <Brain size={25} />
                    </div>
                    <div>
                      <h3 className="font-bold">Persistent project memory</h3>
                      <p className="text-sm text-slate-600 dark:text-slate-300">
                        Insights supplied by the connected backend.
                      </p>
                    </div>
                  </div>
                </div>

                <DataList
                  title="Available insights"
                  items={memory}
                  empty="No memory insights were returned by the backend."
                  getTitle={(item) =>
                    typeof item === "string"
                      ? item
                      : item.title || item.name || item.content || "Memory insight"
                  }
                  getSubtitle={(item) =>
                    typeof item === "string"
                      ? "Memory insight"
                      : item.description || item.category || item.created_at || ""
                  }
                />
              </section>
            )}

            {/* Settings */}
            {activePage === "settings" && (
              <section className="space-y-6">
                <SectionHeading
                  title="Settings"
                  description="Manage your local interface preferences and API connection."
                />

                <div className="card space-y-5 p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-semibold">Appearance</h3>
                      <p className="text-sm text-slate-500">
                        Switch between light and dark themes.
                      </p>
                    </div>
                    <button
                      onClick={() => setDarkMode(!darkMode)}
                      className="btn-secondary"
                    >
                      {darkMode ? <Sun size={17} /> : <Moon size={17} />}
                      {darkMode ? "Light mode" : "Dark mode"}
                    </button>
                  </div>

                  <hr className="border-slate-200 dark:border-slate-800" />

                  <div className="flex items-center justify-between gap-4">
                    <div>
                      <h3 className="font-semibold">Backend connection</h3>
                      <p className="text-sm text-slate-500">
                        {API}
                      </p>
                    </div>
                    <span className="text-sm font-semibold">
                      {backendStatus}
                    </span>
                  </div>

                  <button onClick={checkBackend} className="btn-primary">
                    <RefreshCw size={17} />
                    Test connection
                  </button>
                </div>
              </section>
            )}

          </main>
        </div>
      </div>
    </div>
  );
}

function Dashboard({ rfps, proposals, onNavigate }) {
  const stats = [
    {
      label: "Uploaded RFPs",
      value: rfps.length,
      icon: FileText,
      color: "blue",
    },
    {
      label: "Proposals",
      value: proposals.length,
      icon: FileCheck,
      color: "purple",
    },
    {
      label: "Analyzed RFPs",
      value: rfps.filter((item) => item.status === "analyzed").length,
      icon: CheckCircle,
      color: "green",
    },
    {
      label: "Pending RFPs",
      value: rfps.filter((item) => item.status !== "analyzed").length,
      icon: Clock,
      color: "amber",
    },
  ];

  return (
    <div className="space-y-8">
      {/* Welcome */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-blue-700 to-indigo-700 p-7 text-white sm:p-10">
        <div className="relative z-10 max-w-2xl">
          <div className="mb-4 inline-flex items-center gap-2 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold">
            <Sparkles size={14} />
            AI-Powered Proposal Intelligence
          </div>

          <h2 className="text-3xl font-extrabold sm:text-4xl">
            Welcome to BidWise AI
          </h2>

          <p className="mt-3 max-w-xl text-sm leading-6 text-blue-100 sm:text-base">
            Analyze RFP documents, understand requirements, generate proposals,
            and use organizational lessons to improve your bidding workflow.
          </p>

          <button
            onClick={() => onNavigate("upload")}
            className="mt-7 inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-bold text-blue-700 transition hover:bg-blue-50"
          >
            <Plus size={18} />
            Upload New RFP
            <ArrowUpRight size={17} />
          </button>
        </div>

        <div className="pointer-events-none absolute -right-10 -top-20 h-72 w-72 rounded-full border-[35px] border-white/10" />
        <div className="pointer-events-none absolute -bottom-36 right-40 h-72 w-72 rounded-full border-[35px] border-white/10" />
      </div>

      {/* Stats */}
      <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map((stat) => {
          const Icon = stat.icon;

          const colors = {
            blue: "bg-blue-50 text-blue-600 dark:bg-blue-950",
            purple: "bg-purple-50 text-purple-600 dark:bg-purple-950",
            green: "bg-green-50 text-green-600 dark:bg-green-950",
            amber: "bg-amber-50 text-amber-600 dark:bg-amber-950",
          };

          return (
            <div key={stat.label} className="card p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-500">
                    {stat.label}
                  </p>
                  <h3 className="mt-3 text-3xl font-extrabold">
                    {stat.value}
                  </h3>
                </div>

                <div className={`rounded-xl p-3 ${colors[stat.color]}`}>
                  <Icon size={24} />
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Quick actions */}
      <div>
        <SectionHeading
          title="Quick Actions"
          description="Continue your proposal workflow."
        />

        <div className="mt-5 grid gap-5 md:grid-cols-3">
          <QuickAction
            icon={Upload}
            title="Upload an RFP"
            description="Add a new RFP document to your workspace."
            onClick={() => onNavigate("upload")}
          />
          <QuickAction
            icon={Sparkles}
            title="Generate Proposal"
            description="Create a proposal from an analyzed RFP."
            onClick={() => onNavigate("generator")}
          />
          <QuickAction
            icon={Brain}
            title="Explore Memory"
            description="Review available organizational insights."
            onClick={() => onNavigate("memory")}
          />
        </div>
      </div>

      {/* Recent RFPs */}
      <DataList
        title="Recent RFP Documents"
        items={rfps.slice(0, 5)}
        empty="Upload your first RFP to see it here."
        getTitle={(item) =>
          item.filename || item.file_name || item.title || `RFP #${item.id}`
        }
        getSubtitle={(item) =>
          item.status || item.created_at || "RFP document"
        }
      />

      {/* Recent proposals */}
      <DataList
        title="Recent Proposals"
        items={proposals.slice(0, 5)}
        empty="Generated proposals will appear here."
        getTitle={(item) =>
          item.title || item.name || `Proposal #${item.id}`
        }
        getSubtitle={(item) =>
          item.status || item.created_at || "Proposal record"
        }
      />
    </div>
  );
}

function SectionHeading({ title, description }) {
  return (
    <div>
      <h3 className="text-xl font-bold">{title}</h3>
      <p className="mt-1 text-sm text-slate-500">{description}</p>
    </div>
  );
}

function QuickAction({ icon: Icon, title, description, onClick }) {
  return (
    <button
      onClick={onClick}
      className="card group p-6 text-left transition hover:-translate-y-1 hover:border-blue-300 hover:shadow-card"
    >
      <div className="mb-5 inline-flex rounded-xl bg-blue-50 p-3 text-blue-600 dark:bg-blue-950">
        <Icon size={24} />
      </div>
      <div className="flex items-center justify-between">
        <h4 className="font-bold">{title}</h4>
        <ArrowUpRight
          size={18}
          className="text-slate-400 transition group-hover:text-blue-600"
        />
      </div>
      <p className="mt-2 text-sm leading-6 text-slate-500">{description}</p>
    </button>
  );
}

function DataList({ title, items, empty, getTitle, getSubtitle }) {
  return (
    <div className="card overflow-hidden">
      <div className="border-b border-slate-200 px-6 py-5 dark:border-slate-800">
        <h3 className="font-bold">{title}</h3>
      </div>

      {items.length === 0 ? (
        <div className="px-6 py-12 text-center">
          <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-slate-100 text-slate-400 dark:bg-slate-800">
            <FileText size={23} />
          </div>
          <p className="text-sm text-slate-500">{empty}</p>
        </div>
      ) : (
        <div className="divide-y divide-slate-100 dark:divide-slate-800">
          {items.map((item, index) => (
            <div
              key={item.id ?? index}
              className="flex items-center justify-between gap-4 px-6 py-4"
            >
              <div className="flex min-w-0 items-center gap-3">
                <div className="rounded-lg bg-blue-50 p-2.5 text-blue-600 dark:bg-blue-950">
                  <FileText size={19} />
                </div>

                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold">
                    {getTitle(item)}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    {getSubtitle(item)}
                  </p>
                </div>
              </div>

              <ArrowUpRight
                size={17}
                className="shrink-0 text-slate-400"
              />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default App;
