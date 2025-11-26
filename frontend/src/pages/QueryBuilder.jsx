import React, { useState, useEffect } from 'react'
import { Play, Lightbulb, Download, Pin, BarChart3 } from 'lucide-react'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { useConnection } from '../contexts/ConnectionContext'
import { api } from '../services/api'
import toast from 'react-hot-toast'

function QueryBuilder() {
  const { activeConnection, schema } = useConnection()
  const [query, setQuery] = useState('')
  const [generatedQuery, setGeneratedQuery] = useState('')
  const [queryResult, setQueryResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [executing, setExecuting] = useState(false)
  const [currentQueryId, setCurrentQueryId] = useState(null)

  // Sample data for demonstration
  const sampleData = [
    { branch_name: 'Blantyre', total_deposits: 193000 },
    { branch_name: 'Lilongwe', total_deposits: 197000 },
    { branch_name: 'Mzuzu', total_deposits: 122300 }
  ]

  const handleGenerateQuery = async () => {
    if (!query.trim()) {
      toast.error('Please enter a query')
      return
    }

    if (!activeConnection) {
      toast.error('Please select a connection first')
      return
    }

    setLoading(true)
    try {
      const response = await api.post('/queries/generate', {
        connection_id: activeConnection.id,
        natural_language_query: query
      })
      
      setGeneratedQuery(response.data.sql_query)
      setCurrentQueryId(response.data.query_id)
      toast.success('Query generated successfully!')
    } catch (error) {
      toast.error('Failed to generate query')
    } finally {
      setLoading(false)
    }
  }

  const handleExecuteQuery = async () => {
    if (!currentQueryId || !activeConnection) {
      toast.error('No query to execute')
      return
    }

    setExecuting(true)
    try {
      const response = await api.post('/queries/execute', {
        query_id: currentQueryId,
        connection_id: activeConnection.id
      })
      
      setQueryResult(response.data)
      toast.success('Query executed successfully!')
    } catch (error) {
      toast.error('Failed to execute query')
    } finally {
      setExecuting(false)
    }
  }

  const handlePinToDashboard = async () => {
    if (!currentQueryId) {
      toast.error('No query to pin')
      return
    }

    try {
      await api.post('/insights/dashboard/pin', {
        insight_id: currentQueryId,
        title: `Query: ${query.substring(0, 50)}...`
      })
      toast.success('Pinned to dashboard!')
    } catch (error) {
      toast.error('Failed to pin to dashboard')
    }
  }

  const exportResults = () => {
    if (!queryResult) return

    const csvContent = [
      queryResult.columns.join(','),
      ...queryResult.results.map(row => 
        queryResult.columns.map(col => row[col]).join(',')
      )
    ].join('\n')

    const blob = new Blob([csvContent], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'query_results.csv'
    a.click()
    window.URL.revokeObjectURL(url)
  }

  return (
    <div className="p-6">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Query Builder</h1>
        <p className="text-gray-600">Ask questions in natural language and get SQL insights</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Panel - Query Input */}
        <div className="lg:col-span-2 space-y-6">
          {/* Natural Language Input */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Ask a Question</h3>
            <div className="space-y-4">
              <textarea
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Get me the total deposits by branch for September"
                className="w-full h-32 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
              />
              <button
                onClick={handleGenerateQuery}
                disabled={loading || !query.trim()}
                className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Generating...' : 'Generate SQL'}
              </button>
            </div>
          </div>

          {/* Generated SQL */}
          {generatedQuery && (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold text-gray-900">Generated SQL</h3>
                <div className="flex items-center space-x-2">
                  <button
                    onClick={handleExecuteQuery}
                    disabled={executing}
                    className="btn-primary flex items-center space-x-2 disabled:opacity-50"
                  >
                    <Play className="h-4 w-4" />
                    <span>{executing ? 'Executing...' : 'Run Query'}</span>
                  </button>
                  <button className="btn-secondary flex items-center space-x-2">
                    <Lightbulb className="h-4 w-4" />
                    <span>Explain Query</span>
                  </button>
                </div>
              </div>
              
              <div className="bg-gray-900 rounded-lg p-4 overflow-x-auto">
                <SyntaxHighlighter
                  language="sql"
                  style={tomorrow}
                  customStyle={{ margin: 0, background: 'transparent' }}
                >
                  {generatedQuery}
                </SyntaxHighlighter>
              </div>
            </div>
          )}

          {/* Query Results */}
          {queryResult && (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold text-gray-900">Query Results</h3>
                <div className="flex items-center space-x-2">
                  <button
                    onClick={exportResults}
                    className="btn-secondary flex items-center space-x-2"
                  >
                    <Download className="h-4 w-4" />
                    <span>Export CSV</span>
                  </button>
                  <button
                    onClick={handlePinToDashboard}
                    className="btn-primary flex items-center space-x-2"
                  >
                    <Pin className="h-4 w-4" />
                    <span>Pin to Dashboard</span>
                  </button>
                </div>
              </div>
              
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      {queryResult.columns.map((column) => (
                        <th
                          key={column}
                          className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
                        >
                          {column}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {queryResult.results.slice(0, 10).map((row, index) => (
                      <tr key={index}>
                        {queryResult.columns.map((column) => (
                          <td
                            key={column}
                            className="px-6 py-4 whitespace-nowrap text-sm text-gray-900"
                          >
                            {row[column]}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
                {queryResult.results.length > 10 && (
                  <div className="text-center py-4 text-sm text-gray-500">
                    Showing 10 of {queryResult.results.length} results
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Right Panel - Insights */}
        <div className="space-y-6">
          {/* Insights Summary */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Insights</h3>
            
            {queryResult ? (
              <div className="space-y-4">
                <div className="text-sm text-gray-600">
                  The total deposits for September were $482,300, with Blantyre branch contributing 40%.
                </div>
                
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={sampleData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="branch_name" />
                      <YAxis />
                      <Tooltip formatter={(value) => [`$${value.toLocaleString()}`, 'Total Deposits']} />
                      <Bar dataKey="total_deposits" fill="#3B82F6" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            ) : (
              <div className="text-center py-8">
                <BarChart3 className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500">Execute a query to see insights</p>
              </div>
            )}
          </div>

          {/* Connection Status */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Connection Status</h3>
            {activeConnection ? (
              <div className="space-y-2">
                <div className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                  <span className="text-sm text-gray-600">Connected to {activeConnection.name}</span>
                </div>
                <div className="text-xs text-gray-500">
                  {schema?.tables?.length || 0} tables available
                </div>
              </div>
            ) : (
              <div className="text-center py-4">
                <div className="w-2 h-2 bg-red-500 rounded-full mx-auto mb-2"></div>
                <p className="text-sm text-gray-500">No active connection</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default QueryBuilder
