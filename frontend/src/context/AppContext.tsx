/**
 * Application context for global state management
 */

import React, { createContext, useContext, useState, ReactNode } from 'react';

interface AppContextType {
  beginnerMode: boolean;
  setBeginnerMode: (value: boolean) => void;
  isLoading: boolean;
  setIsLoading: (value: boolean) => void;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export function AppProvider({ children }: { children: ReactNode }) {
  const [beginnerMode, setBeginnerMode] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  return (
    <AppContext.Provider
      value={{
        beginnerMode,
        setBeginnerMode,
        isLoading,
        setIsLoading,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const context = useContext(AppContext);
  if (context === undefined) {
    throw new Error('useApp must be used within AppProvider');
  }
  return context;
}
