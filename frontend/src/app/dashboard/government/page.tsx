export default function GovernmentDashboard() {
  const alerts = [
    { id: "AST-8812", sector: "SG Highway Sec-3", risk: 90, reason: "Duplicate video detected. Distance drift > 50m.", color: "red" },
    { id: "AST-8815", sector: "SG Highway Sec-4", risk: 55, reason: "Contractor appealed result. Secondary review needed.", color: "yellow" },
    { id: "AST-8801", sector: "SG Highway Sec-1", risk: 12, reason: "Test passed. No anomalies detected.", color: "green" },
    { id: "AST-8803", sector: "SG Highway Sec-2", risk: 20, reason: "Test passed. GPS within 10m drift.", color: "green" },
    { id: "AST-8820", sector: "SG Highway Sec-5", risk: 78, reason: "Equipment not detected in video frames.", color: "red" },
  ];

  const riskColor = (risk: number) => {
    if (risk >= 70) return { bg: "bg-red-500", label: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300", border: "border-red-200 dark:border-red-800" };
    if (risk >= 40) return { bg: "bg-yellow-400", label: "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300", border: "border-yellow-200 dark:border-yellow-800" };
    return { bg: "bg-green-500", label: "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300", border: "border-green-200 dark:border-green-800" };
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 text-gray-800 dark:text-gray-100 font-sans">
      <header className="p-6 bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700">
        <div className="flex justify-between items-center max-w-7xl mx-auto">
          <div>
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Government Oversight Dashboard</h1>
            <p className="text-sm text-gray-500 mt-1">Real-time fraud alerts and road quality metrics — SG Highway, Ahmedabad</p>
          </div>
          <button className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition shadow-sm">
            Generate PDF Report
          </button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto p-6 space-y-8">

        {/* Stats Row */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-white dark:bg-gray-800 rounded-xl p-5 shadow-sm border border-gray-100 dark:border-gray-700 text-center">
            <p className="text-3xl font-bold text-gray-800 dark:text-white">30</p>
            <p className="text-xs text-gray-500 uppercase tracking-wider mt-1">Total Tests</p>
          </div>
          <div className="bg-white dark:bg-gray-800 rounded-xl p-5 shadow-sm border border-gray-100 dark:border-gray-700 text-center">
            <p className="text-3xl font-bold text-green-500">22</p>
            <p className="text-xs text-gray-500 uppercase tracking-wider mt-1">Passed</p>
          </div>
          <div className="bg-white dark:bg-gray-800 rounded-xl p-5 shadow-sm border border-gray-100 dark:border-gray-700 text-center">
            <p className="text-3xl font-bold text-red-500">10</p>
            <p className="text-xs text-gray-500 uppercase tracking-wider mt-1">Fraud Flags</p>
          </div>
          <div className="bg-white dark:bg-gray-800 rounded-xl p-5 shadow-sm border border-gray-100 dark:border-gray-700 text-center">
            <p className="text-3xl font-bold text-yellow-500">73%</p>
            <p className="text-xs text-gray-500 uppercase tracking-wider mt-1">Compliance Rate</p>
          </div>
        </div>

        {/* Risk Heatmap — Visual Representation */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 p-6">
          <h2 className="text-lg font-bold mb-1">SG Highway Risk Map</h2>
          <p className="text-sm text-gray-500 mb-6">Each block represents a road sector. Color indicates fraud risk level.</p>
          <div className="flex items-end gap-3 h-40">
            {alerts.map((a) => (
              <div key={a.id} className="flex flex-col items-center flex-1 gap-2">
                <span className="text-xs font-bold text-gray-500">{a.risk}%</span>
                <div
                  className={`w-full rounded-t-lg ${riskColor(a.risk).bg} transition-all`}
                  style={{ height: `${a.risk}%` }}
                  title={a.sector}
                />
                <span className="text-xs text-gray-500 text-center">{a.id}</span>
              </div>
            ))}
          </div>
          <div className="flex gap-4 mt-4 text-xs">
            <span className="flex items-center gap-1"><span className="w-3 h-3 rounded-full bg-green-500 inline-block" /> Low Risk (&lt;40%)</span>
            <span className="flex items-center gap-1"><span className="w-3 h-3 rounded-full bg-yellow-400 inline-block" /> Medium (40–70%)</span>
            <span className="flex items-center gap-1"><span className="w-3 h-3 rounded-full bg-red-500 inline-block" /> High Risk (&gt;70%)</span>
          </div>
        </div>

        {/* Alert List */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 p-6">
          <h2 className="text-lg font-bold mb-4 flex items-center gap-2">
            <span className="w-3 h-3 rounded-full bg-red-500 animate-pulse inline-block" />
            Alert Feed
          </h2>
          <div className="space-y-3">
            {alerts.map((a) => {
              const c = riskColor(a.risk);
              return (
                <div key={a.id} className={`flex items-center justify-between p-4 rounded-lg border ${c.border} bg-gray-50 dark:bg-gray-900/40`}>
                  <div>
                    <span className={`text-xs font-bold px-2 py-0.5 rounded-full mr-3 ${c.label}`}>Risk: {a.risk}%</span>
                    <span className="font-semibold">{a.sector}</span>
                    <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">{a.reason}</p>
                  </div>
                  <span className="text-xs text-gray-400 font-mono shrink-0 ml-4">{a.id}</span>
                </div>
              );
            })}
          </div>
        </div>

      </main>
    </div>
  );
}
