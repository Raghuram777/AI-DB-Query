import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import Layout from './components/Layout';
import QueryAnalysisPage from './pages/QueryAnalysisPage';
import ComparisonPage from './pages/ComparisonPage';
import LearningPage from './pages/LearningPage';

function App() {
  return (
    <AppProvider>
      <Layout>
        <Routes>
          <Route path="/" element={<QueryAnalysisPage />} />
          <Route path="/comparison" element={<ComparisonPage />} />
          <Route path="/learning" element={<LearningPage />} />
        </Routes>
      </Layout>
    </AppProvider>
  );
}

export default App;
