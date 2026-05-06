import React, { useState } from 'react';
import { Search, Loader2, ArrowRight, ChevronLeft } from 'lucide-react';

const MarketAnalysis = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [variants, setVariants] = useState([]);
  const [selectedVariant, setSelectedVariant] = useState(null);
  
  // Stany ładowania i wyników
  const [isSearching, setIsSearching] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [userAskingPrice, setUserAskingPrice] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  // ETAP 1: Szukanie wariantów w internecie
  const handleSearchVariants = async (e) => {
    e.preventDefault();
    if (!searchQuery) return;

    setIsSearching(true);
    setError(null);
    setVariants([]);
    setSelectedVariant(null);
    setResult(null);

    try {
      const response = await fetch(`http://127.0.0.1:8000/api/v1/search_variants?q=${encodeURIComponent(searchQuery)}`);
      if (!response.ok) throw new Error("Błąd podczas pobierania wariantów.");
      
      const data = await response.json();
      if (data.variants.length === 0) throw new Error("Nie znaleziono takich figurek.");
      setVariants(data.variants);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsSearching(false);
    }
  };

  // ETAP 2: Dokładna analiza ML dla wybranego wariantu
  const handleAnalyze = async () => {
    if (!selectedVariant || !userAskingPrice) return;

    setIsAnalyzing(true);
    setError(null);
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/v1/evaluate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: selectedVariant.title,
          price: parseFloat(userAskingPrice)
        }),
      });

      if (!response.ok) throw new Error("Błąd silnika AI podczas wyceny.");
      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const resetSearch = () => {
    setSelectedVariant(null);
    setResult(null);
    setUserAskingPrice('');
  };

  return (
    <div className="bg-black/30 backdrop-blur-xl border border-white/10 p-6 rounded-2xl shadow-xl font-mono text-gray-200">
      
      {error && (
        <div className="mb-6 p-4 bg-rose-500/10 border border-rose-500/30 text-rose-400 rounded-lg">
          BŁĄD: {error}
        </div>
      )}

      {/* WIDOK 1: WYSZUKIWANIE WARIANTÓW */}
      {!selectedVariant && (
        <div>
          <form onSubmit={handleSearchVariants} className="flex gap-4 mb-6">
            <div className="flex-1 relative">
              <Search className="absolute left-3 top-3 w-5 h-5 text-gray-500" />
              <input 
                type="text" 
                placeholder="Wpisz ogólną nazwę (np. Venom, Black Panther)..." 
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full bg-white/5 border border-white/10 rounded-lg py-3 pl-10 pr-4 text-white focus:border-emerald-500 outline-none transition-colors"
              />
            </div>
            <button 
              type="submit" 
              disabled={isSearching}
              className="px-6 py-3 bg-emerald-500 hover:bg-emerald-400 text-black font-bold rounded-lg transition flex items-center gap-2 disabled:opacity-50"
            >
              {isSearching ? <Loader2 className="w-5 h-5 animate-spin" /> : 'ZNAJDŹ WARIANTY'}
            </button>
          </form>

          {variants.length > 0 && (
            <div className="space-y-3">
              <p className="text-sm text-gray-400 mb-4">Znaleziono kilka opcji. Wybierz tę, którą chcesz przeanalizować:</p>
              {variants.map((v, i) => (
                <div 
                  key={i} 
                  onClick={() => setSelectedVariant(v)}
                  className="flex items-center gap-4 p-3 bg-white/5 border border-white/10 rounded-xl hover:border-emerald-500 hover:bg-emerald-500/5 cursor-pointer transition"
                >
                  <img src={v.thumbnail} alt={v.title} className="w-12 h-12 rounded object-cover border border-white/10" />
                  <div className="flex-1">
                    <h4 className="text-sm font-bold text-white line-clamp-1">{v.title}</h4>
                    <p className="text-xs text-gray-500">Rynkowa cena referencyjna: ${v.price}</p>
                  </div>
                  <ArrowRight className="w-5 h-5 text-gray-600" />
                </div>
              ))}
              <div className="mt-4 text-center">
                <button onClick={() => setVariants([])} className="text-xs text-gray-500 hover:text-white underline">
                  Nie ma tu mojej figurki? Spróbuj wpisać dokładniejszą nazwę.
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {/* WIDOK 2: EWALUACJA WYBRANEGO WARIANTU */}
      {selectedVariant && !result && (
        <div className="animate-in fade-in slide-in-from-right-4 duration-300">
          <button onClick={resetSearch} className="flex items-center gap-2 text-sm text-gray-400 hover:text-white mb-6 transition">
            <ChevronLeft className="w-4 h-4" /> Wróć do wyników
          </button>
          
          <div className="flex items-center gap-6 p-6 bg-white/5 border border-white/10 rounded-xl mb-6">
            <img src={selectedVariant.thumbnail} alt="Selected" className="w-24 h-24 rounded-lg object-cover border border-white/20" />
            <div>
              <p className="text-xs text-emerald-500 font-bold mb-1">WYBRANY CEL:</p>
              <h3 className="text-lg font-bold text-white">{selectedVariant.title}</h3>
            </div>
          </div>

          <div className="flex gap-4 items-end">
            <div className="flex-1">
              <label className="block text-xs text-gray-400 mb-2">ZA ILE MOŻESZ TO KUPIĆ? (Cena Ask):</label>
              <div className="relative">
                <span className="absolute left-3 top-3 text-gray-500">$</span>
                <input 
                  type="number" 
                  value={userAskingPrice}
                  onChange={(e) => setUserAskingPrice(e.target.value)}
                  className="w-full bg-white/5 border border-white/10 rounded-lg py-3 pl-8 pr-4 text-white text-lg font-bold focus:border-emerald-500 outline-none"
                  placeholder="0.00"
                />
              </div>
            </div>
            <button 
              onClick={handleAnalyze}
              disabled={isAnalyzing || !userAskingPrice}
              className="px-8 py-3 bg-emerald-500 hover:bg-emerald-400 text-black font-bold rounded-lg transition flex items-center gap-2 disabled:opacity-50 h-[50px]"
            >
              {isAnalyzing ? <Loader2 className="w-5 h-5 animate-spin" /> : 'GENERUJ RAPORT AI'}
            </button>
          </div>
        </div>
      )}

      {/* WIDOK 3: WYNIK KOŃCOWY */}
      {result && (
        <div className="animate-in fade-in zoom-in-95 duration-300">
          <button onClick={resetSearch} className="flex items-center gap-2 text-sm text-gray-400 hover:text-white mb-6 transition">
            <ChevronLeft className="w-4 h-4" /> Skanuj nową figurkę
          </button>

          <div className="flex flex-col md:flex-row gap-6 bg-[#0a0a0a] p-6 rounded-xl border border-white/10 shadow-2xl relative overflow-hidden">
            <div className="absolute top-0 left-0 w-1 h-full bg-emerald-500"></div>
            
            <div className="w-32 h-32 flex-shrink-0 bg-black rounded-xl border border-white/10 overflow-hidden">
              <img src={result.image} alt="Funko" className="w-full h-full object-cover" />
            </div>

            <div className="flex-1">
              <h3 className="text-xl font-bold text-white mb-4">{result.matched_item}</h3>
              
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="bg-white/5 p-3 rounded-lg border border-white/5">
                  <p className="text-[10px] text-gray-500 mb-1">CENA OFERTOWA</p>
                  <p className="text-xl font-bold text-white">${result.asking_price.toFixed(2)}</p>
                </div>
                <div className="bg-white/5 p-3 rounded-lg border border-emerald-500/30">
                  <p className="text-[10px] text-emerald-500/70 mb-1">SZACUNKOWE FMV</p>
                  <p className="text-xl font-bold text-emerald-400">${result.predicted_fmv.toFixed(2)}</p>
                </div>
                <div className="bg-white/5 p-3 rounded-lg border border-white/5">
                  <p className="text-[10px] text-gray-500 mb-1">TREND</p>
                  <p className="text-sm font-bold text-yellow-500 mt-1">{result.momentum_status}</p>
                </div>
                <div className="bg-white/5 p-3 rounded-lg border border-white/5">
                  <p className="text-[10px] text-gray-500 mb-1">PEWNOŚĆ AI</p>
                  <p className="text-sm font-bold text-white mt-1">{result.confidence}%</p>
                </div>
              </div>
            </div>

            <div className="w-full md:w-48 flex flex-col justify-center items-center p-4 bg-white/5 rounded-xl border border-white/10">
              <p className="text-[10px] text-gray-500 mb-2">REKOMENDACJA SYSTEMU</p>
              <div className={`text-2xl font-black mb-2 ${result.status.includes('BUY') ? 'text-emerald-500' : 'text-rose-500'}`}>
                {result.status}
              </div>
              <p className="text-[10px] text-gray-500 mb-1">OCZEKIWANY ZYSK</p>
              <div className={`text-xl font-bold ${result.expected_profit > 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                {result.expected_profit > 0 ? '+' : ''}${result.expected_profit.toFixed(2)}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MarketAnalysis;