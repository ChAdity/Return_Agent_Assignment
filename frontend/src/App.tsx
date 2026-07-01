import React, { useState, useEffect } from 'react';
import { Play, Pause, Square, RefreshCcw, Settings, ListTodo, Activity } from 'lucide-react';
import clsx from 'clsx';

function App() {
  const [stats, setStats] = useState({
    total_tasks: 0, pending: 0, completed: 0, failed: 0, human_review: 0,
    success_rate: 0, execution_time: "00:00:00", refund_total: 0
  });
  const [tasks, setTasks] = useState<any[]>([]);
  const [logs, setLogs] = useState<string[]>([]);
  const [status, setStatus] = useState("Stopped");
  const [activeTab, setActiveTab] = useState("dashboard");

  useEffect(() => {
    const ws = new WebSocket("ws://localhost:8000/ws");
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.event === "stats_updated") setStats(data.data);
      if (data.event === "tasks_loaded") setTasks(data.data);
      if (data.event === "task_updated") {
        setTasks(prev => prev.map(t => t.id === data.data.id ? data.data : t));
      }
      if (data.event === "status_update") setStatus(data.data.status);
      if (data.event === "log") setLogs(prev => [...prev, `${new Date().toLocaleTimeString()} ${data.data}`].slice(-50));
    };
    return () => ws.close();
  }, []);

  const handleAction = async (action: string) => {
    try {
      await fetch(`http://localhost:8000/api/${action}`, { method: 'POST' });
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="flex h-screen bg-surface-50 overflow-hidden font-sans">
      {/* Sidebar */}
      <aside className="w-64 bg-white border-r border-slate-200 flex flex-col">
        <div className="p-6 border-b border-slate-200">
          <h1 className="text-xl font-semibold text-slate-800 tracking-tight">Return Agent</h1>
        </div>
        <nav className="flex-1 p-4 space-y-1">
          <button onClick={() => setActiveTab('dashboard')} className={clsx("w-full flex items-center gap-3 px-3 py-2 rounded-md font-medium text-sm transition-colors", activeTab === 'dashboard' ? "bg-slate-100 text-slate-900" : "text-slate-600 hover:bg-slate-50")}>
            <Activity className={clsx("w-4 h-4", activeTab === 'dashboard' ? "text-slate-500" : "text-slate-400")} /> Dashboard
          </button>
          <button onClick={() => setActiveTab('queue')} className={clsx("w-full flex items-center gap-3 px-3 py-2 rounded-md font-medium text-sm transition-colors", activeTab === 'queue' ? "bg-slate-100 text-slate-900" : "text-slate-600 hover:bg-slate-50")}>
            <ListTodo className={clsx("w-4 h-4", activeTab === 'queue' ? "text-slate-500" : "text-slate-400")} /> Tasks Queue
          </button>
          <button onClick={() => setActiveTab('settings')} className={clsx("w-full flex items-center gap-3 px-3 py-2 rounded-md font-medium text-sm transition-colors", activeTab === 'settings' ? "bg-slate-100 text-slate-900" : "text-slate-600 hover:bg-slate-50")}>
            <Settings className={clsx("w-4 h-4", activeTab === 'settings' ? "text-slate-500" : "text-slate-400")} /> Settings
          </button>
        </nav>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col min-w-0">
        {/* Topbar */}
        <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-8 shadow-sm z-10">
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <div className={clsx("w-2 h-2 rounded-full", status === 'Running' ? "bg-green-500" : "bg-slate-300")} />
              <span className="text-sm font-medium text-slate-600">{status}</span>
            </div>
          </div>
          <div className="flex gap-2">
            <button onClick={() => handleAction('start')} className="px-4 py-2 bg-slate-900 text-white rounded-md text-sm font-medium shadow-sm hover:bg-slate-800 transition-colors flex items-center gap-2">
              <Play className="w-4 h-4" /> Start
            </button>
            <button onClick={() => handleAction('pause')} className="px-4 py-2 bg-white border border-slate-200 text-slate-700 rounded-md text-sm font-medium hover:bg-slate-50 transition-colors flex items-center gap-2">
              <Pause className="w-4 h-4" /> Pause
            </button>
            <button onClick={() => handleAction('stop')} className="px-4 py-2 bg-white border border-slate-200 text-slate-700 rounded-md text-sm font-medium hover:bg-slate-50 transition-colors flex items-center gap-2">
              <Square className="w-4 h-4" /> Stop
            </button>
          </div>
        </header>

        <div className="flex-1 overflow-auto p-8 flex gap-8">
          {activeTab === 'dashboard' && (
          <div className="flex-1 flex flex-col gap-8 min-w-0">
            {/* Stats Cards */}
            <div className="grid grid-cols-4 gap-4">
              <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                <p className="text-sm font-medium text-slate-500 mb-1">Pending Tasks</p>
                <h3 className="text-2xl font-semibold text-slate-900">{stats.pending}</h3>
              </div>
              <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                <p className="text-sm font-medium text-slate-500 mb-1">Completed</p>
                <h3 className="text-2xl font-semibold text-green-600">{stats.completed}</h3>
              </div>
              <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                <p className="text-sm font-medium text-slate-500 mb-1">Failed</p>
                <h3 className="text-2xl font-semibold text-red-600">{stats.failed}</h3>
              </div>
              <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
                <p className="text-sm font-medium text-slate-500 mb-1">Success Rate</p>
                <h3 className="text-2xl font-semibold text-slate-900">{stats.success_rate.toFixed(1)}%</h3>
              </div>
            </div>

            {/* Task Table */}
            <div className="bg-white rounded-xl border border-slate-200 shadow-sm flex-1 flex flex-col min-h-[400px]">
              <div className="px-6 py-4 border-b border-slate-200 flex justify-between items-center">
                <h2 className="text-base font-semibold text-slate-800">Current Queue</h2>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-slate-200 bg-slate-50/50">
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Order ID</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Platform</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Current State</th>
                      <th className="px-6 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wider">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {tasks.slice(0, 10).map((t: any) => (
                      <tr key={t.id} className="hover:bg-slate-50 transition-colors">
                        <td className="px-6 py-4 text-sm font-medium text-slate-900">{t.order_id}</td>
                        <td className="px-6 py-4 text-sm text-slate-500 capitalize">{t.platform}</td>
                        <td className="px-6 py-4 text-sm text-slate-600">{t.state}</td>
                        <td className="px-6 py-4">
                          <span className={clsx(
                            "px-2.5 py-1 text-xs font-medium rounded-full",
                            t.status === 'Pending' ? "bg-slate-100 text-slate-600" :
                            t.status === 'Completed' ? "bg-green-50 text-green-700 border border-green-200" :
                            t.status === 'Failed' ? "bg-red-50 text-red-700 border border-red-200" :
                            "bg-amber-50 text-amber-700 border border-amber-200"
                          )}>
                            {t.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
          )}

          {activeTab === 'queue' && (
            <div className="flex-1 bg-white rounded-xl border border-slate-200 shadow-sm p-8 flex items-center justify-center">
              <p className="text-slate-500">Full Task Queue View (Coming Soon)</p>
            </div>
          )}

          {activeTab === 'settings' && (
            <div className="flex-1 bg-white rounded-xl border border-slate-200 shadow-sm p-8 flex items-center justify-center">
              <p className="text-slate-500">Settings Panel (Coming Soon)</p>
            </div>
          )}

          {/* Right Panel - Logs */}
          <div className="w-80 bg-white rounded-xl border border-slate-200 shadow-sm flex flex-col h-full">
            <div className="px-5 py-4 border-b border-slate-200 flex justify-between items-center bg-slate-50 rounded-t-xl">
              <h3 className="text-sm font-semibold text-slate-800">Execution Logs</h3>
              <div className="flex gap-2 rounded-full bg-slate-200 w-2 h-2 animate-pulse" />
            </div>
            <div className="flex-1 overflow-y-auto p-5 space-y-3 font-mono text-[11px] leading-relaxed">
              {logs.map((log, i) => (
                <div key={i} className="text-slate-600 break-words border-l-2 border-slate-200 pl-3">
                  {log}
                </div>
              ))}
              {logs.length === 0 && (
                <div className="text-slate-400 text-center mt-10">Waiting for automation to start...</div>
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
