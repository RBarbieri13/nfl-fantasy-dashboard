import React from "react";
import "./App.css";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { TimelineDashboard } from "./components/TimelineDashboard";
import { DataTableDashboard } from "./components/DataTableDashboard";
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
          <Route path="/data" element={<DataTableDashboard />} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;