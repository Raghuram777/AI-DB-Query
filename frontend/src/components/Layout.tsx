/**
 * Main layout component with navigation
 */

import React, { ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useApp } from '@/context/AppContext';
import { Search, BarChart3, BookOpen, Settings } from 'lucide-react';
import { cn } from '@/lib/utils';

interface LayoutProps {
  children: ReactNode;
}

export default function Layout({ children }: LayoutProps) {
  const location = useLocation();
  const { beginnerMode, setBeginnerMode } = useApp();

  const navItems = [
    { path: '/', label: 'Query Analysis', icon: Search },
    { path: '/comparison', label: 'Comparison', icon: BarChart3 },
    { path: '/learning', label: 'Learning Center', icon: BookOpen },
  ];

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            {/* Logo */}
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-primary-700 rounded-lg flex items-center justify-center">
                <span className="text-white text-xl font-bold">🔍</span>
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">
                  AI Query Optimizer
                </h1>
                <p className="text-xs text-gray-500">Database Performance Analysis</p>
              </div>
            </div>

            {/* Navigation */}
            <nav className="hidden md:flex space-x-1">
              {navItems.map((item) => {
                const Icon = item.icon;
                const isActive = location.pathname === item.path;
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={cn(
                      'flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors',
                      isActive
                        ? 'bg-primary-50 text-primary-700'
                        : 'text-gray-600 hover:bg-gray-100'
                    )}
                  >
                    <Icon className="w-4 h-4" />
                    <span className="font-medium">{item.label}</span>
                  </Link>
                );
              })}
            </nav>

            {/* Settings */}
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setBeginnerMode(!beginnerMode)}
                className={cn(
                  'flex items-center space-x-2 px-3 py-1.5 rounded-full text-sm font-medium transition-colors',
                  beginnerMode
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-200 text-gray-700'
                )}
                title="Toggle explanation mode"
              >
                <span>{beginnerMode ? '🎓 Beginner' : '⚡ Advanced'}</span>
              </button>
              <button className="p-2 text-gray-600 hover:bg-gray-100 rounded-lg">
                <Settings className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>

        {/* Mobile Navigation */}
        <div className="md:hidden border-t border-gray-200">
          <div className="flex justify-around py-2">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.path;
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={cn(
                    'flex flex-col items-center space-y-1 px-3 py-2 rounded-lg',
                    isActive
                      ? 'text-primary-700'
                      : 'text-gray-600'
                  )}
                >
                  <Icon className="w-5 h-5" />
                  <span className="text-xs font-medium">{item.label}</span>
                </Link>
              );
            })}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {children}
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 py-4">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <p className="text-center text-sm text-gray-500">
            AI Database Query Optimizer v1.0.0 | Built with React + FastAPI
          </p>
        </div>
      </footer>
    </div>
  );
}
