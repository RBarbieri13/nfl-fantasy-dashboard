import React from "react";
import "./App.css";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { TimelineDashboard } from "./components/TimelineDashboard";
import { ComprehensiveDraftPrep } from "./components/ComprehensiveDraftPrep";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { TopNav } from "./components/TopNav";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000,
      cacheTime: 10 * 60 * 1000,
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <TopNav />
        <Routes>
          <Route path="/" element={<TimelineDashboard />} />
          <Route path="/draft-prep" element={<ComprehensiveDraftPrep />} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;