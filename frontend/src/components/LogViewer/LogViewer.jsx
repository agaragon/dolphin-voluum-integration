import React, { useState, useEffect } from 'react';
import { executionsAPI } from '../../services/api';
import './LogViewer.css';

function LogViewer({ pipelineId }) {
  const [executions, setExecutions] = useState([]);
  const [selectedExecution, setSelectedExecution] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadExecutions();
    const interval = setInterval(loadExecutions, 5000); // Refresh every 5 seconds
    return () => clearInterval(interval);
  }, [pipelineId]);

  const loadExecutions = async () => {
    try {
      const response = await executionsAPI.list(pipelineId);
      setExecutions(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Error loading executions:', error);
      setLoading(false);
    }
  };

  const handleExecutionClick = async (execution) => {
    try {
      const response = await executionsAPI.get(execution.id);
      setSelectedExecution(response.data);
    } catch (error) {
      console.error('Error loading execution details:', error);
    }
  };

  if (loading) {
    return <div className="log-viewer">Loading...</div>;
  }

  return (
    <div className="log-viewer">
      <h2>Execution Logs</h2>
      <div className="log-viewer-content">
        <div className="executions-list">
          <h3>Executions</h3>
          {executions.map(execution => (
            <div
              key={execution.id}
              className={`execution-item ${selectedExecution?.id === execution.id ? 'selected' : ''} ${execution.status}`}
              onClick={() => handleExecutionClick(execution)}
            >
              <div className="execution-header">
                <span className="execution-id">#{execution.id}</span>
                <span className={`status-badge ${execution.status}`}>
                  {execution.status}
                </span>
              </div>
              <div className="execution-meta">
                <span>{new Date(execution.started_at).toLocaleString()}</span>
                {execution.records_processed > 0 && (
                  <span>{execution.records_processed} records</span>
                )}
              </div>
            </div>
          ))}
        </div>

        <div className="log-details">
          {selectedExecution ? (
            <>
              <div className="log-header">
                <h3>Execution #{selectedExecution.id}</h3>
                <span className={`status-badge ${selectedExecution.status}`}>
                  {selectedExecution.status}
                </span>
              </div>
              <div className="log-meta">
                <p><strong>Started:</strong> {new Date(selectedExecution.started_at).toLocaleString()}</p>
                {selectedExecution.completed_at && (
                  <p><strong>Completed:</strong> {new Date(selectedExecution.completed_at).toLocaleString()}</p>
                )}
                <p><strong>Records Processed:</strong> {selectedExecution.records_processed}</p>
                {selectedExecution.error_message && (
                  <p className="error-message"><strong>Error:</strong> {selectedExecution.error_message}</p>
                )}
              </div>
              {selectedExecution.logs && (
                <div className="log-content">
                  <h4>Logs</h4>
                  <pre>{selectedExecution.logs}</pre>
                </div>
              )}
            </>
          ) : (
            <div className="empty-state">
              <p>Select an execution to view details</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default LogViewer;

