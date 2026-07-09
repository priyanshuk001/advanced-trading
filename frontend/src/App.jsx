/**
 * Main App with Routing
 */

import React from 'react';
import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { LayoutDashboard, Radio, BarChart3 } from 'lucide-react';
import clsx from 'clsx';

import Dashboard from './pages/Dashboard';
import LiveSignals from './pages/LiveSignals';
import Backtest from './pages/Backtest';

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-dark-950 flex">
        {/* Sidebar */}
        <Sidebar />

        {/* Main Content */}
        <div className="flex-1">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/live" element={<LiveSignals />} />
            <Route path="/backtest" element={<Backtest />} />
          </Routes>
        </div>
      </div>

      <Toaster
        position="top-right"
        toastOptions={{
          duration: 3000,
          style: {
            background: '#1e293b',
            color: '#f1f5f9',
            border: '1px solid #334155',
          },
          success: {
            iconTheme: { primary: '#10b981', secondary: '#f1f5f9' },
          },
          error: {
            iconTheme: { primary: '#ef4444', secondary: '#f1f5f9' },
          },
        }}
      />
    </BrowserRouter>
  );
}

function Sidebar() {
  const links = [
    { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
    { to: '/live', icon: Radio, label: 'Live Signals' },
    { to: '/backtest', icon: BarChart3, label: 'Backtest' },
  ];

  return (
    <aside className="w-64 bg-dark-900 border-r border-dark-800 flex flex-col">
      <div className="p-6 border-b border-dark-800">
        <h1 className="text-xl font-bold text-dark-50">Pattern System</h1>
        <p className="text-xs text-dark-400 mt-1">NSE/BSE Analysis</p>
      </div>

      <nav className="flex-1 p-4 space-y-2">
        {links.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-4 py-3 rounded-lg transition-all',
                isActive
                  ? 'bg-blue-600 text-white'
                  : 'text-dark-400 hover:bg-dark-800 hover:text-dark-200'
              )
            }
          >
            <Icon className="w-5 h-5" />
            <span className="font-medium">{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-dark-800 text-xs text-dark-500">
        <p>Production v2.0</p>
        <p className="mt-1">© 2025 Pattern Engine</p>
      </div>
    </aside>
  );
}
