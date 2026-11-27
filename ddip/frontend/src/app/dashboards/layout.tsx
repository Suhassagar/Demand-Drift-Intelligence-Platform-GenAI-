import Link from 'next/link';

export default function DashboardsLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex h-screen bg-[#050505] text-white">
      {/* Sidebar Navigation */}
      <aside className="w-64 bg-[#0a0a0a] border-r border-[#1a1a1a] flex flex-col p-6">
        <h1 className="text-2xl font-bold tracking-tight mb-12 bg-gradient-to-r from-blue-400 to-indigo-500 bg-clip-text text-transparent">
          Command Center
        </h1>
        
        <nav className="space-y-4">
          <Link href="/dashboards/ceo" className="block px-4 py-3 rounded-lg bg-[#111] hover:bg-[#1a1a1a] border border-[#222] transition-all">
            <span className="font-medium">CEO View</span>
            <p className="text-xs text-gray-400 mt-1">High-level financial risk</p>
          </Link>
          
          <Link href="/dashboards/coo" className="block px-4 py-3 rounded-lg bg-[#111] hover:bg-[#1a1a1a] border border-[#222] transition-all">
            <span className="font-medium">COO View</span>
            <p className="text-xs text-gray-400 mt-1">Supply chain & logistics</p>
          </Link>

          <Link href="/dashboards/marketing" className="block px-4 py-3 rounded-lg bg-[#111] hover:bg-[#1a1a1a] border border-[#222] transition-all">
            <span className="font-medium">Marketing View</span>
            <p className="text-xs text-gray-400 mt-1">Campaign ROI tracking</p>
          </Link>
          
          <Link href="/dashboards/war-room" className="block px-4 py-3 rounded-lg bg-indigo-900/20 hover:bg-indigo-900/40 border border-indigo-500/30 transition-all mt-6">
            <span className="font-medium text-indigo-400">War Room (Swarm)</span>
            <p className="text-xs text-gray-400 mt-1">Multi-Agent Debate</p>
          </Link>
        </nav>
        
        <div className="mt-auto">
          <Link href="/" className="text-sm text-gray-500 hover:text-white transition-colors">
            ← Back to Main App
          </Link>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 overflow-y-auto p-10 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-[#111] via-[#050505] to-[#050505]">
        {children}
      </main>
    </div>
  );
}
