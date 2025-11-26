import React from 'react'
import { NavLink } from 'react-router-dom'
import { 
  Database, 
  BarChart3, 
  Settings, 
  ChevronDown, 
  ChevronRight,
  Table,
  Users,
  CreditCard
} from 'lucide-react'
import { useConnection } from '../contexts/ConnectionContext'

function Sidebar({ isOpen, onToggle }) {
  const { schema, activeConnection } = useConnection()

  const sidebarItems = [
    { name: 'Dashboard', href: '/', icon: BarChart3 },
    { name: 'Connections', href: '/connections', icon: Database },
    { name: 'Query Builder', href: '/query', icon: BarChart3 },
  ]

  const renderSchemaTree = () => {
    if (!schema || !schema.tables) return null

    return (
      <div className="space-y-1">
        <div className="flex items-center space-x-2 text-sm font-medium text-gray-700 mb-2">
          <ChevronDown className="h-4 w-4" />
          <span>Tables</span>
        </div>
        
        {schema.tables.map((table, index) => (
          <div key={index} className="ml-4">
            <div className="flex items-center space-x-2 text-sm text-gray-600 mb-1">
              <ChevronDown className="h-3 w-3" />
              <span className="font-medium">{table.name}</span>
            </div>
            
            <div className="ml-6 space-y-1">
              {table.columns.map((column, colIndex) => (
                <div key={colIndex} className="flex items-center space-x-2 text-xs text-gray-500">
                  <div className="w-1 h-1 bg-gray-400 rounded-full"></div>
                  <span>{column.name}</span>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    )
  }

  if (!isOpen) {
    return (
      <div className="w-16 bg-primary-800 flex flex-col items-center py-4 space-y-4">
        {sidebarItems.map((item) => (
          <NavLink
            key={item.name}
            to={item.href}
            className={({ isActive }) =>
              `p-3 rounded-lg transition-colors ${
                isActive ? 'bg-primary-700 text-white' : 'text-primary-200 hover:bg-primary-700'
              }`
            }
          >
            <item.icon className="h-5 w-5" />
          </NavLink>
        ))}
      </div>
    )
  }

  return (
    <div className="w-80 bg-primary-800 text-white flex flex-col">
      <div className="p-6">
        <h2 className="text-lg font-semibold text-white mb-4">Schema</h2>
        {activeConnection ? (
          <div className="text-sm text-primary-200 mb-4">
            Connected to: {activeConnection.name}
          </div>
        ) : (
          <div className="text-sm text-primary-200 mb-4">
            No active connection
          </div>
        )}
        
        {renderSchemaTree()}
      </div>
      
      <div className="mt-auto p-6 border-t border-primary-700">
        <div className="space-y-2">
          {sidebarItems.map((item) => (
            <NavLink
              key={item.name}
              to={item.href}
              className={({ isActive }) =>
                `flex items-center space-x-3 px-3 py-2 rounded-lg transition-colors ${
                  isActive ? 'bg-primary-700 text-white' : 'text-primary-200 hover:bg-primary-700'
                }`
              }
            >
              <item.icon className="h-5 w-5" />
              <span>{item.name}</span>
            </NavLink>
          ))}
        </div>
      </div>
    </div>
  )
}

export default Sidebar
