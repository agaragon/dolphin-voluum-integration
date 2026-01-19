import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link, Navigate } from 'react-router-dom';
import Dashboard from './components/Dashboard/Dashboard';
import SourceConfig from './components/SourceConfig/SourceConfig';
import TransformEditor from './components/TransformEditor/TransformEditor';
import DestinationConfig from './components/DestinationConfig/DestinationConfig';
import PipelineBuilder from './components/PipelineBuilder/PipelineBuilder';
import LogViewer from './components/LogViewer/LogViewer';
import './App.css';

function App() {
  return (
    <Router>
      <div className="app">
        <nav className="navbar">
          <div className="nav-container">
            <Link to="/" className="nav-logo">
              ETL Platform
            </Link>
            <div className="nav-menu">
              <Link to="/" className="nav-link">Dashboard</Link>
              <Link to="/sources" className="nav-link">Sources</Link>
              <Link to="/transformations" className="nav-link">Transformations</Link>
              <Link to="/destinations" className="nav-link">Destinations</Link>
              <Link to="/pipelines" className="nav-link">Pipelines</Link>
              <Link to="/logs" className="nav-link">Logs</Link>
            </div>
          </div>
        </nav>
        
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/sources" element={<SourceConfig />} />
            <Route path="/transformations" element={<TransformEditor />} />
            <Route path="/destinations" element={<DestinationConfig />} />
            <Route path="/pipelines" element={<PipelineBuilder />} />
            <Route path="/logs" element={<LogViewer pipelineId={null} />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;

