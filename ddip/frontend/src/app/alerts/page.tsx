"use client";

import { useEffect, useState } from "react";
import { Bell, ShieldAlert, CheckCircle2, Search, Filter } from "lucide-react";
import { API_URL } from "@/lib/api";

export default function AlertCenterPage() {
  const [alerts, setAlerts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchAlerts = () => {
    fetch(`${API_URL}/api/alerts`)
      .then(res => res.json())
      .then(data => {
        setAlerts(data);
        setLoading(false);
      })
      .catch(console.error);
  };

  useEffect(() => {
    fetchAlerts();
  }, []);

  const triggerPipeline = async () => {
    setLoading(true);
    try {
      await fetch(`${API_URL}/api/trigger-monitoring`, { method: "POST" });
      fetchAlerts();
    } catch (e) {
      console.error(e);
      setLoading(false);
    }
  };

  const markRead = async (id: number) => {
    try {
      await fetch(`${API_URL}/api/alerts/${id}/read`, { method: "POST" });
      setAlerts(alerts.map(a => a.id === id ? { ...a, is_read: true } : a));
    } catch (e) {
      console.error(e);
    }
  };

  if (loading && alerts.length === 0) {
    return (
      <div className="p-8 h-full flex items-center justify-center font-sans text-gray-500 animate-pulse">
        Loading Alert Center...
      </div>
    );
  }

  const unreadCount = alerts.filter(a => !a.is_read).length;

  return (
    <div className="h-full font-sans flex flex-col bg-[#0B1220]">
      <header className="p-8 border-b border-gray-800 bg-[#0F172A] flex justify-between items-center shrink-0">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white flex items-center gap-3">
            <Bell className="text-yellow-500" /> Alert Center
          </h1>
          <p className="text-gray-400 mt-1">Inbox for autonomously generated monitoring alerts.</p>
        </div>
        <div className="flex gap-4">
          <button 
            onClick={triggerPipeline}
            className="px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white font-medium rounded-lg transition shadow-lg shadow-purple-900/20"
          >
            Force Pipeline Run
          </button>
        </div>
      </header>

      <div className="flex-1 flex overflow-hidden">
        {/* Sidebar Filters */}
        <div className="w-64 border-r border-gray-800 bg-[#0F172A]/50 p-6 flex flex-col gap-2">
          <div className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">Inbox</div>
          <button className="flex items-center justify-between px-3 py-2 bg-blue-600/10 text-blue-400 rounded-lg w-full text-left font-medium border border-blue-900/50">
            <span>All Alerts</span>
            <span className="bg-blue-600 text-white text-xs px-2 py-0.5 rounded-full">{alerts.length}</span>
          </button>
          <button className="flex items-center justify-between px-3 py-2 text-gray-400 hover:text-gray-200 hover:bg-gray-800 rounded-lg w-full text-left">
            <span>Unread</span>
            {unreadCount > 0 && <span className="bg-red-500 text-white text-xs px-2 py-0.5 rounded-full">{unreadCount}</span>}
          </button>
          
          <div className="text-xs font-bold text-gray-500 uppercase tracking-wider mt-6 mb-2">Severity</div>
          <button className="flex items-center gap-2 px-3 py-2 text-gray-400 hover:text-gray-200 hover:bg-gray-800 rounded-lg w-full text-left">
            <div className="w-2 h-2 rounded-full bg-red-500"></div> Critical
          </button>
          <button className="flex items-center gap-2 px-3 py-2 text-gray-400 hover:text-gray-200 hover:bg-gray-800 rounded-lg w-full text-left">
            <div className="w-2 h-2 rounded-full bg-orange-500"></div> High Risk
          </button>
          <button className="flex items-center gap-2 px-3 py-2 text-gray-400 hover:text-gray-200 hover:bg-gray-800 rounded-lg w-full text-left">
            <div className="w-2 h-2 rounded-full bg-yellow-500"></div> Medium Risk
          </button>
        </div>

        {/* Alert List */}
        <div className="flex-1 overflow-y-auto p-6 bg-[#0B1220]">
          <div className="max-w-5xl mx-auto space-y-4">
            {alerts.length === 0 ? (
              <div className="text-center py-20">
                <ShieldAlert size={48} className="mx-auto text-gray-700 mb-4" />
                <h3 className="text-xl font-bold text-gray-400">No Alerts Generated</h3>
                <p className="text-gray-500 mt-2">The autonomous monitoring pipeline hasn't generated any alerts yet.</p>
              </div>
            ) : (
              alerts.map(alert => (
                <div 
                  key={alert.id} 
                  className={`p-5 rounded-xl border flex items-start gap-4 transition ${
                    alert.is_read 
                      ? 'bg-[#0F172A] border-gray-800 opacity-60' 
                      : 'bg-[#111827] border-gray-700 shadow-lg'
                  }`}
                >
                  <div className={`mt-1 shrink-0 w-3 h-3 rounded-full ${
                    alert.severity === 'Critical' ? 'bg-red-500 shadow-[0_0_10px_rgba(239,68,68,0.5)]' :
                    alert.severity === 'High Risk' ? 'bg-orange-500 shadow-[0_0_10px_rgba(249,115,22,0.5)]' :
                    'bg-yellow-500'
                  } ${alert.is_read ? 'opacity-50' : ''}`}></div>
                  
                  <div className="flex-1">
                    <div className="flex justify-between items-start mb-1">
                      <h3 className={`font-bold ${alert.is_read ? 'text-gray-400' : 'text-gray-100'}`}>
                        {alert.severity} Alert
                      </h3>
                      <span className="text-xs text-gray-500">
                        {new Date(alert.created_at).toLocaleString()}
                      </span>
                    </div>
                    <p className={`text-sm ${alert.is_read ? 'text-gray-500' : 'text-gray-300'}`}>
                      {alert.message}
                    </p>
                  </div>

                  {!alert.is_read && (
                    <button 
                      onClick={() => markRead(alert.id)}
                      className="px-3 py-1.5 text-xs font-medium text-gray-400 hover:text-white hover:bg-gray-800 border border-gray-700 rounded transition flex items-center gap-1"
                    >
                      <CheckCircle2 size={14} /> Mark Read
                    </button>
                  )}
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
