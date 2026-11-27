'use client';
import { useEffect, useState } from 'react';
import { API_URL } from '@/lib/api';

export default function CEODashboard() {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    fetch(`${API_URL}/api/dashboard/ceo`)
      .then(res => res.json())
      .then(d => setData(d));
  }, []);

  if (!data) return <div className="animate-pulse">Loading CEO Dashboard...</div>;

  return (
    <div className="max-w-6xl mx-auto animate-in fade-in slide-in-from-bottom-4 duration-700">
      <header className="mb-10">
        <h2 className="text-3xl font-light tracking-wide text-gray-200">Executive View <span className="font-bold text-white">/ CEO</span></h2>
        <p className="text-gray-400 mt-2">Enterprise-wide Revenue Protection Status</p>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        <div className="bg-[#0a0a0a] border border-red-900/30 p-8 rounded-2xl relative overflow-hidden group">
          <div className="absolute inset-0 bg-gradient-to-br from-red-500/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
          <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Current Revenue At Risk</h3>
          <p className="text-5xl font-bold text-red-500">${data.total_revenue_at_risk.toLocaleString()}</p>
        </div>
        
        <div className="bg-[#0a0a0a] border border-[#222] p-8 rounded-2xl relative overflow-hidden">
          <div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/10 blur-3xl" />
          <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">90-Day Forecasted Loss</h3>
          <p className="text-5xl font-light text-blue-400">${data.forecasted_revenue_loss_90d.toLocaleString()}</p>
        </div>
      </div>

      <h3 className="text-xl font-medium mb-4 mt-12">Critical Active Threats</h3>
      <div className="bg-[#0a0a0a] border border-[#1a1a1a] rounded-xl overflow-hidden">
        <table className="w-full text-left">
          <thead className="bg-[#111] border-b border-[#222]">
            <tr>
              <th className="px-6 py-4 text-xs font-semibold text-gray-400 uppercase tracking-wider">Product</th>
              <th className="px-6 py-4 text-xs font-semibold text-gray-400 uppercase tracking-wider">Store</th>
              <th className="px-6 py-4 text-xs font-semibold text-gray-400 uppercase tracking-wider">Risk Level</th>
              <th className="px-6 py-4 text-xs font-semibold text-gray-400 uppercase tracking-wider text-right">Exposure</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#1a1a1a]">
            {data.critical_threats.map((t: any) => (
              <tr key={t.id} className="hover:bg-[#111] transition-colors">
                <td className="px-6 py-4 font-medium">{t.product}</td>
                <td className="px-6 py-4 text-gray-400">{t.store}</td>
                <td className="px-6 py-4">
                  <span className="px-2 py-1 bg-red-500/10 text-red-400 rounded text-xs border border-red-500/20">{t.risk_category}</span>
                </td>
                <td className="px-6 py-4 text-right font-mono text-gray-300">${t.revenue_at_risk.toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
