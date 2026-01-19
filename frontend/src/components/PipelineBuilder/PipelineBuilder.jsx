import React, { useState, useEffect, useCallback } from 'react';
import ReactFlow, {
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  MarkerType,
} from 'reactflow';
import 'reactflow/dist/style.css';
import { pipelinesAPI, sourcesAPI, transformationsAPI, destinationsAPI } from '../../services/api';
import './PipelineBuilder.css';

function PipelineBuilder() {
  const [pipelines, setPipelines] = useState([]);
  const [sources, setSources] = useState([]);
  const [transformations, setTransformations] = useState([]);
  const [destinations, setDestinations] = useState([]);
  const [selectedPipeline, setSelectedPipeline] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    source_id: '',
    destination_id: '',
    schedule_config: { expression: '*/5 * * * *', timezone: 'UTC' },
    enabled: false,
    transformations: [],
  });

  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);

  useEffect(() => {
    loadData();
  }, []);

  useEffect(() => {
    if (selectedPipeline) {
      loadPipelineFlow(selectedPipeline.id);
    }
  }, [selectedPipeline]);

  const loadData = async () => {
    try {
      const [pipelinesRes, sourcesRes, transformsRes, destsRes] = await Promise.all([
        pipelinesAPI.list(),
        sourcesAPI.list(),
        transformationsAPI.list(),
        destinationsAPI.list(),
      ]);
      setPipelines(pipelinesRes.data);
      setSources(sourcesRes.data);
      setTransformations(transformsRes.data);
      setDestinations(destsRes.data);
    } catch (error) {
      console.error('Error loading data:', error);
    }
  };

  const loadPipelineFlow = async (pipelineId) => {
    try {
      const response = await pipelinesAPI.getFlow(pipelineId);
      const flow = response.data;
      
      const flowNodes = flow.nodes.map(node => ({
        id: node.id,
        type: 'default',
        data: { label: node.data.label, ...node.data },
        position: node.position,
      }));
      
      const flowEdges = flow.edges.map(edge => ({
        id: edge.id,
        source: edge.source,
        target: edge.target,
        markerEnd: { type: MarkerType.ArrowClosed },
      }));
      
      setNodes(flowNodes);
      setEdges(flowEdges);
    } catch (error) {
      console.error('Error loading pipeline flow:', error);
    }
  };

  const handlePipelineSelect = (pipeline) => {
    setSelectedPipeline(pipeline);
    setFormData({
      name: pipeline.name,
      source_id: pipeline.source_id,
      destination_id: pipeline.destination_id,
      schedule_config: pipeline.schedule_config || { expression: '*/5 * * * *', timezone: 'UTC' },
      enabled: pipeline.enabled,
      transformations: pipeline.pipeline_transformations?.map(pt => ({
        transformation_id: pt.transformation_id,
        order: pt.order,
      })) || [],
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const data = {
        ...formData,
        source_id: parseInt(formData.source_id),
        destination_id: parseInt(formData.destination_id),
        transformations: formData.transformations.map((t, idx) => ({
          transformation_id: t.transformation_id,
          order: t.order || idx + 1,
        })),
      };

      if (selectedPipeline) {
        await pipelinesAPI.update(selectedPipeline.id, data);
      } else {
        await pipelinesAPI.create(data);
      }
      setShowForm(false);
      setSelectedPipeline(null);
      loadData();
    } catch (error) {
      alert('Error saving pipeline: ' + error.message);
    }
  };

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this pipeline?')) return;
    try {
      await pipelinesAPI.delete(id);
      if (selectedPipeline?.id === id) {
        setSelectedPipeline(null);
        setNodes([]);
        setEdges([]);
      }
      loadData();
    } catch (error) {
      alert('Error deleting pipeline: ' + error.message);
    }
  };

  const onConnect = useCallback(
    (params) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  return (
    <div className="pipeline-builder">
      <div className="page-header">
        <h1>Pipeline Builder</h1>
        <button onClick={() => {
          setShowForm(!showForm);
          if (!showForm) {
            setSelectedPipeline(null);
            setFormData({
              name: '',
              source_id: '',
              destination_id: '',
              schedule_config: { expression: '*/5 * * * *', timezone: 'UTC' },
              enabled: false,
              transformations: [],
            });
          }
        }}>
          {showForm ? 'Cancel' : 'New Pipeline'}
        </button>
      </div>

      <div className="pipeline-builder-content">
        <div className="pipeline-sidebar">
          <h2>Pipelines</h2>
          <div className="pipelines-list">
            {pipelines.map(pipeline => (
              <div
                key={pipeline.id}
                className={`pipeline-item ${selectedPipeline?.id === pipeline.id ? 'selected' : ''}`}
                onClick={() => handlePipelineSelect(pipeline)}
              >
                <h3>{pipeline.name}</h3>
                <span className={`status-badge ${pipeline.enabled ? 'enabled' : 'disabled'}`}>
                  {pipeline.enabled ? 'Enabled' : 'Disabled'}
                </span>
                <button
                  className="delete-btn-small"
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDelete(pipeline.id);
                  }}
                >
                  Delete
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="pipeline-main">
          {showForm ? (
            <form className="pipeline-form" onSubmit={handleSubmit}>
              <h2>{selectedPipeline ? 'Edit' : 'Create'} Pipeline</h2>
              
              <div className="form-group">
                <label>Name</label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required
                />
              </div>

              <div className="form-group">
                <label>Source</label>
                <select
                  value={formData.source_id}
                  onChange={(e) => setFormData({ ...formData, source_id: e.target.value })}
                  required
                >
                  <option value="">Select a source</option>
                  {sources.map(source => (
                    <option key={source.id} value={source.id}>{source.name}</option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Destination</label>
                <select
                  value={formData.destination_id}
                  onChange={(e) => setFormData({ ...formData, destination_id: e.target.value })}
                  required
                >
                  <option value="">Select a destination</option>
                  {destinations.map(dest => (
                    <option key={dest.id} value={dest.id}>{dest.name}</option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Cron Expression</label>
                <input
                  type="text"
                  value={formData.schedule_config.expression}
                  onChange={(e) => setFormData({
                    ...formData,
                    schedule_config: { ...formData.schedule_config, expression: e.target.value }
                  })}
                  placeholder="*/5 * * * *"
                  required
                />
                <small>Format: minute hour day month day_of_week (e.g., */5 * * * * for every 5 minutes)</small>
              </div>

              <div className="form-group">
                <label>
                  <input
                    type="checkbox"
                    checked={formData.enabled}
                    onChange={(e) => setFormData({ ...formData, enabled: e.target.checked })}
                  />
                  Enable Pipeline
                </label>
              </div>

              <div className="form-actions">
                <button type="submit">Save</button>
                <button type="button" onClick={() => {
                  setShowForm(false);
                  setSelectedPipeline(null);
                }}>Cancel</button>
              </div>
            </form>
          ) : selectedPipeline ? (
            <div className="flow-container">
              <ReactFlow
                nodes={nodes}
                edges={edges}
                onNodesChange={onNodesChange}
                onEdgesChange={onEdgesChange}
                onConnect={onConnect}
                fitView
              >
                <Controls />
                <MiniMap />
                <Background variant="dots" gap={12} size={1} />
              </ReactFlow>
            </div>
          ) : (
            <div className="empty-state">
              <p>Select a pipeline to view its flow, or create a new one.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default PipelineBuilder;

