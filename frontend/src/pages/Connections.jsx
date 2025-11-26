import React, { useState } from 'react'
import { Plus, Database, TestTube, Trash2, CheckCircle, XCircle, Upload, FileText } from 'lucide-react'
import { useConnection } from '../contexts/ConnectionContext'
import toast from 'react-hot-toast'
import { api } from '../services/api'

function Connections() {
  const { connections, createConnection, testConnection, deleteConnection, loading } = useConnection()
  const [showCreateForm, setShowCreateForm] = useState(false)
  const [testingConnection, setTestingConnection] = useState(null)
  const [uploadingFor, setUploadingFor] = useState(null)
  const [uploadFiles, setUploadFiles] = useState([])
  const [formData, setFormData] = useState({
    name: '',
    type: 'oracle',
    host: '',
    port: 1521,
    username: '',
    password: '',
    database: '',
    service_name: '',
    file_path: ''
  })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setTestingConnection('testing')

    // Test connection first
    const testResult = await testConnection(formData)
    
    if (testResult.success) {
      const createResult = await createConnection(formData)
      if (createResult.success) {
        toast.success('Connection created successfully!')
        setShowCreateForm(false)
        setFormData({
          name: '',
          type: 'oracle',
          host: '',
          port: 1521,
          username: '',
          password: '',
          database: '',
          service_name: '',
          file_path: ''
        })
      } else {
        toast.error(createResult.error)
      }
    } else {
      toast.error(testResult.error)
    }
    
    setTestingConnection(null)
  }

  const handleDelete = async (connectionId) => {
    if (window.confirm('Are you sure you want to delete this connection?')) {
      const result = await deleteConnection(connectionId)
      if (result.success) {
        toast.success('Connection deleted successfully!')
      } else {
        toast.error(result.error)
      }
    }
  }

  const handleUploadDocs = async (connectionId) => {
    if (!uploadFiles || uploadFiles.length === 0) {
      toast.error('Select files to upload')
      return
    }
    try {
      setUploadingFor(connectionId)
      const form = new FormData()
      Array.from(uploadFiles).forEach(f => form.append('files', f))
      await api.post(`/documents/${connectionId}/upload`, form, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      toast.success('Documentation uploaded!')
      setUploadFiles([])
      setUploadingFor(null)
    } catch (e) {
      toast.error('Upload failed')
      setUploadingFor(null)
    }
  }

  const getConnectionIcon = (type) => {
    switch (type) {
      case 'oracle':
        return '🔵'
      case 'mysql':
        return '🐬'
      case 'excel':
        return '📊'
      case 'csv':
        return '📄'
      default:
        return '🗄️'
    }
  }

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 mb-2">Database Connections</h1>
          <p className="text-gray-600">Manage your data source connections</p>
        </div>
        <button
          onClick={() => setShowCreateForm(true)}
          className="btn-primary flex items-center space-x-2"
        >
          <Plus className="h-5 w-5" />
          <span>New Connection</span>
        </button>
      </div>

      {/* Connections Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {connections.map((connection) => (
          <div key={connection.id} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center space-x-3">
                <span className="text-2xl">{getConnectionIcon(connection.type)}</span>
                <div>
                  <h3 className="font-semibold text-gray-900">{connection.name}</h3>
                  <p className="text-sm text-gray-500 capitalize">{connection.type} Connection</p>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                <div className="flex items-center space-x-1">
                  <CheckCircle className="h-4 w-4 text-green-500" />
                  <span className="text-sm text-green-600">Active</span>
                </div>
              </div>
            </div>
            
            <div className="space-y-2 mb-4">
              <div className="text-sm text-gray-600">
                <span className="font-medium">Status:</span> {connection.status}
              </div>
              <div className="text-sm text-gray-600">
                <span className="font-medium">Created:</span> {new Date(connection.created_at).toLocaleDateString()}
              </div>
            </div>

            <div className="flex items-center space-x-2">
              <button className="btn-secondary flex items-center space-x-1 text-sm">
                <TestTube className="h-4 w-4" />
                <span>Test</span>
              </button>
              <label className="btn-secondary flex items-center space-x-1 text-sm cursor-pointer">
                <Upload className="h-4 w-4" />
                <span>Upload Docs</span>
                <input
                  type="file"
                  className="hidden"
                  multiple
                  onChange={(e) => setUploadFiles(e.target.files)}
                />
              </label>
              <button
                onClick={() => handleUploadDocs(connection.id)}
                disabled={uploadingFor === connection.id}
                className="btn-primary flex items-center space-x-1 text-sm disabled:opacity-50"
              >
                <FileText className="h-4 w-4" />
                <span>{uploadingFor === connection.id ? 'Uploading...' : 'Ingest'}</span>
              </button>
              <button
                onClick={() => handleDelete(connection.id)}
                className="btn-secondary flex items-center space-x-1 text-sm text-red-600 hover:bg-red-50"
              >
                <Trash2 className="h-4 w-4" />
                <span>Delete</span>
              </button>
            </div>
          </div>
        ))}
      </div>

      {connections.length === 0 && (
        <div className="text-center py-12">
          <Database className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No connections yet</h3>
          <p className="text-gray-500 mb-4">Create your first database connection to get started</p>
          <button
            onClick={() => setShowCreateForm(true)}
            className="btn-primary"
          >
            Create Connection
          </button>
        </div>
      )}

      {/* Create Connection Modal */}
      {showCreateForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="px-6 py-4 border-b border-gray-200">
              <h2 className="text-lg font-semibold text-gray-900">Create New Connection</h2>
            </div>
            
            <form onSubmit={handleSubmit} className="p-6 space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Connection Name
                  </label>
                  <input
                    type="text"
                    value={formData.name}
                    onChange={(e) => setFormData({...formData, name: e.target.value})}
                    className="input-field"
                    placeholder="My Database"
                    required
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Connection Type
                  </label>
                  <select
                    value={formData.type}
                    onChange={(e) => setFormData({...formData, type: e.target.value})}
                    className="input-field"
                  >
                    <option value="oracle">Oracle</option>
                    <option value="mysql">MySQL</option>
                    <option value="excel">Excel File</option>
                    <option value="csv">CSV File</option>
                  </select>
                </div>
              </div>

              {formData.type === 'excel' || formData.type === 'csv' ? (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    File Path
                  </label>
                  <input
                    type="text"
                    value={formData.file_path}
                    onChange={(e) => setFormData({...formData, file_path: e.target.value})}
                    className="input-field"
                    placeholder="/path/to/your/file.xlsx"
                    required
                  />
                </div>
              ) : (
                <>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Host
                      </label>
                      <input
                        type="text"
                        value={formData.host}
                        onChange={(e) => setFormData({...formData, host: e.target.value})}
                        className="input-field"
                        placeholder="localhost"
                        required
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Port
                      </label>
                      <input
                        type="number"
                        value={formData.port}
                        onChange={(e) => setFormData({...formData, port: parseInt(e.target.value)})}
                        className="input-field"
                        placeholder="1521"
                        required
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Username
                      </label>
                      <input
                        type="text"
                        value={formData.username}
                        onChange={(e) => setFormData({...formData, username: e.target.value})}
                        className="input-field"
                        placeholder="username"
                        required
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Password
                      </label>
                      <input
                        type="password"
                        value={formData.password}
                        onChange={(e) => setFormData({...formData, password: e.target.value})}
                        className="input-field"
                        placeholder="password"
                        required
                      />
                    </div>
                  </div>

                  {formData.type === 'oracle' && (
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Service Name
                      </label>
                      <input
                        type="text"
                        value={formData.service_name}
                        onChange={(e) => setFormData({...formData, service_name: e.target.value})}
                        className="input-field"
                        placeholder="XE"
                        required
                      />
                    </div>
                  )}

                  {formData.type === 'mysql' && (
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Database Name
                      </label>
                      <input
                        type="text"
                        value={formData.database}
                        onChange={(e) => setFormData({...formData, database: e.target.value})}
                        className="input-field"
                        placeholder="database_name"
                        required
                      />
                    </div>
                  )}
                </>
              )}

              <div className="flex justify-end space-x-3">
                <button
                  type="button"
                  onClick={() => setShowCreateForm(false)}
                  className="btn-secondary"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={testingConnection}
                  className="btn-primary disabled:opacity-50"
                >
                  {testingConnection ? 'Testing...' : 'Create Connection'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}

export default Connections
