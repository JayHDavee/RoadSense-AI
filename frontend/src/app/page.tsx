"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

const ROLES = [
  {
    id: "engineer",
    label: "Field Engineer",
    icon: "🏗️",
    description: "Submit road quality tests & view assignments",
    href: "/dashboard/engineer",
    accent: "from-blue-600 to-indigo-600",
    border: "border-blue-200 dark:border-blue-800",
    bg: "hover:bg-blue-50 dark:hover:bg-blue-900/20",
  },
  {
    id: "contractor",
    label: "Contractor",
    icon: "🏢",
    description: "Track project compliance & submission status",
    href: "/dashboard/contractor",
    accent: "from-orange-500 to-amber-500",
    border: "border-orange-200 dark:border-orange-800",
    bg: "hover:bg-orange-50 dark:hover:bg-orange-900/20",
  },
  {
    id: "government",
    label: "Govt. Official",
    icon: "🏛️",
    description: "Oversight heatmap, alerts & PDF reports",
    href: "/dashboard/government",
    accent: "from-emerald-600 to-teal-600",
    border: "border-emerald-200 dark:border-emerald-800",
    bg: "hover:bg-emerald-50 dark:hover:bg-emerald-900/20",
  },
];

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [selectedRole, setSelectedRole] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !password) { setError("Please enter email and password."); return; }
    if (!selectedRole) { setError("Please select your role to continue."); return; }
    setError("");
    setLoading(true);
    const role = ROLES.find(r => r.id === selectedRole);
    setTimeout(() => router.push(role!.href), 800);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center p-4">
      
      {/* Background decorative circles */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-96 h-96 bg-blue-500/10 rounded-full blur-3xl" />
        <div className="absolute -bottom-40 -left-40 w-96 h-96 bg-emerald-500/10 rounded-full blur-3xl" />
      </div>

      <div className="w-full max-w-md relative">

        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-blue-500 to-indigo-600 shadow-xl mb-4">
            <span className="text-3xl">🛣️</span>
          </div>
          <h1 className="text-3xl font-bold text-white">RoadSense AI</h1>
          <p className="text-slate-400 mt-1 text-sm">Road Quality Monitoring System</p>
        </div>

        {/* Card */}
        <div className="bg-white/5 backdrop-blur-xl border border-white/10 rounded-2xl shadow-2xl p-8">
          
          <h2 className="text-white font-semibold text-lg mb-6">Sign in to your account</h2>

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-sm text-slate-400 mb-1.5">Email Address</label>
              <input
                type="email"
                value={email}
                onChange={e => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="w-full bg-white/10 border border-white/10 rounded-lg px-4 py-2.5 text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm transition"
              />
            </div>

            <div>
              <label className="block text-sm text-slate-400 mb-1.5">Password</label>
              <input
                type="password"
                value={password}
                onChange={e => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full bg-white/10 border border-white/10 rounded-lg px-4 py-2.5 text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm transition"
              />
            </div>

            {/* Role Selection */}
            <div>
              <label className="block text-sm text-slate-400 mb-2">Select Your Role</label>
              <div className="space-y-2">
                {ROLES.map(role => (
                  <button
                    key={role.id}
                    type="button"
                    onClick={() => setSelectedRole(role.id)}
                    className={`w-full flex items-center gap-3 p-3 rounded-lg border text-left transition cursor-pointer ${
                      selectedRole === role.id
                        ? `border-white/30 bg-white/15`
                        : `border-white/10 bg-white/5 hover:bg-white/10`
                    }`}
                  >
                    <span className="text-2xl">{role.icon}</span>
                    <div>
                      <p className="text-white text-sm font-medium">{role.label}</p>
                      <p className="text-slate-400 text-xs">{role.description}</p>
                    </div>
                    {selectedRole === role.id && (
                      <span className="ml-auto text-blue-400 text-lg">✓</span>
                    )}
                  </button>
                ))}
              </div>
            </div>

            {error && (
              <p className="text-red-400 text-xs bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2">
                {error}
              </p>
            )}

            <button
              type="submit"
              disabled={loading}
              className={`w-full py-3 rounded-lg font-semibold text-white text-sm transition shadow-lg ${
                loading
                  ? "bg-blue-500/50 cursor-not-allowed"
                  : "bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 active:scale-[0.98]"
              }`}
            >
              {loading ? "Signing in..." : "Sign In"}
            </button>
          </form>

          {/* Quick Access Links */}
          <div className="mt-6 pt-5 border-t border-white/10">
            <p className="text-slate-500 text-xs text-center mb-3">Or jump directly to a dashboard</p>
            <div className="flex gap-2 justify-center">
              {ROLES.map(role => (
                <button
                  key={role.id}
                  onClick={() => router.push(role.href)}
                  className={`flex-1 text-center py-2 px-2 rounded-lg bg-white/5 border border-white/10 hover:bg-white/10 transition`}
                  title={role.label}
                >
                  <div className="text-lg">{role.icon}</div>
                  <div className="text-xs text-slate-400 mt-0.5 truncate">{role.label.split(" ")[0]}</div>
                </button>
              ))}
            </div>
          </div>
        </div>

        <p className="text-center text-slate-600 text-xs mt-6">
          RoadSense AI · Powered by PostGIS, FastAPI & YOLOv8
        </p>
      </div>
    </div>
  );
}
