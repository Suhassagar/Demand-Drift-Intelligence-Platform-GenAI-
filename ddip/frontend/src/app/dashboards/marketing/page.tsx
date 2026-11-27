'use client';
import { useEffect, useState } from 'react';
import { API_URL } from '@/lib/api';

export default function MarketingDashboard() {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    fetch(`${API_URL}/api/dashboard/marketing`)
      .then(res => res.json())
      .then(d => setData(d));
  }, []);

  if (!data) return <div className="animate-pulse">Loading Marketing Dashboard...</div>;

  return (
    <div className="max-w-6xl mx-auto animate-in fade-in slide-in-from-bottom-4 duration-700">
      <header className="mb-10">
        <h2 className="text-3xl font-light tracking-wide text-gray-200">Executive View <span className="font-bold text-white">/ Marketing</span></h2>
        <p className="text-gray-400 mt-2">Campaign Effectiveness & Demand Generation</p>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-[#0a0a0a] border border-[#222] p-8 rounded-2xl relative overflow-hidden group">
          <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Active Campaigns</h3>
          <p className="text-5xl font-bold text-white">{data.active_campaigns}</p>
        </div>
        
        <div className="bg-[#0a0a0a] border border-green-900/30 p-8 rounded-2xl relative overflow-hidden">
          <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Global Campaign ROI</h3>
          <p className="text-5xl font-light text-green-400">{data.campaign_roi}</p>
        </div>

        <div className="bg-[#0a0a0a] border border-red-900/30 p-8 rounded-2xl relative overflow-hidden">
          <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Promotions Failing</h3>
          <p className="text-5xl font-light text-red-500">{data.promotions_at_risk}</p>
        </div>
      </div>

      <div className="mt-12 bg-gradient-to-br from-indigo-500/10 to-purple-500/5 border border-indigo-500/20 p-8 rounded-2xl">
        <h3 className="text-indigo-300 text-sm font-medium uppercase tracking-wider mb-2">Top Performing Promotion</h3>
        <p className="text-2xl text-white font-medium">{data.top_performing_promo}</p>
        <p className="text-gray-400 mt-2">This promotion is currently offsetting demand drift in the West Coast region by a projected 18%.</p>
      </div>
    </div>
  );
}
