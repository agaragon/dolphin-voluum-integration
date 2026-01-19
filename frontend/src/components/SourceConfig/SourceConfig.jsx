import React, { useState, useEffect } from 'react';
import { sourcesAPI } from '../../services/api';
import './SourceConfig.css';

function SourceConfig() {
  const [sources, setSources] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingSource, setEditingSource] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    url: '',
    auth_type: 'api_key',
    credentials: {},
    headers: {},
  });

  useEffect(() => {
    loadSources();
  }, []);

  const loadSources = async () => {
    try {
      const response = await sourcesAPI.list();
      setSources(response.data);
    } catch (error) {
      console.error('Error loading sources:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingSource) {
        await sourcesAPI.update(editingSource.id, formData);
      } else {
        await sourcesAPI.create(formData);
      }
      setShowForm(false);
      setEditingSource(null);
      setFormData({
        name: '',
        url: '',
        auth_type: 'api_key',
        credentials: {},
        headers: {},
      });
      loadSources();
    } catch (error) {
      alert('Error saving source: ' + error.message);
    }
  };

  const handleEdit = (source) => {
    setEditingSource(source);
    setFormData({
      name: source.name,
      url: source.url,
      auth_type: source.auth_type,
      credentials: source.credentials,
      headers: source.headers || {},
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this source?')) return;
    try {
      await sourcesAPI.delete(id);
      loadSources();
    } catch (error) {
      alert('Error deleting source: ' + error.message);
    }
  };

  const updateCredentials = (key, value) => {
    setFormData({
      ...formData,
      credentials: {
        ...formData.credentials,
        [key]: value,
      },
    });
  };

  return (
    <div className="source-config">
      <div className="page-header">
        <h1>Data Sources</h1>
        <button onClick={() => setShowForm(!showForm)}>
          {showForm ? 'Cancel' : 'Add Source'}
        </button>
      </div>

      {showForm && (
        <form className="source-form" onSubmit={handleSubmit}>
          <h2>{editingSource ? 'Edit' : 'Create'} Data Source</h2>
          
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
            <label>URL</label>
            <input
              type="url"
              value={formData.url}
              onChange={(e) => setFormData({ ...formData, url: e.target.value })}
              required
            />
          </div>

          <div className="form-group">
            <label>Authentication Type</label>
            <select
              value={formData.auth_type}
              onChange={(e) => setFormData({ ...formData, auth_type: e.target.value })}
            >
              <option value="api_key">API Key</option>
              <option value="bearer">Bearer Token</option>
              <option value="basic">Basic Auth</option>
            </select>
          </div>

          {formData.auth_type === 'api_key' && (
            <>
              <div className="form-group">
                <label>Key Name</label>
                <input
                  type="text"
                  value={formData.credentials.key_name || 'X-API-Key'}
                  onChange={(e) => updateCredentials('key_name', e.target.value)}
                  placeholder="X-API-Key"
                />
              </div>
              <div className="form-group">
                <label>API Key</label>
                <input
                  type="password"
                  value={formData.credentials.api_key || ''}
                  onChange={(e) => updateCredentials('api_key', e.target.value)}
                  required
                />
              </div>
            </>
          )}

          {formData.auth_type === 'bearer' && (
            <div className="form-group">
              <label>Bearer Token</label>
              <input
                type="password"
                value={formData.credentials.token || ''}
                onChange={(e) => updateCredentials('token', e.target.value)}
                required
              />
            </div>
          )}

          {formData.auth_type === 'basic' && (
            <>
              <div className="form-group">
                <label>Username</label>
                <input
                  type="text"
                  value={formData.credentials.username || ''}
                  onChange={(e) => updateCredentials('username', e.target.value)}
                  required
                />
              </div>
              <div className="form-group">
                <label>Password</label>
                <input
                  type="password"
                  value={formData.credentials.password || ''}
                  onChange={(e) => updateCredentials('password', e.target.value)}
                  required
                />
              </div>
            </>
          )}

          <div className="form-actions">
            <button type="submit">Save</button>
            <button type="button" onClick={() => {
              setShowForm(false);
              setEditingSource(null);
            }}>Cancel</button>
          </div>
        </form>
      )}

      <div className="sources-list">
        {sources.map(source => (
          <div key={source.id} className="source-card">
            <div className="source-info">
              <h3>{source.name}</h3>
              <p>{source.url}</p>
              <p className="auth-type">Auth: {source.auth_type}</p>
            </div>
            <div className="source-actions">
              <button onClick={() => handleEdit(source)}>Edit</button>
              <button onClick={() => handleDelete(source.id)} className="delete-btn">
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default SourceConfig;

