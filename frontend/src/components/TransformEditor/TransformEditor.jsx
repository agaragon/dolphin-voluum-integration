import React, { useState, useEffect } from 'react';
import Editor from '@monaco-editor/react';
import { transformationsAPI } from '../../services/api';
import './TransformEditor.css';

function TransformEditor() {
  const [transformations, setTransformations] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingTransform, setEditingTransform] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    type: 'mapping',
    config: {},
    script_code: '',
  });

  useEffect(() => {
    loadTransformations();
  }, []);

  const loadTransformations = async () => {
    try {
      const response = await transformationsAPI.list();
      setTransformations(response.data);
    } catch (error) {
      console.error('Error loading transformations:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const data = {
        ...formData,
        config: formData.type === 'custom' ? {} : formData.config,
      };
      
      if (editingTransform) {
        await transformationsAPI.update(editingTransform.id, data);
      } else {
        await transformationsAPI.create(data);
      }
      setShowForm(false);
      setEditingTransform(null);
      resetForm();
      loadTransformations();
    } catch (error) {
      alert('Error saving transformation: ' + error.message);
    }
  };

  const handleEdit = (transform) => {
    setEditingTransform(transform);
    setFormData({
      name: transform.name,
      type: transform.type,
      config: transform.config || {},
      script_code: transform.script_code || '',
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this transformation?')) return;
    try {
      await transformationsAPI.delete(id);
      loadTransformations();
    } catch (error) {
      alert('Error deleting transformation: ' + error.message);
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      type: 'mapping',
      config: {},
      script_code: '',
    });
  };

  const updateConfig = (key, value) => {
    setFormData({
      ...formData,
      config: {
        ...formData.config,
        [key]: value,
      },
    });
  };

  const renderConfigFields = () => {
    if (formData.type === 'mapping') {
      return (
        <div className="config-section">
          <h3>Field Mapping</h3>
          <p>Configure field mappings in JSON format:</p>
          <Editor
            height="200px"
            language="json"
            value={JSON.stringify(formData.config.fields || {}, null, 2)}
            onChange={(value) => {
              try {
                updateConfig('fields', JSON.parse(value || '{}'));
              } catch (e) {
                // Invalid JSON, ignore
              }
            }}
            theme="vs-light"
          />
        </div>
      );
    } else if (formData.type === 'filter') {
      return (
        <div className="config-section">
          <h3>Filter Conditions</h3>
          <p>Configure filter conditions in JSON format:</p>
          <Editor
            height="200px"
            language="json"
            value={JSON.stringify(formData.config.conditions || [], null, 2)}
            onChange={(value) => {
              try {
                updateConfig('conditions', JSON.parse(value || '[]'));
              } catch (e) {
                // Invalid JSON, ignore
              }
            }}
            theme="vs-light"
          />
        </div>
      );
    } else if (formData.type === 'calculate') {
      return (
        <div className="config-section">
          <h3>Calculations</h3>
          <p>Configure calculations in JSON format:</p>
          <Editor
            height="200px"
            language="json"
            value={JSON.stringify(formData.config.calculations || [], null, 2)}
            onChange={(value) => {
              try {
                updateConfig('calculations', JSON.parse(value || '[]'));
              } catch (e) {
                // Invalid JSON, ignore
              }
            }}
            theme="vs-light"
          />
        </div>
      );
    }
    return null;
  };

  return (
    <div className="transform-editor">
      <div className="page-header">
        <h1>Transformations</h1>
        <button onClick={() => setShowForm(!showForm)}>
          {showForm ? 'Cancel' : 'Add Transformation'}
        </button>
      </div>

      {showForm && (
        <form className="transform-form" onSubmit={handleSubmit}>
          <h2>{editingTransform ? 'Edit' : 'Create'} Transformation</h2>
          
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
            <label>Type</label>
            <select
              value={formData.type}
              onChange={(e) => setFormData({ ...formData, type: e.target.value })}
            >
              <option value="mapping">Field Mapping</option>
              <option value="filter">Filter</option>
              <option value="calculate">Calculate</option>
              <option value="custom">Custom Script</option>
            </select>
          </div>

          {formData.type !== 'custom' && renderConfigFields()}

          {formData.type === 'custom' && (
            <div className="config-section">
              <h3>Python Script</h3>
              <p>Write a Python script that transforms the data. The script should modify the `data` variable and assign the result to `result`.</p>
              <Editor
                height="400px"
                language="python"
                value={formData.script_code}
                onChange={(value) => setFormData({ ...formData, script_code: value || '' })}
                theme="vs-light"
              />
            </div>
          )}

          <div className="form-actions">
            <button type="submit">Save</button>
            <button type="button" onClick={() => {
              setShowForm(false);
              setEditingTransform(null);
              resetForm();
            }}>Cancel</button>
          </div>
        </form>
      )}

      <div className="transformations-list">
        {transformations.map(transform => (
          <div key={transform.id} className="transform-card">
            <div className="transform-info">
              <h3>{transform.name}</h3>
              <p className="transform-type">Type: {transform.type}</p>
            </div>
            <div className="transform-actions">
              <button onClick={() => handleEdit(transform)}>Edit</button>
              <button onClick={() => handleDelete(transform.id)} className="delete-btn">
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default TransformEditor;

