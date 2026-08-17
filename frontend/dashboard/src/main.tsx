import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter, Link, Route, Routes } from "react-router-dom";
import { FilingsPage } from "./features/filings/FilingsPage";
import { AlertsPage } from "./features/alerts/AlertsPage";
import { SearchPage } from "./features/search/SearchPage";
import "./shared/styles.css";

function App() {
  return (
    <BrowserRouter>
      <header className="header">
        <h1>LayoffLens</h1>
        <nav>
          <Link to="/">Filings</Link>
          <Link to="/search">Search</Link>
          <Link to="/alerts">Alerts</Link>
        </nav>
      </header>
      <main className="main">
        <Routes>
          <Route path="/" element={<FilingsPage />} />
          <Route path="/search" element={<SearchPage />} />
          <Route path="/alerts" element={<AlertsPage />} />
        </Routes>
      </main>
    </BrowserRouter>
  );
}

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
