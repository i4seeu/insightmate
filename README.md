# InsightMate - AI Data Analysis Assistant

InsightMate is an AI-powered data analysis assistant that allows you to explore Oracle, MySQL, Excel, and CSV data sources through natural language queries. Ask business questions in plain English and get SQL insights, visualizations, and summaries.

## 🎯 Features

### Core Capabilities
- **Dynamic Schema Discovery**: Automatically reads table structures, column names, data types, and relationships from live databases
- **Conversational Query Builder**: Convert natural language to optimized SQL queries with AI-powered context
- **Document Upload & RAG**: Upload table definitions, ERDs, and business documentation for enhanced AI understanding
- **Insight Summarizer**: Plain English explanations of query results with key metrics
- **Dashboard View**: Pin queries and create personalized analytics dashboards
- **Multi-Database Support**: Oracle, MySQL, Excel, and CSV file connections

### Key Features
1. **Natural Language Interface**: Ask questions like "Show me the top 10 products by revenue last quarter"
2. **AI-Powered SQL Generation**: Intelligent query building with context awareness
3. **Interactive Visualizations**: Charts, graphs, and data summaries
4. **Connection Management**: Secure database connection testing and management
5. **Export Capabilities**: Download results as CSV or Excel files
6. **Real-time Insights**: Live data analysis with instant results

## 🏗️ Architecture

### Frontend (React)
- **Framework**: React 18 with Vite
- **Styling**: Tailwind CSS with custom components
- **Charts**: Recharts for data visualization
- **State Management**: React Context API
- **HTTP Client**: Axios with interceptors

### Backend (FastAPI)
- **Framework**: FastAPI with async support
- **Database**: SQLAlchemy with multiple database adapters
- **Caching**: Redis for schema and query caching
- **Authentication**: JWT-based authentication
- **AI Integration**: LangChain with OpenAI (configurable)

### Database Support
- **Oracle**: cx_Oracle driver with connection pooling
- **MySQL**: PyMySQL with SQLAlchemy
- **Excel**: pandas with openpyxl
- **CSV**: pandas with automatic type detection

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm
- Python 3.8+
- Redis server
- Database connections (Oracle, MySQL, or file access)

### Installation

#### Quick Setup (Recommended)
```bash
git clone <repository-url>
cd insightmate
chmod +x setup.sh
./setup.sh
```

#### Manual Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd insightmate
   ```

2. **Install dependencies**
   ```bash
   npm run install:all
   ```

3. **Configure environment**
   ```bash
   cp backend/env.example backend/.env
   # Edit backend/.env with your configuration
   ```

4. **Start Redis server**
   ```bash
   redis-server
   ```

5. **Run the application**
   ```bash
   npm run dev
   ```

The application will be available at:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Default Login
- Username: `admin`
- Password: `admin123`

## 📖 Usage Guide

### 1. Database Connections

**Create a Connection:**
1. Navigate to the Connections page
2. Click "New Connection"
3. Select your database type (Oracle, MySQL, Excel, CSV)
4. Enter connection details
5. Test the connection
6. Save the connection

**Supported Connection Types:**
- **Oracle**: Host, port, username, password, service name
- **MySQL**: Host, port, username, password, database name
- **Excel**: File path to .xlsx or .xls files
- **CSV**: File path to .csv files

### 2. Schema Discovery

Once connected, the sidebar will show:
- Available tables and columns
- Data types for each column
- Table relationships (where available)
- Real-time schema updates

### 3. Document Upload & AI Enhancement

**Upload Documentation:**
1. Go to Connections page
2. Select a connection
3. Click "Upload Docs" to select files
4. Choose table definitions, ERDs, business docs (.md, .txt, .sql, .csv, .json)
5. Click "Ingest" to process and store in vector database

**Enhanced AI Understanding:**
- Uploaded documents provide context for better SQL generation
- AI can reference table relationships and business rules
- Improved accuracy for complex queries

### 4. Natural Language Queries

**Example Queries:**
- "Get me the total deposits by branch for September"
- "Show me the top 10 products by revenue"
- "What's the customer churn rate by region?"
- "Which accounts haven't transacted in 90 days?"

**Query Process:**
1. Enter your question in natural language
2. AI retrieves relevant context from uploaded documents
3. Click "Generate SQL" to convert to SQL with enhanced context
4. Review the generated query
5. Click "Run Query" to execute
6. View results and insights

### 5. Insights and Visualizations

**Automatic Insights:**
- Key metrics and summaries
- Interactive charts and graphs
- Data distribution analysis
- Trend identification

**Chart Types:**
- Bar charts for categorical data
- Line charts for time series
- Pie charts for proportions
- Scatter plots for correlations

### 6. Dashboard Management

**Pin to Dashboard:**
1. Execute a query
2. Click "Pin to Dashboard"
3. Add a title and description
4. View on the main dashboard

**Dashboard Features:**
- Customizable layout
- Multiple chart types
- Real-time updates
- Export capabilities

## 🔧 Configuration

### Environment Variables

```bash
# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379

# Security
SECRET_KEY=your-secret-key-here

# OpenAI (Optional - for advanced AI features)
OPENAI_API_KEY=your-openai-api-key

# Database Defaults
DEFAULT_ORACLE_HOST=localhost
DEFAULT_ORACLE_PORT=1521
DEFAULT_MYSQL_HOST=localhost
DEFAULT_MYSQL_PORT=3306
```

### Database Connection Examples

**Oracle Connection:**
```json
{
  "name": "Oracle Production",
  "type": "oracle",
  "host": "oracle-server.company.com",
  "port": 1521,
  "username": "analyst",
  "password": "secure_password",
  "service_name": "PROD"
}
```

**MySQL Connection:**
```json
{
  "name": "MySQL Analytics",
  "type": "mysql",
  "host": "mysql-server.company.com",
  "port": 3306,
  "username": "analyst",
  "password": "secure_password",
  "database": "analytics_db"
}
```

**Excel File Connection:**
```json
{
  "name": "Sales Data",
  "type": "excel",
  "file_path": "/path/to/sales_data.xlsx"
}
```

## 🛠️ Development

### Project Structure
```
insightmate/
├── frontend/                 # React frontend
│   ├── src/
│   │   ├── components/       # Reusable components
│   │   ├── pages/           # Page components
│   │   ├── contexts/        # React contexts
│   │   └── services/        # API services
│   └── package.json
├── backend/                  # FastAPI backend
│   ├── routers/             # API route handlers
│   ├── database.py          # Database management
│   └── requirements.txt
└── README.md
```

### Development Commands

```bash
# Install all dependencies
npm run install:all

# Start development servers
npm run dev

# Start frontend only
npm run dev:frontend

# Start backend only
npm run dev:backend

# Build for production
npm run build
```

### API Endpoints

**Authentication:**
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration
- `GET /api/auth/me` - Get current user

**Connections:**
- `GET /api/connections/list` - List connections
- `POST /api/connections/create` - Create connection
- `POST /api/connections/test` - Test connection
- `DELETE /api/connections/{id}` - Delete connection

**Schema:**
- `GET /api/schema/{connection_id}` - Get schema
- `GET /api/schema/{connection_id}/tables` - List tables
- `GET /api/schema/{connection_id}/tables/{table_name}/columns` - Get table columns

**Queries:**
- `POST /api/queries/generate` - Generate SQL from natural language
- `POST /api/queries/execute` - Execute query
- `GET /api/queries/{id}` - Get query details
- `GET /api/queries/` - List user queries

**Insights:**
- `POST /api/insights/generate` - Generate insights
- `GET /api/insights/{id}` - Get insight details
- `POST /api/insights/dashboard/pin` - Pin to dashboard
- `GET /api/insights/dashboard/items` - Get dashboard items

**Documents:**
- `POST /api/documents/{connection_id}/upload` - Upload documentation files
- `GET /api/documents/{connection_id}` - List uploaded documents
- `DELETE /api/documents/{connection_id}/{filename}` - Delete document

## 🔒 Security

### Authentication
- JWT-based authentication
- Secure password handling
- Session management
- Role-based access control

### Data Security
- Encrypted connections
- Secure credential storage
- Query sanitization
- Access logging

### Best Practices
- Use environment variables for secrets
- Regular security updates
- Database connection pooling
- Input validation and sanitization

## 🚀 Deployment

### Production Setup

1. **Environment Configuration**
   ```bash
   # Set production environment variables
   export NODE_ENV=production
   export SECRET_KEY=your-production-secret
   ```

2. **Database Setup**
   - Configure production database connections
   - Set up connection pooling
   - Configure backup strategies

3. **Redis Configuration**
   - Set up Redis cluster for high availability
   - Configure persistence
   - Set up monitoring

4. **Web Server**
   - Use nginx for reverse proxy
   - Configure SSL certificates
   - Set up load balancing

### Docker Deployment

```dockerfile
# Dockerfile example
FROM node:18-alpine AS frontend
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci --only=production
COPY frontend/ .
RUN npm run build

FROM python:3.9-slim AS backend
WORKDIR /app/backend
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
COPY --from=frontend /app/frontend/dist ./static

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the API documentation at `/docs`

## 🔮 Roadmap

### Upcoming Features
- Advanced AI query optimization
- Real-time data streaming
- Collaborative dashboards
- Advanced analytics functions
- Mobile application
- Enterprise SSO integration

### Planned Improvements
- Performance optimization
- Enhanced visualization options
- Query history and favorites
- Automated report generation
- Data lineage tracking
- Advanced security features

---

**InsightMate** - Making data analysis accessible through AI-powered natural language interfaces.
