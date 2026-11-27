'use client';
import { useEffect, useState } from 'react';
import { API_URL } from '@/lib/api';

export default function COODashboard() {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    fetch(`${API_URL}/api/dashboard/coo`)
      .then(res => res.json())
      .then(d => setData(d));
  }, []);

  if (!data) return <div className="animate-pulse">Loading COO Dashboard...</div>;

  return (
    <div className="max-w-6xl mx-auto animate-in fade-in slide-in-from-bottom-4 duration-700">
      <header className="mb-10">
        <h2 className="text-3xl font-light tracking-wide text-gray-200">Executive View <span className="font-bold text-white">/ COO</span></h2>
        <p className="text-gray-400 mt-2">Supply Chain & Inventory Logistics</p>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        <div className="bg-[#0a0a0a] border border-[#222] p-8 rounded-2xl relative overflow-hidden group">
          <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Supply Chain Risk Score</h3>
          <div className="flex items-baseline gap-2">
            <p className="text-5xl font-bold text-orange-400">{data.supply_chain_risk_score}</p>
            <span className="text-gray-500">/ 100</span>
          </div>
        </div>
        
        <div className="bg-[#0a0a0a] border border-[#222] p-8 rounded-2xl relative overflow-hidden">
          <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-2">Delayed Shipments</h3>
          <p className="text-5xl font-light text-yellow-400">{data.delayed_shipments}</p>
        </div>
      </div>

      <h3 className="text-xl font-medium mb-4 mt-12 text-gray-300">Critical Inventory Shortages</h3>
      <div className="bg-[#0a0a0a] border border-[#1a1a1a] rounded-xl overflow-hidden">
        <table className="w-full text-left">
          <thead className="bg-[#111] border-b border-[#222]">
            <tr>
              <th className="px-6 py-4 text-xs font-semibold text-gray-400 uppercase tracking-wider">Product</th>
              <th className="px-6 py-4 text-xs font-semibold text-gray-400 uppercase tracking-wider">Store Location</th>
              <th className="px-6 py-4 text-xs font-semibold text-gray-400 uppercase tracking-wider text-right">Current Stock</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#1a1a1a]">
            {data.inventory_shortages.map((i: any, idx: number) => (
              <tr key={idx} className="hover:bg-[#111] transition-colors">
                <td className="px-6 py-4 font-medium">{i.product}</td>
                <td className="px-6 py-4 text-gray-400">{i.store} ({i.region})</td>
                <td className="px-6 py-4 text-right">
                  <span className="px-3 py-1 bg-orange-500/10 text-orange-400 rounded-full text-sm border border-orange-500/20">{i.stock} Units</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
