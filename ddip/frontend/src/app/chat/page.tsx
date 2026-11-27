"use client";

import { useState } from "react";
import { MessageSquare, Send, Sparkles, User } from "lucide-react";
import { API_URL } from "@/lib/api";

export default function ChatCopilotPage() {
  const [messages, setMessages] = useState([
    { role: "ai", content: "Hello! I am DDIP Copilot. I'm connected to the active database. Ask me about current business threats, revenue at risk, or recommendations." }
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const sendMessage = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = { role: "user", content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    try {
      const res = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage.content })
      });
      const data = await res.json();
      setMessages(prev => [...prev, { role: "ai", content: data.response }]);
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, { role: "ai", content: "Error connecting to AI Copilot." }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="h-full flex flex-col bg-[#0B1220] font-sans">
      <header className="p-6 border-b border-gray-800 bg-[#0F172A] flex justify-between items-center shrink-0">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
            <Sparkles className="text-blue-500" /> AI Copilot
          </h1>
          <p className="text-gray-400 text-sm mt-1">Enterprise Decision Intelligence Assistant</p>
        </div>
      </header>

      <div className="flex-1 overflow-y-auto p-8 space-y-6">
        {messages.map((msg, idx) => (
          <div key={idx} className={`flex gap-4 max-w-4xl ${msg.role === 'ai' ? 'mr-auto' : 'ml-auto flex-row-reverse'}`}>
            <div className={`w-10 h-10 shrink-0 rounded-full flex items-center justify-center ${
              msg.role === 'ai' ? 'bg-blue-600/20 text-blue-400' : 'bg-gray-700 text-gray-300'
            }`}>
              {msg.role === 'ai' ? <Sparkles size={18} /> : <User size={18} />}
            </div>
            <div className={`p-4 rounded-2xl ${
              msg.role === 'ai' ? 'bg-[#1E293B] border border-gray-800 text-gray-200' : 'bg-blue-600 text-white'
            }`}>
              <p className="whitespace-pre-wrap text-sm leading-relaxed">{msg.content}</p>
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex gap-4 max-w-4xl mr-auto">
            <div className="w-10 h-10 shrink-0 rounded-full flex items-center justify-center bg-blue-600/20 text-blue-400">
              <Sparkles size={18} />
            </div>
            <div className="p-4 rounded-2xl bg-[#1E293B] border border-gray-800 flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-gray-500 animate-bounce"></div>
              <div className="w-2 h-2 rounded-full bg-gray-500 animate-bounce delay-75"></div>
              <div className="w-2 h-2 rounded-full bg-gray-500 animate-bounce delay-150"></div>
            </div>
          </div>
        )}
      </div>

      <div className="p-6 shrink-0 bg-[#0F172A] border-t border-gray-800">
        <form onSubmit={sendMessage} className="max-w-4xl mx-auto relative">
          <input 
            type="text" 
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about revenue risks, product threats, or recommendations..." 
            className="w-full bg-[#1E293B] border border-gray-700 rounded-full py-4 pl-6 pr-14 text-white focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition"
          />
          <button 
            type="submit"
            disabled={!input.trim() || isLoading}
            className="absolute right-2 top-2 bottom-2 w-10 bg-blue-600 hover:bg-blue-500 disabled:bg-gray-700 text-white rounded-full flex items-center justify-center transition"
          >
            <Send size={16} className={input.trim() && !isLoading ? 'ml-1' : ''} />
          </button>
        </form>
        <div className="max-w-4xl mx-auto mt-4 flex gap-3 flex-wrap">
          <button type="button" onClick={() => setInput("What is our total revenue at risk?")} className="text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-1.5 rounded-full transition border border-gray-700">What is our total revenue at risk?</button>
          <button type="button" onClick={() => setInput("Which product has the highest risk?")} className="text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-1.5 rounded-full transition border border-gray-700">Which product has the highest risk?</button>
          <button type="button" onClick={() => setInput("Summarize the top 3 critical threats.")} className="text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-1.5 rounded-full transition border border-gray-700">Summarize the top 3 critical threats.</button>
        </div>
      </div>
    </div>
  );
}
