import { useState } from 'react';
import { Camera, Loader2, Award, Zap, Upload } from 'lucide-react';

const VisionEngine = () => {
  const [imageUrl, setImageUrl] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!imageUrl) return;

    setIsAnalyzing(true);
    setError(null);
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/v1/analyze_box", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ image_url: imageUrl }),
      });

      if (!response.ok) throw new Error("Błąd silnika wizyjnego.");
      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto mt-8">
      <div className="mb-8 border-b border-white/10 pb-4">
        <h2 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
          <Camera className="w-6 h-6 text-purple-500" /> Rarity Sticker Scanner (CNN)
        </h2>
        <p className="text-gray-400 text-sm mt-1">Głęboka analiza obrazu do wykrywania modyfikatorów rynkowych (Chase, Exclusive).</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        
        {/* PANEL KONTROLNY */}
        <div className="bg-black/30 backdrop-blur-xl border border-white/10 p-6 rounded-2xl shadow-xl h-fit">
          <h3 className="text-sm font-bold text-gray-300 mb-4">WPROWADŹ OBRAZ</h3>
          <form onSubmit={handleAnalyze} className="space-y-4">
            <div>
              <div className="relative">
                <Upload className="absolute left-3 top-3 w-5 h-5 text-gray-500" />
                <input 
                  type="text" 
                  value={imageUrl}
                  onChange={(e) => setImageUrl(e.target.value)}
                  placeholder="Link z aukcji..." 
                  className="w-full bg-white/5 border border-white/10 rounded-lg py-3 pl-10 pr-4 text-white focus:border-purple-500 outline-none transition-colors font-mono text-sm"
                />
              </div>
            </div>
            
            <button 
              type="submit" 
              disabled={isAnalyzing || !imageUrl}
              className="w-full py-3 bg-purple-600 hover:bg-purple-500 text-white font-bold rounded-lg transition flex justify-center items-center gap-2 disabled:opacity-50"
            >
              {isAnalyzing ? <Loader2 className="w-5 h-5 animate-spin" /> : 'ANALIZUJ RZADKOŚĆ'}
            </button>
          </form>

          {error && <div className="mt-4 p-3 bg-rose-500/10 text-rose-400 border border-rose-500/30 rounded-lg text-sm">{error}</div>}
        </div>

        {/* EKRAN WYNIKOWY */}
        <div className="bg-black/30 backdrop-blur-xl border border-white/10 rounded-2xl shadow-xl overflow-hidden flex flex-col relative">
          
          <div className="h-72 bg-black relative border-b border-white/10">
            {imageUrl ? (
              <img src={imageUrl} alt="Skanowany obiekt" className={`w-full h-full object-contain transition-all ${isAnalyzing ? 'opacity-30 blur-sm' : 'opacity-100'}`} />
            ) : (
              <div className="absolute inset-0 flex items-center justify-center text-gray-600 font-mono text-sm">Oczekuję na wsad...</div>
            )}
            
            {isAnalyzing && (
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="w-48 h-48 border-2 border-purple-500 rounded-full animate-ping opacity-20 absolute"></div>
                <div className="w-32 h-32 border border-purple-500 animate-pulse relative">
                   <div className="absolute top-0 left-0 w-4 h-4 border-t-2 border-l-2 border-purple-400"></div>
                   <div className="absolute bottom-0 right-0 w-4 h-4 border-b-2 border-r-2 border-purple-400"></div>
                </div>
              </div>
            )}
          </div>

          <div className="p-6 flex-1 bg-white/[0.02]">
            {isAnalyzing && <p className="text-purple-400 text-sm text-center mt-4 animate-pulse font-mono">Poszukiwanie markerów "Chase/Exclusive"...</p>}
            
            {result && (
              <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
                <div className="flex justify-between items-start mb-6">
                  <div>
                    <p className="text-[10px] text-gray-500 font-mono mb-1">WYKRYTA NAKLEJKA</p>
                    <div className={`text-3xl font-black flex items-center gap-2 ${result.color}`}>
                      {result.status === 'CHASE' && <Award className="w-8 h-8" />}
                      {result.status}
                    </div>
                  </div>
                  <div className="text-right flex gap-6">
                    <div>
                      <p className="text-[10px] text-gray-500 font-mono mb-1">MNOŻNIK FMV</p>
                      <p className={`text-2xl font-bold ${result.multiplier > 1.0 ? 'text-emerald-400' : 'text-gray-400'}`}>
                        x{result.multiplier.toFixed(2)}
                      </p>
                    </div>
                    <div>
                      <p className="text-[10px] text-gray-500 font-mono mb-1">PEWNOŚĆ AI</p>
                      <p className="text-2xl font-bold text-white">{result.confidence.toFixed(1)}%</p>
                    </div>
                  </div>
                </div>
                
                <div className="bg-black/50 border border-white/5 p-4 rounded-xl relative overflow-hidden">
                   <div className={`absolute top-0 left-0 w-1 h-full ${result.status === 'CHASE' ? 'bg-yellow-400' : result.status === 'SPECIAL_EDITION' ? 'bg-blue-400' : 'bg-gray-600'}`}></div>
                  <p className="text-xs text-gray-400 font-bold mb-2 flex items-center gap-2">
                    <Zap className="w-3 h-3" /> WNIOSEK ANALITYCZNY
                  </p>
                  <p className="text-sm text-gray-200 leading-relaxed pl-2">{result.message}</p>
                </div>
              </div>
            )}
          </div>

        </div>
      </div>
    </div>
  );
};

export default VisionEngine;