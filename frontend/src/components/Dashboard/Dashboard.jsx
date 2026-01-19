import React, { useState, useEffect } from 'react';
import { pipelinesAPI, executionsAPI } from '../../services/api';
import { Link } from 'react-router-dom';
import './Dashboard.css';

function Dashboard() {
  const [pipelines, setPipelines] = useState([]);
  const [executions, setExecutions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 30000); // Refresh every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const loadData = async () => {
    try {
      const [pipelinesRes, executionsRes] = await Promise.all([
        pipelinesAPI.list(),
        executionsAPI.list(),
      ]);
      setPipelines(pipelinesRes.data);
      setExecutions(executionsRes.data.slice(0, 10)); // Latest 10
      setLoading(false);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
      setLoading(false);
    }
  };

  const handleExecute = async (pipelineId) => {
    try {
      await pipelinesAPI.execute(pipelineId);
      loadData();
    } catch (error) {
      alert('Error executing pipeline: ' + error.message);
    }
  };

  const handleToggle = async (pipelineId, enabled) => {
    try {
      if (enabled) {
        await pipelinesAPI.stop(pipelineId);
      } else {
        await pipelinesAPI.start(pipelineId);
      }
      loadData();
    } catch (error) {
      alert('Error toggling pipeline: ' + error.message);
    }
  };

  if (loading) {
    return <div className="dashboard">Loading...</div>;
  }

  const successCount = executions.filter(e => e.status === 'success').length;
  const failedCount = executions.filter(e => e.status === 'failed').length;
  const runningCount = executions.filter(e => e.status === 'running').length;

  return (
    <div className="dashboard">
      <h1>Dashboard</h1>
      
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Pipelines</h3>
          <p className="stat-value">{pipelines.length}</p>
        </div>
        <div className="stat-card">
          <h3>Active Pipelines</h3>
          <p className="stat-value">{pipelines.filter(p => p.enabled).length}</p>
        </div>
        <div className="stat-card success">
          <h3>Successful Executions</h3>
          <p className="stat-value">{successCount}</p>
        </div>
        <div className="stat-card error">
          <h3>Failed Executions</h3>
          <p className="stat-value">{failedCount}</p>
        </div>
      </div>

      <div className="dashboard-section">
        <h2>Pipelines</h2>
        <div className="pipelines-list">
          {pipelines.map(pipeline => (
            <div key={pipeline.id} className="pipeline-card">
              <div className="pipeline-header">
                <h3>{pipeline.name}</h3>
                <span className={`status-badge ${pipeline.enabled ? 'enabled' : 'disabled'}`}>
                  {pipeline.enabled ? 'Enabled' : 'Disabled'}
                </span>
              </div>
              <div className="pipeline-actions">
                <button onClick={() => handleToggle(pipeline.id, pipeline.enabled)}>
                  {pipeline.enabled ? 'Stop' : 'Start'}
                </button>
                <button onClick={() => handleExecute(pipeline.id)}>Execute Now</button>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="dashboard-section">
        <h2>Recent Executions</h2>
        <table className="executions-table">
          <thead>
            <tr>
              <th>Pipeline</th>
              <th>Status</th>
              <th>Records</th>
              <th>Started</th>
              <th>Completed</th>
            </tr>
          </thead>
          <tbody>
            {executions.map(execution => (
              <tr key={execution.id}>
                <td>
                  {pipelines.find(p => p.id === execution.pipeline_id)?.name || `Pipeline ${execution.pipeline_id}`}
                </td>
                <td>
                  <span className={`status-badge ${execution.status}`}>
                    {execution.status}
                  </span>
                </td>
                <td>{execution.records_processed}</td>
                <td>{new Date(execution.started_at).toLocaleString()}</td>
                <td>
                  {execution.completed_at
                    ? new Date(execution.completed_at).toLocaleString()
                    : '-'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Dashboard;

