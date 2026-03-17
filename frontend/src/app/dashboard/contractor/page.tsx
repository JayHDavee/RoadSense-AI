export default function ContractorDashboard() {
  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 text-gray-800 dark:text-gray-100 p-8 font-sans">
      <header className="mb-8 flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-orange-600 dark:text-orange-400">Contractor Portal</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-2">Review your project test metrics and compliance status.</p>
        </div>
        <div className="text-right">
          <span className="inline-block bg-white dark:bg-gray-800 rounded-lg px-4 py-2 border border-gray-200 dark:border-gray-700 shadow-sm">
            <p className="text-xs text-gray-500 uppercase tracking-wide">Overall Rating</p>
            <p className="text-xl font-bold text-green-500">92% Compliance</p>
          </span>
        </div>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm p-6 border-l-4 border-l-blue-500">
          <h3 className="text-lg font-semibold mb-1">Total Projects</h3>
          <p className="text-3xl font-bold text-gray-700 dark:text-gray-300">4</p>
        </div>
        
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm p-6 border-l-4 border-l-green-500">
          <h3 className="text-lg font-semibold mb-1">Passed Stretches</h3>
          <p className="text-3xl font-bold text-gray-700 dark:text-gray-300">115</p>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm p-6 border-l-4 border-l-red-500">
          <h3 className="text-lg font-semibold mb-1">Failed/Flagged</h3>
          <p className="text-3xl font-bold text-gray-700 dark:text-gray-300">8</p>
        </div>
      </div>

      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-100 dark:border-gray-700 p-6">
         <h2 className="text-xl font-semibold mb-6">Recent Quality Submissions</h2>
         <div className="space-y-4">
            
            {/* Feedback Item 1 */}
            <div className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg border border-gray-100 dark:border-gray-600">
              <div>
                <h4 className="font-semibold">SG Highway Expansion - Phase 2</h4>
                <p className="text-sm text-gray-500 dark:text-gray-400">Tested on 2026-03-16 by Eng. Patel</p>
              </div>
              <div className="flex items-center gap-4">
                <span className="px-3 py-1 rounded-full bg-green-100 text-green-700 text-xs font-bold uppercase">Pass</span>
                <button className="text-sm text-blue-600 hover:text-blue-800 dark:text-blue-400">View Certificate</button>
              </div>
            </div>

            {/* Feedback Item 2 */}
            <div className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg border border-gray-100 dark:border-gray-600 cursor-pointer hover:bg-red-50 dark:hover:bg-red-900/10 transition">
              <div>
                <h4 className="font-semibold text-red-600 dark:text-red-400">SG Highway Expansion - Phase 1 (Core Test)</h4>
                <p className="text-sm text-gray-500 dark:text-gray-400">Tested on 2026-03-14 | Location Drift Detected</p>
              </div>
              <div className="flex items-center gap-4">
                <span className="px-3 py-1 rounded-full bg-red-100 text-red-700 text-xs font-bold uppercase">Failed (Flagged)</span>
                <button className="text-sm bg-red-600 text-white px-3 py-1 rounded hover:bg-red-700 transition">Appeal</button>
              </div>
            </div>

         </div>
      </div>
    </div>
  );
}
