import React, { useState } from 'react';
import MarketAnalysis from './MarketAnalysis';
import VisionEngine from './VisionEngine';
import { useArbitrageData } from './hooks/useArbitrageData';
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { 
  Activity, AlertTriangle, ArrowUpRight, Brain, 
  Shield, Zap, LayoutDashboard, Settings, 
  BarChart3, Search, Bell, ChevronDown, Package, Sliders,
  LogOut, Key, User,
  Database,
  RefreshCw // <-- 🚀 DODANO IMPORT IKONY ODŚWIEŻANIA
} from 'lucide-react';
import DataWarehouse from './DataWarehouse';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  
  // STANY DO DROPDOWNÓW
  const [isNotifOpen, setIsNotifOpen] = useState(false);
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  
  // 🚀 NOWY STAN DLA AGENTA EBAYA
  const [isSyncing, setIsSyncing] = useState(false);

  const { data, loading, error, stats, chartData, telemetry } = useArbitrageData();

  // 🚀 NOWA FUNKCJA WYZWALAJĄCA PIPELINE
  const handleTriggerSync = async () => {
    setIsSyncing(true);
    try {
      const response = await fetch("http://127.0.0.1:8000/api/v1/trigger_ebay_sync", {
        method: "POST"
      });
      if (response.ok) {
        console.log("🚀 Agent eBaya wyruszył na łowy!");
      } else {
        console.error("❌ Błąd przy uruchamianiu Agenta.");
      }
    } catch (err) {
      console.error("Błąd sieci:", err);
    } finally {
      // Wyłączamy kręciołek po 2 sekundach (zadanie i tak mieli się w tle na backendzie)
      setTimeout(() => setIsSyncing(false), 2000); 
    }
  };

  // --- WIDOK: LIVE RADAR ---

  // --- WIDOK: LIVE RADAR ---
  const renderDashboard = () => (
    <>
      {error && (
        <div className="mb-6 p-4 bg-rose-500/10 border border-rose-500/30 backdrop-blur-md flex items-center gap-3 rounded-xl shadow-lg animate-pulse">
          <AlertTriangle className="w-5 h-5 text-rose-500" />
          <span className="text-rose-400 text-sm font-medium">{error}</span>
        </div>
      )}

      <div className="flex justify-between items-end mb-8">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">Market Intelligence</h2>
          <p className="text-gray-400 text-sm mt-1">Real-time algorithmic detection for collectible Funko assets.</p>
        </div>
        <div className="text-right">
          <p className="text-[10px] text-gray-500 font-mono">LAST UPDATE</p>
          <p className="text-xs text-white font-mono">{new Date().toLocaleTimeString()}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6 mb-8">
        {[
          // 🛠️ FIX: Zabezpieczone stats?. przed crashem .toFixed()
          { label: "PROFIT POTENTIAL", value: `$${(stats?.totalProfit || 0).toFixed(2)}`, icon: ArrowUpRight, color: "text-emerald-400", bg: "bg-emerald-500/10", border: "border-emerald-500/20" },
          { label: "OPPORTUNITIES", value: stats?.buyOpportunities || 0, icon: Activity, color: "text-white", bg: "bg-white/5", border: "border-white/10" },
          { label: "ANALYZED FIGURES", value: stats?.totalAnalyzed || 0, icon: Package, color: "text-white", bg: "bg-white/5", border: "border-white/10" },
          { label: "SCAMS PREVENTED", value: stats?.anomaliesDetected || 0, icon: Shield, color: "text-rose-400", bg: "bg-rose-500/10", border: "border-rose-500/20" }
        ].map((kpi, i) => (
          <div key={i} className={`bg-black/30 backdrop-blur-xl border ${kpi.border} p-6 rounded-2xl shadow-xl transition-all hover:bg-black/40`}>
            <div className="flex justify-between items-start">
              <div>
                <p className="text-[10px] font-mono text-gray-500 uppercase">{kpi.label}</p>
                <p className={`text-3xl font-black mt-2 ${kpi.color}`}>{kpi.value}</p>
              </div>
              <div className={`p-2 rounded-lg ${kpi.bg}`}>
                <kpi.icon className={`w-5 h-5 ${kpi.color}`} />
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="xl:col-span-2 space-y-6">
          <div className="bg-black/30 backdrop-blur-xl border border-white/10 rounded-2xl p-6 shadow-xl h-72 flex flex-col">
            <div className="flex justify-between items-center mb-4">
              <h3 className="font-bold text-sm flex items-center gap-2">
                <Activity className="w-4 h-4 text-emerald-500" /> Funko Market Volatility Index
              </h3>
            </div>
            <div className="flex-1 w-full">
              <ResponsiveContainer width="100%" height="100%">
                {/* 🛠️ FIX: Pusta tablica domyślnie, jeśli chartData nie istnieje */}
                <AreaChart data={chartData || []}>
                  <defs>
                    <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10b981" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#10b981" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <XAxis dataKey="time" stroke="#374151" fontSize={10} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ backgroundColor: '#000', border: '1px solid #333', borderRadius: '8px' }} />
                  <Area type="monotone" dataKey="value" stroke="#10b981" strokeWidth={2} fillOpacity={1} fill="url(#colorValue)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="bg-black/30 backdrop-blur-xl border border-white/10 rounded-2xl shadow-xl overflow-hidden">
            <div className="p-5 border-b border-white/5 bg-white/[0.02] flex justify-between items-center">
              <h3 className="font-bold text-sm">Live Order Flow</h3>
              <span className="text-[10px] font-mono text-emerald-500 bg-emerald-500/10 px-2 py-1 rounded border border-emerald-500/20">
                REAL-TIME SYNC
              </span>
            </div>
            <div className="p-2">
              {loading ? (
                <div className="p-4 text-center text-sm text-gray-500">Initializing Engine...</div>
              ) : (
                /* 🛠️ FIX: data?.map zabezpiecza przed brakiem tablicy danych */
                (data || []).map((item) => (
                  <div 
                    key={item.id || Math.random()} 
                    className={`m-2 p-3 rounded-xl transition-all flex items-center justify-between border ${
                      item.status?.includes('BUY') 
                      ? 'bg-emerald-500/5 border-emerald-500/30 shadow-[0_0_15px_rgba(16,185,129,0.05)]' 
                      : item.status?.includes('ANOMALY')
                      ? 'bg-rose-500/5 border-rose-500/30'
                      : 'bg-white/5 border-white/5 hover:bg-white/10'
                    }`}
                  >
                    <div className="flex-1 flex items-center gap-4">
                      <div className="w-12 h-12 rounded-lg bg-black/50 border border-white/10 flex-shrink-0 relative overflow-hidden group">
                        <img 
                          src={item.image || 'https://placehold.co/100x100/111111/444444?text=POP'} 
                          alt="Funko Asset" 
                          className="w-full h-full object-cover opacity-80 group-hover:opacity-100 group-hover:scale-110 transition-all duration-300"
                          onError={(e) => { e.target.src = 'https://placehold.co/100x100/111111/444444?text=POP' }}
                        />
                      </div>
                      <div className="flex-1">
                        <h4 className="font-bold text-sm text-white truncate max-w-xs" title={item.matched_item || 'Unknown'}>{item.matched_item || 'Unknown'}</h4>
                        <div className="flex items-center gap-6 mt-1">
                          <span className="text-[11px] text-gray-400 font-mono">ASK: <span className="text-white">${item.asking_price || 0}</span></span>
                          <span className="text-[11px] text-gray-400 font-mono">FMV: <span className="text-white">${item.predicted_fmv || 0}</span></span>
                          
                          {/* 🚀 NOWOŚĆ: WYŚWIETLANIE WYNIKU YOLO Z ODPOWIEDNIMI KOLORAMI */}
                          <span className="text-[11px] font-mono">
                            STICKER: 
                            {item.yolo_status === 'CHASE' ? (
                              <span className="ml-1 text-yellow-400 font-bold bg-yellow-400/10 px-1 rounded">CHASE</span>
                            ) : item.yolo_status === 'SPECIAL_EDITION' ? (
                              <span className="ml-1 text-gray-300 font-bold bg-gray-500/20 px-1 rounded">SPECIAL EDITION</span>
                            ) : (
                              <span className="ml-1 text-gray-500">NONE</span>
                            )}
                          </span>
                        </div>
                      </div>
                    </div>

                    <div className="text-right flex flex-col items-end gap-1.5 min-w-[100px]">
                      <span className={`px-2.5 py-1 rounded text-[10px] font-black tracking-wider whitespace-nowrap ${
                        item.status?.includes('BUY') ? 'bg-emerald-500 text-black shadow-[0_0_10px_rgba(16,185,129,0.5)]' :
                        item.status?.includes('ANOMALY') ? 'bg-rose-500 text-white' : 'bg-gray-700 text-gray-300'
                      }`}>
                        {item.status || 'UNKNOWN'}
                      </span>
                      <span className={`text-sm font-bold ${(item.expected_profit || 0) > 0 ? 'text-emerald-400' : 'text-gray-500'}`}>
                        {(item.expected_profit || 0) > 0 ? '+' : ''}${(item.expected_profit || 0).toFixed(2)}
                      </span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        <div className="bg-black/30 backdrop-blur-xl border border-white/10 rounded-2xl p-6 shadow-xl h-fit sticky top-6">
          <h3 className="font-bold text-sm border-b border-white/5 pb-4 mb-5 flex items-center gap-2">
            <Brain className="w-4 h-4 text-purple-400" />
            ML Pipeline Telemetry
          </h3>
          <div className="space-y-6">
            {[
              // 🛠️ FIX: Zabezpieczone telemetry?. przed crashem
              { 
                name: "NLP Entity Resolution", 
                value: telemetry?.nlp || 0, 
                color: "bg-purple-500", 
                desc: "Title → Funko DB ID mapping",
                tooltip: "Tłumaczy potoczny język aukcji (np. OOB, literówki) na oficjalne rekordy z bazy PostgreSQL przy użyciu TF-IDF. Procent oznacza poziom pewności dopasowania."
              },
              { 
                name: "K-Means Clustering", 
                value: telemetry?.kmeans || 0, 
                color: "bg-blue-500", 
                desc: "Grail / Standard Segmentation",
                tooltip: "Algorytm nienadzorowany, grupujący rynek na 'śmieci', rynek standardowy i 'Graale'. Procent wskazuje odległość ostatniej figurki od centrum jej klastra."
              },
              { 
                name: "RF Price Prediction", 
                value: telemetry?.rf || 0, 
                color: "bg-teal-500", 
                desc: "FMV Accuracy within ±3%",
                tooltip: "Random Forest przewidujący wartość rynkową (FMV) na podstawie m.in. stanu i franczyzy. Procent to wskaźnik precyzji (R² Score) modelu."
              },
              { 
                name: "Isolation Forest", 
                value: telemetry?.isolation || 0, 
                color: "bg-rose-500", 
                desc: "Counterfeit & Scam prevention",
                tooltip: "Wykrywanie anomalii. Jeśli ktoś wystawia figurkę wartą $500 za $15, algorytm flaguje to jako SCAM. Procent to wskaźnik 'normalności'."
              }
            ].map((stat, i) => (
              <div key={i} className="group relative cursor-help pb-1">
                <div className="absolute top-full right-0 mt-2 w-64 p-4 bg-[#0a0a0a] border border-gray-700 rounded-xl shadow-[0_10px_40px_rgba(0,0,0,1)] opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-[9999] pointer-events-none">
                  <p className="text-xs text-gray-400 leading-relaxed font-sans">
                    <strong className="text-white block mb-2">{stat.name}</strong>
                    {stat.tooltip}
                  </p>
                </div>

                <div className="flex justify-between text-xs mb-2">
                  <span className="font-bold text-gray-300 group-hover:text-white transition-colors border-b border-dashed border-gray-600 group-hover:border-white">
                    {stat.name}
                  </span>
                  <span className="font-mono text-gray-400">{stat.value}%</span>
                </div>
                <div className="w-full bg-white/5 rounded-full h-1.5 mb-2 overflow-hidden border border-white/5">
                  <div 
                    className={`${stat.color} h-1.5 rounded-full transition-all duration-1000 shadow-[0_0_10px_currentColor]`} 
                    style={{ width: `${stat.value}%` }}
                  ></div>
                </div>
                <p className="text-[10px] text-gray-500 font-mono">{stat.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </>
  );

  const renderAnalytics = () => (
    <div className="max-w-4xl mx-auto mt-8">
      <div className="mb-8 border-b border-white/10 pb-4">
        <h2 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
          <BarChart3 className="w-6 h-6 text-emerald-500" /> Market Analytics
        </h2>
        <p className="text-gray-400 text-sm mt-1">Manualny skaner ofert z wyceną AI i weryfikacją Google Trends.</p>
      </div>
      
      <MarketAnalysis />
    </div>
  );

  const renderSettings = () => (
    <div className="max-w-2xl mx-auto mt-8">
      <div className="mb-8 border-b border-white/10 pb-4">
        <h2 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
          <Sliders className="w-6 h-6 text-emerald-500" /> System Configuration
        </h2>
        <p className="text-gray-400 text-sm mt-1">Manage ML thresholds and automated execution scripts.</p>
      </div>

      <div className="bg-black/30 backdrop-blur-xl border border-white/10 rounded-2xl p-6 shadow-xl space-y-6">
        <div className="flex items-center justify-between p-4 bg-white/5 rounded-xl border border-white/5">
          <div>
            <h4 className="text-sm font-bold text-white">Algorithmic Auto-Execution</h4>
            <p className="text-xs text-gray-400 mt-1">Automatically place bids when expected ROI &gt; 25%</p>
          </div>
          <div className="w-12 h-6 bg-emerald-500 rounded-full relative cursor-pointer opacity-50 hover:opacity-100 transition">
            <div className="w-5 h-5 bg-white rounded-full absolute right-0.5 top-0.5 shadow-sm"></div>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div 
      className="flex h-screen overflow-hidden text-gray-200 selection:bg-emerald-500 selection:text-black"
      onClick={() => {
        if(isNotifOpen) setIsNotifOpen(false);
        if(isProfileOpen) setIsProfileOpen(false);
      }}
    >
      {/* SIDEBAR */}
      <aside className="w-64 bg-black/40 backdrop-blur-2xl border-r border-white/5 flex flex-col z-20 shadow-2xl">
        <div className="h-16 flex items-center px-6 border-b border-white/5 bg-white/[0.02]">
          <div className="w-9 h-9 rounded-xl overflow-hidden border border-emerald-500/30 shadow-[0_0_15px_rgba(16,185,129,0.2)] bg-black/50 flex-shrink-0">
            <img 
              src="/images/logo-funko.png" 
              alt="FP Logo" 
              className="w-full h-full object-cover"
              onError={(e) => { e.target.src = 'https://placehold.co/100x100/10b981/000000?text=FP' }}
            />
          </div>
          <div className="ml-3">
            <h1 className="text-xs font-black tracking-widest text-white">ARBITRAGE</h1>
            <p className="text-[10px] text-emerald-400 font-mono tracking-wider">ML ENGINE 2.1</p>
          </div>
        </div>

        <nav className="p-4 flex-1 space-y-1">
          <div className="text-[10px] font-mono text-gray-500 mb-2 px-2 uppercase">Main Menu</div>
          {[
            { id: 'dashboard', icon: LayoutDashboard, label: 'Live Radar' },
            { id: 'analytics', icon: BarChart3, label: 'Market Analytics' },
            { id: 'vision', icon: Zap, label: 'Vision Engine' },
            { id: 'warehouse', icon: Database, label: 'Data Warehouse' },
          ].map(item => (
            <button
              key={item.id}
              onClick={(e) => { e.stopPropagation(); setActiveTab(item.id); }}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-all duration-300 ${
                activeTab === item.id 
                ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 shadow-[0_0_10px_rgba(16,185,129,0.1)]' 
                : 'text-gray-400 hover:text-white hover:bg-white/5 border border-transparent'
              }`}
            >
              <item.icon className="w-4 h-4" />
              {item.label}
            </button>
          ))}
        </nav>

        <div className="p-4 border-t border-white/5 bg-black/20">
          <div className="flex items-center gap-3 px-2">
            <div className="relative flex h-3 w-3">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-500 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
            </div>
            <div>
              <p className="text-[10px] text-gray-400 font-mono">System Status</p>
              <p className="text-xs font-bold text-emerald-400">ONLINE & SYNCED</p>
            </div>
          </div>
        </div>
      </aside>

      {/* MAIN WORKSPACE */}
      <div className="flex-1 flex flex-col relative z-10">
        
        {/* TOP NAVBAR */}
        <header className="h-16 bg-black/30 backdrop-blur-xl border-b border-white/5 flex items-center justify-between px-8 z-30 relative">
          
          <div className="flex items-center bg-black/40 border border-white/10 rounded-lg px-3 py-1.5 w-96 focus-within:border-emerald-500/50 transition-colors">
            <Search className="w-4 h-4 text-gray-500" />
            <input 
              type="text" 
              placeholder="Search Funko ID, Auction Name or Hash..." 
              className="bg-transparent border-none outline-none text-xs text-white ml-2 w-full placeholder-gray-600 focus:ring-0"
            />
          </div>

          <div className="flex items-center gap-6">
            
            {/* 🚀 NOWOŚĆ: PRZYCISK EBAY AGENTA */}
            <button
              onClick={handleTriggerSync}
              disabled={isSyncing}
              className={`flex items-center gap-2 px-4 py-1.5 rounded-lg text-xs font-bold border transition-all ${
                isSyncing
                  ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500/50 cursor-wait'
                  : 'bg-white/5 text-gray-300 border-white/10 hover:bg-white/10 hover:text-white'
              }`}
            >
              <RefreshCw className={`w-4 h-4 ${isSyncing ? 'animate-spin' : ''}`} />
              {isSyncing ? 'SKANOWANIE RYNKU...' : 'RUN EBAY AGENT'}
            </button>

            {/* NOTIFICATIONS DROPDOWN */}
            <div className="relative">
              <button 
                onClick={(e) => { e.stopPropagation(); setIsNotifOpen(!isNotifOpen); setIsProfileOpen(false); }}
                className={`relative transition-colors ${isNotifOpen ? 'text-white' : 'text-gray-400 hover:text-white'}`}
              >
                <Bell className="w-5 h-5" />
                <span className="absolute -top-1 -right-1 w-2.5 h-2.5 bg-rose-500 rounded-full border border-black"></span>
              </button>

              {isNotifOpen && (
                <div 
                  className="absolute right-0 mt-6 w-80 bg-black/90 backdrop-blur-3xl border border-white/10 rounded-xl shadow-2xl overflow-hidden origin-top-right animate-in fade-in zoom-in-95 duration-200"
                  onClick={(e) => e.stopPropagation()}
                >
                  <div className="p-3 border-b border-white/5 bg-white/[0.02]">
                    <h4 className="text-xs font-bold text-white uppercase tracking-wider">System Alerts</h4>
                  </div>
                  <div className="max-h-80 overflow-y-auto">
                    <div className="p-4 border-b border-white/5 hover:bg-white/5 cursor-pointer transition-colors group">
                      <div className="flex gap-3">
                        <div className="mt-0.5 p-1.5 bg-emerald-500/10 rounded-lg h-fit"><Zap className="w-4 h-4 text-emerald-400" /></div>
                        <div>
                          <p className="text-sm text-white font-semibold group-hover:text-emerald-400 transition-colors">High ROI Detected</p>
                          <p className="text-xs text-gray-400 mt-1 leading-relaxed">Spider-Man #03 passing threshold (+$44.00 profit). Awaiting execution.</p>
                          <p className="text-[10px] text-emerald-500/70 font-mono mt-2">2 MINS AGO</p>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div className="p-3 text-center bg-white/[0.02] cursor-pointer hover:bg-white/5 transition-colors border-t border-white/5">
                    <span className="text-[11px] font-semibold text-emerald-400">Mark all as read</span>
                  </div>
                </div>
              )}
            </div>

            {/* PROFILE DROPDOWN */}
            <div className="relative pl-6 border-l border-white/10">
              <div 
                onClick={(e) => { e.stopPropagation(); setIsProfileOpen(!isProfileOpen); setIsNotifOpen(false); }}
                className="flex items-center gap-3 cursor-pointer group"
              >
                <div className={`w-8 h-8 rounded-full overflow-hidden border transition-colors ${isProfileOpen ? 'border-emerald-500' : 'border-white/20 group-hover:border-emerald-500/50'} bg-gray-800`}>
                  <img 
                    src="/images/admin-avatar.png" 
                    alt="Admin Avatar" 
                    className="w-full h-full object-cover"
                    onError={(e) => { e.target.src = 'https://placehold.co/100x100/374151/ffffff?text=AD' }}
                  />
                </div>
                <div>
                  <p className="text-xs font-bold text-white group-hover:text-emerald-400 transition-colors">Admin</p>
                  <p className="text-[10px] text-gray-400 font-mono">Kodland.Engine</p>
                </div>
                <ChevronDown className={`w-4 h-4 transition-all duration-200 ${isProfileOpen ? 'text-white rotate-180' : 'text-gray-500 group-hover:text-white'}`} />
              </div>

              {isProfileOpen && (
                <div 
                  className="absolute right-0 mt-6 w-56 bg-black/90 backdrop-blur-3xl border border-white/10 rounded-xl shadow-2xl overflow-hidden origin-top-right animate-in fade-in zoom-in-95 duration-200"
                  onClick={(e) => e.stopPropagation()}
                >
                  <div className="p-4 border-b border-white/5 bg-white/[0.02]">
                    <p className="text-sm text-white font-bold">Admin User</p>
                    <p className="text-[10px] text-gray-400 font-mono mt-1">admin@kodland.org</p>
                  </div>
                  <div className="p-2 flex flex-col gap-1">
                    <button className="flex items-center gap-3 w-full text-left px-3 py-2 rounded-lg text-xs font-medium text-gray-300 hover:text-white hover:bg-white/10 transition-colors">
                      <User className="w-4 h-4 text-gray-400" />
                      My Profile
                    </button>
                    <button className="flex items-center gap-3 w-full text-left px-3 py-2 rounded-lg text-xs font-medium text-gray-300 hover:text-white hover:bg-white/10 transition-colors">
                      <Key className="w-4 h-4 text-gray-400" />
                      API Keys
                    </button>
                  </div>
                  <div className="h-px bg-white/5 w-full"></div>
                  <div className="p-2">
                    <button className="flex items-center gap-3 w-full text-left px-3 py-2 rounded-lg text-xs font-bold text-rose-500 hover:text-rose-400 hover:bg-rose-500/10 transition-colors">
                      <LogOut className="w-4 h-4" />
                      Wyloguj się
                    </button>
                  </div>
                </div>
              )}
            </div>

          </div>
        </header>

        {/* CONTENT AREA */}
        <main className="flex-1 overflow-y-auto p-8 relative">
          {activeTab === 'dashboard' && renderDashboard()}
          {activeTab === 'analytics' && renderAnalytics()}
          {activeTab === 'vision' && <VisionEngine />} 
          {activeTab === 'warehouse' && <DataWarehouse />}
        </main>
      </div>
    </div>
  );
}