import React, { useState, useEffect } from 'react';
import { destinationsAPI } from '../../services/api';
import './DestinationConfig.css';

function DestinationConfig() {
  const [destinations, setDestinations] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingDestination, setEditingDestination] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    api_url: '',
    auth_type: 'api_key',
    credentials: {},
    mapping_config: {},
  });

  useEffect(() => {
    loadDestinations();
  }, []);

  const loadDestinations = async () => {
    try {
      const response = await destinationsAPI.list();
      setDestinations(response.data);
    } catch (error) {
      console.error('Error loading destinations:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingDestination) {
        await destinationsAPI.update(editingDestination.id, formData);
      } else {
        await destinationsAPI.create(formData);
      }
      setShowForm(false);
      setEditingDestination(null);
      setFormData({
        name: '',
        api_url: '',
        auth_type: 'api_key',
        credentials: {},
        mapping_config: {},
      });
      loadDestinations();
    } catch (error) {
      alert('Error saving destination: ' + error.message);
    }
  };

  const handleEdit = (destination) => {
    setEditingDestination(destination);
    setFormData({
      name: destination.name,
      api_url: destination.api_url,
      auth_type: destination.auth_type,
      credentials: destination.credentials,
      mapping_config: destination.mapping_config || {},
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this destination?')) return;
    try {
      await destinationsAPI.delete(id);
      loadDestinations();
    } catch (error) {
      alert('Error deleting destination: ' + error.message);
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

  const updateMappingConfig = (key, value) => {
    setFormData({
      ...formData,
      mapping_config: {
        ...formData.mapping_config,
        [key]: value,
      },
    });
  };

  return (
    <div className="destination-config">
      <div className="page-header">
        <h1>Destinations</h1>
        <button onClick={() => setShowForm(!showForm)}>
          {showForm ? 'Cancel' : 'Add Destination'}
        </button>
      </div>

      {showForm && (
        <form className="destination-form" onSubmit={handleSubmit}>
          <h2>{editingDestination ? 'Edit' : 'Create'} Destination</h2>
          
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
            <label>API URL</label>
            <input
              type="url"
              value={formData.api_url}
              onChange={(e) => setFormData({ ...formData, api_url: e.target.value })}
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

          <div className="form-group">
            <label>Field Mapping (JSON)</label>
            <textarea
              rows="6"
              value={JSON.stringify(formData.mapping_config.fields || {}, null, 2)}
              onChange={(e) => {
                try {
                  updateMappingConfig('fields', JSON.parse(e.target.value || '{}'));
                } catch (err) {
                  // Invalid JSON, ignore
                }
              }}
              placeholder='{"destination_field": "source_field"}'
            />
            <small>Map source fields to destination fields</small>
          </div>

          <div className="form-actions">
            <button type="submit">Save</button>
            <button type="button" onClick={() => {
              setShowForm(false);
              setEditingDestination(null);
            }}>Cancel</button>
          </div>
        </form>
      )}

      <div className="destinations-list">
        {destinations.map(destination => (
          <div key={destination.id} className="destination-card">
            <div className="destination-info">
              <h3>{destination.name}</h3>
              <p>{destination.api_url}</p>
              <p className="auth-type">Auth: {destination.auth_type}</p>
            </div>
            <div className="destination-actions">
              <button onClick={() => handleEdit(destination)}>Edit</button>
              <button onClick={() => handleDelete(destination.id)} className="delete-btn">
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default DestinationConfig;

