"use client";

import { useEffect, useState } from "react";
import { TrendingDown, AlertTriangle, Package, Activity, DollarSign } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { API_URL } from "@/lib/api";

export default function RevenueImpactPage() {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    fetch(`${API_URL}/api/revenue-impact`)
      .then(res => res.json())
      .then(setData)
      .catch(console.error);
  }, []);

  if (!data) {
    return (
      <div className="p-8 h-full flex items-center justify-center font-sans">
        <p className="text-gray-500 animate-pulse">Calculating Global Risk...</p>
      </div>
    );
  }

  const chartData = data.top_threats.map((t: any) => ({
    name: t.product.substring(0, 10) + '...',
    risk: t.revenue_at_risk,
    region: t.region
  }));

  return (
    <div className="p-8 h-full font-sans flex flex-col">
      <header className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight text-white flex items-center gap-3">
          <Activity className="text-red-500" /> Revenue Impact Engine
        </h1>
        <p className="text-gray-400 mt-1">Live quantification of demand drift risk across all active products.</p>
      </header>

      {/* KPIs */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-[#111827] border border-gray-800 p-6 rounded-xl flex items-center justify-between">
          <div>
            <p className="text-gray-400 text-sm font-bold uppercase tracking-wider mb-1">Total Revenue At Risk</p>
            <h2 className="text-4xl font-black text-red-500">
              ${data.total_revenue_at_risk.toLocaleString()}
            </h2>
          </div>
          <div className="h-12 w-12 rounded-full bg-red-900/20 flex items-center justify-center text-red-500">
            <DollarSign size={24} />
          </div>
        </div>

        <div className="bg-[#111827] border border-gray-800 p-6 rounded-xl flex items-center justify-between">
          <div>
            <p className="text-gray-400 text-sm font-bold uppercase tracking-wider mb-1">Products Impacted</p>
            <h2 className="text-4xl font-black text-orange-400">
              {data.products_impacted_count}
            </h2>
          </div>
          <div className="h-12 w-12 rounded-full bg-orange-900/20 flex items-center justify-center text-orange-400">
            <Package size={24} />
          </div>
        </div>
        
        <div className="bg-[#111827] border border-gray-800 p-6 rounded-xl flex items-center justify-between">
          <div>
            <p className="text-gray-400 text-sm font-bold uppercase tracking-wider mb-1">Regions Impacted</p>
            <h2 className="text-4xl font-black text-yellow-400">
              {data.regions_impacted_count}
            </h2>
          </div>
          <div className="h-12 w-12 rounded-full bg-yellow-900/20 flex items-center justify-center text-yellow-400">
            <AlertTriangle size={24} />
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 flex-1 min-h-0">
        {/* Table */}
        <div className="lg:col-span-2 bg-[#111827] border border-gray-800 rounded-xl flex flex-col overflow-hidden">
          <div className="p-4 border-b border-gray-800 bg-[#1E293B]">
            <h3 className="font-bold text-gray-200">Top Financial Threats</h3>
          </div>
          <div className="flex-1 overflow-y-auto p-4">
            <table className="w-full text-left">
              <thead>
                <tr className="text-gray-500 text-sm border-b border-gray-800">
                  <th className="pb-3 font-medium">Product</th>
                  <th className="pb-3 font-medium">Region</th>
                  <th className="pb-3 font-medium">Est. Loss (Units)</th>
                  <th className="pb-3 font-medium">Risk Category</th>
                  <th className="pb-3 font-medium text-right">Revenue at Risk</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-800/50">
                {data.top_threats.map((t: any) => (
                  <tr key={t.id} className="text-sm text-gray-300 hover:bg-gray-800/30 transition">
                    <td className="py-4 font-bold">{t.product}</td>
                    <td className="py-4">{t.region}</td>
                    <td className="py-4 text-gray-400">{t.demand_loss.toLocaleString()}</td>
                    <td className="py-4">
                      <span className={`px-2 py-1 rounded-full text-[10px] uppercase tracking-wider font-bold ${
                        t.risk_category === 'Critical' ? 'bg-red-900/40 text-red-400' : 
                        t.risk_category === 'High Risk' ? 'bg-orange-900/40 text-orange-400' :
                        'bg-yellow-900/40 text-yellow-400'
                      }`}>
                        {t.risk_category}
                      </span>
                    </td>
                    <td className="py-4 text-right font-mono text-red-400 font-bold">
                      ${t.revenue_at_risk.toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Chart */}
        <div className="bg-[#111827] border border-gray-800 rounded-xl flex flex-col p-6">
          <h3 className="font-bold text-gray-200 mb-6 flex items-center gap-2">
            <TrendingDown size={18} className="text-red-500" /> Risk Distribution
          </h3>
          <div className="flex-1 w-full min-h-[300px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} layout="vertical" margin={{ left: 20 }}>
                <XAxis type="number" hide />
                <YAxis dataKey="name" type="category" axisLine={false} tickLine={false} tick={{fill: '#9CA3AF', fontSize: 12}} />
                <Tooltip 
                  cursor={{fill: '#1f2937'}} 
                  contentStyle={{backgroundColor: '#111827', borderColor: '#374151', color: '#fff'}}
                  formatter={(value) => [`$${value}`, "Revenue at Risk"]}
                />
                <Bar dataKey="risk" fill="#ef4444" radius={[0, 4, 4, 0]} barSize={20} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
