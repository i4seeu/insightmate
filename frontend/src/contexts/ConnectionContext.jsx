import React, { createContext, useContext, useState, useEffect } from 'react'
import { api } from '../services/api'

const ConnectionContext = createContext()

export function useConnection() {
  const context = useContext(ConnectionContext)
  if (!context) {
    throw new Error('useConnection must be used within a ConnectionProvider')
  }
  return context
}

export function ConnectionProvider({ children }) {
  const [connections, setConnections] = useState([])
  const [activeConnection, setActiveConnection] = useState(null)
  const [schema, setSchema] = useState(null)
  const [loading, setLoading] = useState(false)

  const fetchConnections = async () => {
    try {
      setLoading(true)
      const response = await api.get('/connections/list')
      setConnections(response.data.connections)
    } catch (error) {
      console.error('Failed to fetch connections:', error)
    } finally {
      setLoading(false)
    }
  }

  const createConnection = async (connectionConfig) => {
    try {
      const response = await api.post('/connections/create', connectionConfig)
      await fetchConnections()
      return { success: true, data: response.data }
    } catch (error) {
      return { 
        success: false, 
        error: error.response?.data?.detail || 'Failed to create connection' 
      }
    }
  }

  const testConnection = async (connectionConfig) => {
    try {
      const response = await api.post('/connections/test', connectionConfig)
      return { success: true, data: response.data }
    } catch (error) {
      return { 
        success: false, 
        error: error.response?.data?.detail || 'Connection test failed' 
      }
    }
  }

  const deleteConnection = async (connectionId) => {
    try {
      await api.delete(`/connections/${connectionId}`)
      await fetchConnections()
      if (activeConnection?.id === connectionId) {
        setActiveConnection(null)
        setSchema(null)
      }
      return { success: true }
    } catch (error) {
      return { 
        success: false, 
        error: error.response?.data?.detail || 'Failed to delete connection' 
      }
    }
  }

  const fetchSchema = async (connectionId) => {
    try {
      setLoading(true)
      const response = await api.get(`/schema/${connectionId}`)
      setSchema(response.data)
      setActiveConnection(connections.find(conn => conn.id === connectionId))
    } catch (error) {
      console.error('Failed to fetch schema:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchConnections()
  }, [])

  const value = {
    connections,
    activeConnection,
    schema,
    loading,
    createConnection,
    testConnection,
    deleteConnection,
    fetchSchema,
    setActiveConnection
  }

  return (
    <ConnectionContext.Provider value={value}>
      {children}
    </ConnectionContext.Provider>
  )
}
