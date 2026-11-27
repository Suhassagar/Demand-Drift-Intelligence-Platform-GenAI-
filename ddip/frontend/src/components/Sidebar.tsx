"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, FileSearch, Package, TrendingUp, MessageSquare, BookOpen, Settings, Bell } from "lucide-react";

export default function Sidebar() {
  const pathname = usePathname();
  
  const routes = [
    { name: "Executive Dashboard", path: "/", icon: LayoutDashboard },
    { name: "Alert Center", path: "/alerts", icon: Bell },
    { name: "Investigation Center", path: "/investigations", icon: FileSearch },
    { name: "Product Intelligence", path: "/products", icon: Package },
    { name: "Revenue Impact", path: "/revenue", icon: TrendingUp },
    { name: "AI Chat Analyst", path: "/chat", icon: MessageSquare },
    { name: "Knowledge Base", path: "/knowledge", icon: BookOpen },
  ];

  return (
    <div className="w-64 bg-[#0F172A] border-r border-gray-800 h-screen flex flex-col flex-shrink-0">
      <div className="p-6">
        <h1 className="text-xl font-black text-white tracking-tight flex items-center gap-2">
          <div className="w-8 h-8 bg-blue-600 rounded flex items-center justify-center text-white">
            <TrendingUp size={18} />
          </div>
          DDIP
        </h1>
        <p className="text-xs text-gray-500 mt-1 uppercase font-semibold tracking-wider">Enterprise Intelligence</p>
      </div>
      
      <nav className="flex-1 px-4 mt-6 space-y-2">
        {routes.map((route) => {
          const isActive = pathname === route.path;
          const Icon = route.icon;
          return (
            <Link 
              key={route.path} 
              href={route.path}
              className={`flex items-center gap-3 px-4 py-3 rounded-xl transition-colors ${
                isActive 
                  ? "bg-blue-600/10 text-blue-400 font-medium border border-blue-900/50" 
                  : "text-gray-400 hover:text-gray-200 hover:bg-gray-800/50"
              }`}
            >
              <Icon size={18} />
              <span className="text-sm">{route.name}</span>
            </Link>
          )
        })}
      </nav>
      
      <div className="p-4 border-t border-gray-800">
        <button className="flex items-center gap-3 px-4 py-3 text-gray-400 hover:text-gray-200 w-full text-left">
          <Settings size={18} />
          <span className="text-sm">Settings</span>
        </button>
      </div>
    </div>
  );
}
