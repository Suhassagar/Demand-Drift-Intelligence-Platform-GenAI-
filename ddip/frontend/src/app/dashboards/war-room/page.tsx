'use client';
import { useState } from 'react';
import { API_URL } from '@/lib/api';

export default function WarRoom() {
  const [threatId, setThreatId] = useState("1");
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const triggerWarRoom = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/war-room/${threatId}`, {
        method: 'POST'
      });
      const d = await res.json();
      setData(d);
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  return (
    <div className="max-w-6xl mx-auto animate-in fade-in slide-in-from-bottom-4 duration-700">
      <header className="mb-10">
        <h2 className="text-3xl font-light tracking-wide text-gray-200">Executive View <span className="font-bold text-white">/ War Room</span></h2>
        <p className="text-gray-400 mt-2">Multi-Agent Intelligence Swarm</p>
      </header>

      <div className="bg-[#0a0a0a] border border-[#222] p-6 rounded-2xl mb-8 flex gap-4 items-end">
        <div className="flex-1">
          <label className="block text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">Target Threat ID</label>
          <input 
            type="text" 
            value={threatId} 
            onChange={(e) => setThreatId(e.target.value)}
            className="w-full bg-[#111] border border-[#333] rounded-lg px-4 py-3 text-white focus:outline-none focus:border-indigo-500"
            placeholder="e.g. 1"
          />
        </div>
        <button 
          onClick={triggerWarRoom}
          disabled={loading}
          className="bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-medium px-8 py-3 rounded-lg transition-colors"
        >
          {loading ? "Agents Debating..." : "Initialize Swarm"}
        </button>
      </div>

      {data && data.transcript && (
        <div className="space-y-6">
          <div className="border-l-4 border-orange-500 bg-[#0a0a0a] p-6 rounded-r-xl border border-y-[#222] border-r-[#222]">
            <h3 className="text-orange-400 font-bold uppercase tracking-wider text-sm mb-3">Agent 1: Supply Chain Officer</h3>
            <p className="text-gray-300 leading-relaxed">{data.transcript[0].message}</p>
          </div>

          <div className="border-l-4 border-blue-500 bg-[#0a0a0a] p-6 rounded-r-xl border border-y-[#222] border-r-[#222] ml-8">
            <h3 className="text-blue-400 font-bold uppercase tracking-wider text-sm mb-3">Agent 2: Marketing Officer</h3>
            <p className="text-gray-300 leading-relaxed">{data.transcript[1].message}</p>
          </div>

          <div className="border-l-4 border-emerald-500 bg-[#111] p-8 rounded-r-xl border border-y-[#333] border-r-[#333] shadow-2xl shadow-emerald-900/10">
            <h3 className="text-emerald-400 font-bold uppercase tracking-wider text-sm mb-3">Agent 3: Chief Financial Officer (Final Consensus)</h3>
            <p className="text-white font-medium leading-relaxed">{data.transcript[2].message}</p>
            
            {data.simulator_verification && (
              <div className="mt-6 pt-6 border-t border-[#333]">
                <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-3">Digital Twin Verification</h4>
                <div className="flex gap-4">
                  <div className="bg-[#050505] border border-[#222] px-4 py-2 rounded-lg">
                    <span className="text-xs text-gray-500 block">Projected Revenue Impact</span>
                    <span className="text-emerald-400 font-mono">${data.simulator_verification.projected_revenue_impact}</span>
                  </div>
                  <div className="bg-[#050505] border border-[#222] px-4 py-2 rounded-lg">
                    <span className="text-xs text-gray-500 block">Confidence Score</span>
                    <span className="text-emerald-400 font-mono">{data.simulator_verification.confidence_score * 100}%</span>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
