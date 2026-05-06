import { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Database, FileDown, TrendingUp, Award, DollarSign, Activity, AlertTriangle } from 'lucide-react';
// ❌ USUWAMY: import html2pdf from 'html2pdf.js';
// ✅ DODAJEMY NOWE:
import { toPng } from 'html-to-image';
import { jsPDF } from 'jspdf';

const DataWarehouse = () => {
  const [data, setData] = useState({ rolling_average: [], top_ranking: [], kpis: null });
  const [loading, setLoading] = useState(true);
  const [isExporting, setIsExporting] = useState(false);

  const fetchWarehouseData = () => {
    fetch("http://127.0.0.1:8000/api/v1/warehouse/reports")
      .then(res => res.json())
      .then(json => {
        setData(json);
        setLoading(false);
      })
      .catch(err => console.error("Błąd pobierania raportu", err));
  };

  useEffect(() => {
    fetchWarehouseData();
    const interval = setInterval(() => {
      fetchWarehouseData();
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  // 🚀 NOWA, NIEZAWODNA FUNKCJA EKSPORTU
  const handleExportPDF = async () => {
    setIsExporting(true);
    try {
      const element = document.getElementById('dashboard-content');
      
      // Krok 1: Robimy cyfrowe zdjęcie dashboardu (toPng radzi sobie z rozmyciami i SVG!)
      const dataUrl = await toPng(element, { 
        quality: 0.95, 
        backgroundColor: '#0f172a', // Utrzymujemy mroczny klimat
        pixelRatio: 2 // Ostre jak brzytwa teksty
      });

      // Krok 2: Pobieramy wymiary elementu na ekranie
      const pdfWidth = element.offsetWidth;
      const pdfHeight = element.offsetHeight;

      // Krok 3: Pakujemy zdjęcie do PDF-a dopasowanego idealnie do wymiarów
      const pdf = new jsPDF({
        orientation: pdfWidth > pdfHeight ? 'landscape' : 'portrait',
        unit: 'px',
        format: [pdfWidth, pdfHeight]
      });

      pdf.addImage(dataUrl, 'PNG', 0, 0, pdfWidth, pdfHeight);
      pdf.save('Executive_Report_Funko.pdf');

    } catch (err) {
      console.error("Krytyczny błąd generowania PDF:", err);
      alert("Nie udało się wygenerować raportu. Szczegóły w konsoli.");
    } finally {
      // Zawsze odblokowujemy przycisk, nawet jak wybuchnie
      setIsExporting(false);
    }
  };

  if (loading || !data.kpis) return <div className="text-white text-center mt-20 animate-pulse">Łączenie z Hurtownią Danych...</div>;

  return (
    <div className="max-w-6xl mx-auto mt-8">
      
      {/* HEADER */}
      <div className="flex justify-between items-center mb-8 border-b border-white/10 pb-4">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight flex items-center gap-3">
            <Database className="w-6 h-6 text-blue-500" /> 
            Executive Data Warehouse
            <span className="flex items-center gap-1 bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-[10px] px-2 py-1 rounded-full uppercase tracking-widest font-black">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                              
              </span>
              Live Sync
            </span>
          </h2>
          <p className="text-gray-400 text-sm mt-1">Strumieniowanie analiz SQL w czasie rzeczywistym.</p>
        </div>
        
        <button 
          onClick={handleExportPDF}
          disabled={isExporting}
          className="bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 rounded-lg font-bold flex items-center gap-2 transition disabled:opacity-50"
        >
          <FileDown className="w-5 h-5" /> 
          {isExporting ? 'GENEROWANIE PDF...' : 'POBIERZ RAPORT PDF'}
        </button>
      </div>

      <div id="dashboard-content" className="space-y-8 bg-black/90 p-4 rounded-xl">
        
        {/* KPI CARDS */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-black/40 border border-white/10 p-6 rounded-2xl flex items-center gap-4">
            <div className="p-4 bg-emerald-500/20 rounded-xl"><DollarSign className="w-8 h-8 text-emerald-400" /></div>
            <div>
              <p className="text-xs text-gray-500 font-bold tracking-wider">POTENCJAŁ ZYSKU (BUY)</p>
              <p className="text-3xl font-black text-white">${data.kpis.total_potential_profit.toFixed(2)}</p>
            </div>
          </div>
          <div className="bg-black/40 border border-white/10 p-6 rounded-2xl flex items-center gap-4">
            <div className="p-4 bg-blue-500/20 rounded-xl"><Activity className="w-8 h-8 text-blue-400" /></div>
            <div>
              <p className="text-xs text-gray-500 font-bold tracking-wider">PRZEANALIZOWANE AUKCJE</p>
              <p className="text-3xl font-black text-white">{data.kpis.total_scans}</p>
            </div>
          </div>
          <div className="bg-black/40 border border-white/10 p-6 rounded-2xl flex items-center gap-4">
            <div className="p-4 bg-rose-500/20 rounded-xl"><AlertTriangle className="w-8 h-8 text-rose-400" /></div>
            <div>
              <p className="text-xs text-gray-500 font-bold tracking-wider">WYKRYTE ANOMALIE</p>
              <p className="text-3xl font-black text-white">{data.kpis.total_anomalies}</p>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* WYKRES ŚREDNIEJ KROCZĄCEJ */}
          <div className="bg-black/30 border border-white/10 p-6 rounded-2xl h-[450px] flex flex-col">
            <h3 className="text-lg font-bold text-gray-200 mb-6 flex items-center gap-2">
              <TrendingUp className="w-5 h-5 text-emerald-400" /> Ostatnie Wahania Zysków
            </h3>
            <div className="flex-1 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.rolling_average}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                  <XAxis dataKey="time" stroke="#888" fontSize={12} tickMargin={10} />
                  <YAxis stroke="#888" fontSize={12} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#111', borderColor: '#333' }} 
                    itemStyle={{ color: '#fff' }}
                    formatter={(value) => ["$" + Number(value).toFixed(2)]} 
                  />
                  <Legend />
                  {/* 🛠️ FIX: Wyłączona animacja wykresu! PDF przestanie się dławić */}
                  <Line type="monotone" dataKey="expected_profit" stroke="#4b5563" strokeWidth={1} dot={true} name="Surowy Zysk ($)" isAnimationActive={false} />
                  <Line type="monotone" dataKey="rolling_avg" stroke="#10b981" strokeWidth={3} dot={false} name="Trend (Średnia)" isAnimationActive={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

{/* TABELA RANKINGOWA */}
          <div className="bg-black/30 border border-white/10 p-6 rounded-2xl h-[450px] overflow-hidden flex flex-col">
            <h3 className="text-lg font-bold text-gray-200 mb-6 flex items-center gap-2">
              <Award className="w-5 h-5 text-yellow-400" /> Najlepsze Okazje (Top 5 BUY)
            </h3>
            <div className="overflow-y-auto flex-1 pr-2 custom-scrollbar">
              <table className="w-full text-left text-sm text-gray-300">
                <thead className="text-xs text-gray-500 uppercase bg-black/50 sticky top-0 backdrop-blur-md">
                  <tr>
                    <th className="px-4 py-3">Status</th>
                    <th className="px-4 py-3 text-center">Rank</th>
                    <th className="px-4 py-3">Przedmiot</th>
                    <th className="px-4 py-3 text-right">Zysk</th>
                  </tr>
                </thead>
                <tbody>
                  {data.top_ranking.length === 0 ? (
                    <tr><td colSpan="4" className="text-center py-8 text-gray-500">Brak zapisanych okazji typu BUY.</td></tr>
                  ) : (
                    [...data.top_ranking]
                      .sort((a, b) => {
                        // 🚀 LOGIKA SORTOWANIA: Wymuszamy kolejność od najważniejszych naklejek
                        const getScore = (status) => {
                          if (!status) return 0;
                          if (status.includes('CHASE')) return 3;
                          if (status.includes('SPECIAL_EDITION')) return 2;
                          if (status.includes('HYPED')) return 1;
                          return 0;
                        };
                        
                        const scoreA = getScore(a.status);
                        const scoreB = getScore(b.status);
                        
                        // Jeśli mają różne statusy, wygrywa ten z wyższym priorytetem
                        if (scoreA !== scoreB) return scoreB - scoreA;
                        // Jeśli mają ten sam status (np. oba to CHASE), wygrywa ten z większym zyskiem
                        return b.expected_profit - a.expected_profit; 
                      })
                      .map((row, idx) => (
                      <tr key={idx} className="border-b border-white/5 hover:bg-white/5 transition">
                        <td className="px-4 py-3 font-bold">
                          <span className={`whitespace-nowrap px-2 py-1 rounded text-[10px] ${row.status.includes('BUY') ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' : 'bg-gray-500/20 text-gray-400 border border-gray-500/30'}`}>
                            {row.status}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-center">
                          {/* 🚀 LOGIKA ZNACZKÓW (Wykrzykniki dla rzadkości) */}
                          {row.status.includes('CHASE') ? (
                            <span className="text-yellow-400 font-black text-lg drop-shadow-[0_0_8px_rgba(250,204,21,0.8)]">!</span>
                          ) : row.status.includes('SPECIAL_EDITION') ? (
                            <span className="text-gray-300 font-black text-lg drop-shadow-[0_0_8px_rgba(209,213,219,0.8)]">!</span>
                          ) : (
                            <span className="text-yellow-400 font-bold text-sm">#{row.profit_rank}</span>
                          )}
                        </td>
                        <td className="px-4 py-3 truncate max-w-[200px]" title={row.matched_item}>{row.matched_item}</td>
                        <td className="px-4 py-3 text-right font-bold text-emerald-400">
                          +${row.expected_profit.toFixed(2)}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DataWarehouse;