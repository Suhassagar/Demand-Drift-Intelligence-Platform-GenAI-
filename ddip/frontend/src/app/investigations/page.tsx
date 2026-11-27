"use client";

import { useEffect, useState } from "react";
import { FileSearch, CheckCircle, Clock, ChevronRight, Play, TrendingUp } from "lucide-react";
import { LineChart, Line, ResponsiveContainer } from "recharts";
import { API_URL } from "@/lib/api";

export default function InvestigationsPage() {
  const [investigations, setInvestigations] = useState([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [details, setDetails] = useState<any>(null);
  const [isSimulating, setIsSimulating] = useState(false);
  
  useEffect(() => {
    fetch(`${API_URL}/api/investigations`)
      .then(res => res.json())
      .then(data => setInvestigations(data))
      .catch(console.error);
  }, []);

  const loadDetails = (id: number) => {
    setSelectedId(id);
    setDetails(null);
    fetch(`${API_URL}/api/investigations/${id}`)
      .then(res => res.json())
      .then(data => setDetails(data))
      .catch(console.error);
  };

  const runSimulation = async () => {
    if (!details) return;
    setIsSimulating(true);
    try {
      await fetch(`${API_URL}/api/investigations/${details.id}/simulate`, {
        method: "POST"
      });
      // reload details
      await loadDetails(details.id);
    } catch (e) {
      console.error(e);
    } finally {
      setIsSimulating(false);
    }
  };

  return (
    <div className="p-8 h-full flex flex-col font-sans">
      <header className="mb-6">
        <h1 className="text-3xl font-bold tracking-tight text-white">Investigation Center</h1>
        <p className="text-gray-400 mt-1">AI-driven analysis of demand drift events.</p>
      </header>

      <div className="flex flex-1 gap-6 min-h-0">
        {/* Master List */}
        <div className="w-1/3 flex flex-col bg-[#111827] border border-gray-800 rounded-xl overflow-hidden shadow-lg">
          <div className="p-4 border-b border-gray-800 bg-[#1E293B]">
            <h2 className="font-semibold text-gray-200">Open Cases ({investigations.length})</h2>
          </div>
          <div className="flex-1 overflow-y-auto p-2 space-y-2">
            {investigations.map((inv: any) => (
              <button 
                key={inv.id}
                onClick={() => loadDetails(inv.id)}
                className={`w-full text-left p-4 rounded-lg transition-all border ${
                  selectedId === inv.id 
                    ? "bg-blue-900/20 border-blue-900/50" 
                    : "bg-transparent border-transparent hover:bg-gray-800"
                }`}
              >
                <div className="flex justify-between items-start mb-2">
                  <span className={`text-xs font-bold px-2 py-1 rounded-full ${
                    inv.severity === 'High' ? 'bg-red-900/40 text-red-400' : 'bg-yellow-900/40 text-yellow-400'
                  }`}>
                    {inv.severity}
                  </span>
                  <span className="text-xs text-gray-500">{new Date(inv.detected_time).toLocaleDateString()}</span>
                </div>
                <h3 className="text-sm font-bold text-gray-200 truncate">{inv.product}</h3>
                <p className="text-xs text-gray-400 truncate mt-1">{inv.store}</p>
              </button>
            ))}
          </div>
        </div>

        {/* Detail View */}
        <div className="flex-1 bg-[#111827] border border-gray-800 rounded-xl overflow-y-auto shadow-lg p-8 relative">
          {!selectedId ? (
            <div className="h-full flex flex-col items-center justify-center text-gray-500">
              <FileSearch size={48} className="mb-4 text-gray-700" />
              <p>Select an investigation to view details.</p>
            </div>
          ) : !details ? (
            <div className="h-full flex items-center justify-center text-gray-500">
              Loading intelligence report...
            </div>
          ) : (
            <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-500 pb-10">
              {/* Header */}
              <div className="flex justify-between items-start pb-6 border-b border-gray-800">
                <div>
                  <h2 className="text-2xl font-bold text-white mb-2">Drift Detected: {details.product}</h2>
                  <p className="text-gray-400 flex items-center gap-2">
                    {details.store} <ChevronRight size={14}/> Z-Score: {details.drift_score.toFixed(2)}
                  </p>
                </div>
                <div className="flex items-center gap-2 bg-emerald-900/20 text-emerald-400 px-4 py-2 rounded-lg border border-emerald-900/50">
                  <CheckCircle size={18} />
                  <span className="text-sm font-bold">Status: {details.status}</span>
                </div>
              </div>
              
              {/* Layout Grid */}
              <div className="grid grid-cols-2 gap-8">
                {/* Timeline */}
                <div>
                  <h3 className="text-lg font-bold text-gray-200 mb-4 flex items-center gap-2">
                    <Clock size={18} className="text-blue-400" /> Investigation Timeline
                  </h3>
                  <div className="space-y-6 relative before:absolute before:inset-0 before:ml-2 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-gray-800 before:to-transparent">
                    {details.timeline?.map((event: any, idx: number) => (
                      <div key={idx} className="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group is-active">
                        <div className="flex items-center justify-center w-4 h-4 rounded-full border-2 border-[#111827] bg-blue-500 group-[.is-active]:bg-emerald-500 text-gray-50 shadow shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2"></div>
                        <div className="w-[calc(100%-2rem)] md:w-[calc(50%-1.5rem)] p-4 rounded-xl border border-gray-800 bg-[#1E293B]/50 shadow">
                          <time className="font-mono text-xs text-blue-400">{new Date(event.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</time>
                          <p className="text-sm text-gray-300 mt-1">{event.description}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Evidence & Recommendation */}
                <div className="space-y-6">
                  {/* Evidence Panel */}
                  <div className="bg-[#1E293B]/30 border border-gray-800 p-6 rounded-xl">
                    <h3 className="text-sm font-bold text-gray-400 uppercase tracking-wider mb-4">Evidence Breakdown</h3>
                    <div className="space-y-4">
                      {details.evidence_breakdown && Object.entries(JSON.parse(details.evidence_breakdown)).map(([factor, percentage]: any) => (
                        <div key={factor}>
                          <div className="flex justify-between text-sm mb-1">
                            <span className="text-gray-300">{factor}</span>
                            <span className="text-gray-400 font-mono">{percentage}%</span>
                          </div>
                          <div className="w-full bg-gray-800 rounded-full h-2">
                            <div className="bg-blue-500 h-2 rounded-full" style={{ width: `${percentage}%` }}></div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* AI Conclusion */}
                  <div className="bg-blue-900/10 border border-blue-900/30 p-6 rounded-xl">
                    <h3 className="text-sm font-bold text-blue-400 uppercase tracking-wider mb-3">AI Root Cause</h3>
                    <p className="text-sm text-gray-200 leading-relaxed">
                      {details.reasoning_summary}
                    </p>
                  </div>
                  
                  {/* Recommendation */}
                  <div className="bg-emerald-900/10 border border-emerald-900/30 p-6 rounded-xl">
                    <h3 className="text-sm font-bold text-emerald-400 uppercase tracking-wider mb-3">Recommended Action</h3>
                    <p className="text-sm text-gray-200 leading-relaxed font-medium">
                      {details.recommended_action}
                    </p>
                  </div>
                </div>
              </div>
              
              {/* ACTION SIMULATOR */}
              <div className="pt-8 mt-8 border-t border-gray-800">
                <div className="flex justify-between items-center mb-6">
                  <div>
                    <h3 className="text-xl font-bold text-white flex items-center gap-2">
                      <TrendingUp size={20} className="text-purple-400" /> Action Simulator
                    </h3>
                    <p className="text-sm text-gray-400 mt-1">AI-generated business recovery scenarios</p>
                  </div>
                  
                  {(!details.scenarios || details.scenarios.length === 0) && (
                    <button 
                      onClick={runSimulation}
                      disabled={isSimulating}
                      className="flex items-center gap-2 bg-purple-600 hover:bg-purple-700 text-white px-5 py-2.5 rounded-lg font-medium transition disabled:opacity-50"
                    >
                      {isSimulating ? "Simulating..." : <><Play size={16} /> Run Simulator</>}
                    </button>
                  )}
                </div>
                
                {details.scenarios && details.scenarios.length > 0 && (
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-6 animate-in fade-in duration-700">
                    {details.scenarios.map((scenario: any, idx: number) => {
                      const chartData = [
                        { name: "Day 1", rev: scenario.revenue_gain * 0.1 },
                        { name: "Day 3", rev: scenario.revenue_gain * 0.4 },
                        { name: "Day 7", rev: scenario.revenue_gain }
                      ];
                      
                      return (
                        <div key={scenario.id} className="bg-[#1E293B]/40 border border-gray-700 rounded-xl p-5 hover:border-purple-500/50 transition relative overflow-hidden group">
                          <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition pointer-events-none">
                            <span className="text-5xl font-black text-purple-500">{(idx + 10).toString(36).toUpperCase()}</span>
                          </div>
                          
                          <h4 className="font-bold text-gray-200 mb-2 relative z-10">{scenario.type}</h4>
                          <p className="text-xs text-gray-400 h-12 relative z-10 leading-relaxed">{scenario.description}</p>
                          
                          <div className="mt-4 grid grid-cols-2 gap-4 relative z-10">
                            <div>
                              <p className="text-[10px] text-gray-500 uppercase font-bold tracking-wider mb-1">Recovery</p>
                              <p className="text-lg font-bold text-emerald-400">+{scenario.recovery_pct.toFixed(1)}%</p>
                            </div>
                            <div>
                              <p className="text-[10px] text-gray-500 uppercase font-bold tracking-wider mb-1">Est. Revenue</p>
                              <p className="text-lg font-bold text-emerald-400">₹{scenario.revenue_gain.toFixed(0)}</p>
                            </div>
                          </div>
                          
                          <div className="h-16 mt-4 w-full relative z-10">
                            <ResponsiveContainer width="100%" height="100%">
                              <LineChart data={chartData}>
                                <Line type="monotone" dataKey="rev" stroke="#10b981" strokeWidth={2} dot={false} />
                              </LineChart>
                            </ResponsiveContainer>
                          </div>
                        </div>
                      )
                    })}
                  </div>
                )}
              </div>

            </div>
          )}
        </div>
      </div>
    </div>
  );
}
