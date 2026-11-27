"use client";

import { useEffect, useState } from "react";
import { API_URL } from "@/lib/api";

export default function Dashboard() {
  const [events, setEvents] = useState([]);
  
  useEffect(() => {
    fetch(`${API_URL}/api/events`)
      .then(res => res.json())
      .then(data => setEvents(data))
      .catch(console.error);
  }, []);

  return (
    <div className="p-8 font-sans">
      <header className="mb-8 flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">Demand Drift Intelligence</h1>
          <p className="text-gray-400 mt-1">Autonomous Investigation Dashboard</p>
        </div>
        <div className="flex gap-4 items-center">
          <a href="/dashboards/ceo" className="bg-indigo-600 hover:bg-indigo-700 text-white px-5 py-2 rounded-lg text-sm font-medium transition-colors shadow-lg shadow-indigo-900/20">
            Open Command Center →
          </a>
          <div className="bg-[#111827] border border-gray-800 px-4 py-2 rounded-lg text-sm text-gray-300">
            System Status: <span className="text-emerald-400 font-medium">Monitoring Active</span>
          </div>
        </div>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Metric Cards */}
        <div className="bg-[#111827] border border-gray-800 p-6 rounded-xl shadow-lg">
          <h3 className="text-gray-400 text-sm font-medium">Total Drifts Detected</h3>
          <p className="text-4xl font-bold mt-2 text-white">{events.length}</p>
        </div>
        <div className="bg-[#111827] border border-gray-800 p-6 rounded-xl shadow-lg">
          <h3 className="text-gray-400 text-sm font-medium">Resolved by AI</h3>
          <p className="text-4xl font-bold mt-2 text-[#3B82F6]">
            {events.filter((e: any) => e.status === "Resolved").length}
          </p>
        </div>
        <div className="bg-[#111827] border border-gray-800 p-6 rounded-xl shadow-lg">
          <h3 className="text-gray-400 text-sm font-medium">Active Anomalies</h3>
          <p className="text-4xl font-bold mt-2 text-red-400">
            {events.filter((e: any) => e.status === "Open").length}
          </p>
        </div>
      </div>

      <h2 className="text-xl font-semibold mt-10 mb-6 text-gray-200">Recent AI Investigations</h2>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {events.map((event: any) => (
          <div key={event.id} className="bg-[#111827] border border-gray-800 p-6 rounded-xl shadow-lg flex flex-col justify-between transition hover:border-gray-700">
            <div>
              <div className="flex justify-between items-start mb-5">
                <div>
                  <h3 className="text-xl font-bold text-white">{event.product}</h3>
                  <p className="text-sm text-gray-400 mt-1">{event.store} • {new Date(event.detected_time).toLocaleDateString()}</p>
                </div>
                <div className="bg-red-900/20 text-red-400 border border-red-900/50 px-3 py-1 rounded-full text-xs font-bold tracking-wide">
                  Drift Z-Score: {event.drift_score.toFixed(1)}
                </div>
              </div>
              
              <div className="bg-[#1E3A8A]/10 border border-[#1E3A8A]/30 p-4 rounded-lg mb-4">
                <h4 className="text-xs font-bold text-[#3B82F6] uppercase tracking-wider mb-2">AI Conclusion</h4>
                <p className="text-sm text-gray-200 font-medium">{event.primary_cause}</p>
              </div>
              
              <p className="text-sm text-gray-400 mb-5 leading-relaxed">
                {event.full_summary}
              </p>
            </div>
            
            <div className="mt-2 pt-4 border-t border-gray-800/80">
              <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">Recommended Action</h4>
              <p className="text-sm font-medium text-emerald-400">{event.recommended_action}</p>
            </div>
          </div>
        ))}
        {events.length === 0 && (
          <div className="col-span-full p-12 text-center text-gray-500 bg-[#111827] border border-gray-800 rounded-xl">
            No demand drifts detected yet.
          </div>
        )}
      </div>
    </div>
  );
}
