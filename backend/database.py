import redis
import os
from typing import Optional, Dict, Any
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.engine import Engine
import pandas as pd
import cx_Oracle
import pymysql
from openpyxl import load_workbook
import json

class DatabaseManager:
    def __init__(self):
        self.connections = {}
        self.redis_client = get_redis_client()
        self.connection_meta: Dict[str, Dict[str, Any]] = {}
    
    def get_connection(self, connection_id: str) -> Optional[Engine]:
        """Get cached database connection"""
        if connection_id in self.connections:
            return self.connections[connection_id]
        return None
    
    def create_connection(self, connection_config: dict) -> str:
        """Create and cache database connection"""
        connection_id = connection_config.get("id")
        db_type = connection_config.get("type")
        
        try:
            if db_type == "oracle":
                engine = self._create_oracle_connection(connection_config)
            elif db_type == "mysql":
                engine = self._create_mysql_connection(connection_config)
            elif db_type == "excel":
                engine = self._create_excel_connection(connection_config)
            elif db_type == "csv":
                engine = self._create_csv_connection(connection_config)
            else:
                raise ValueError(f"Unsupported database type: {db_type}")
            
            self.connections[connection_id] = engine
            self.connection_meta[connection_id] = {"type": db_type, **connection_config}
            return connection_id
            
        except Exception as e:
            raise Exception(f"Failed to create connection: {str(e)}")
    
    def _create_oracle_connection(self, config: dict) -> Engine:
        """Create Oracle database connection"""
        dsn = cx_Oracle.makedsn(
            config["host"], 
            config["port"], 
            service_name=config.get("service_name", "XE")
        )
        connection_string = f"oracle+cx_oracle://{config['username']}:{config['password']}@{dsn}"
        return create_engine(connection_string)
    
    def _create_mysql_connection(self, config: dict) -> Engine:
        """Create MySQL database connection"""
        connection_string = f"mysql+pymysql://{config['username']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}"
        return create_engine(connection_string)
    
    def _create_excel_connection(self, config: dict) -> Engine:
        """Create Excel file connection (using pandas)"""
        # For Excel files, we'll use pandas and store the file path
        # This is a simplified approach - in production, you might want to use a different strategy
        return config["file_path"]
    
    def _create_csv_connection(self, config: dict) -> Engine:
        """Create CSV file connection (using pandas)"""
        # For CSV files, we'll use pandas and store the file path
        return config["file_path"]
    
    def test_connection(self, connection_config: dict) -> bool:
        """Test database connection"""
        try:
            if connection_config["type"] in ["oracle", "mysql"]:
                engine = self._create_oracle_connection(connection_config) if connection_config["type"] == "oracle" else self._create_mysql_connection(connection_config)
                with engine.connect() as conn:
                    conn.execute(text("SELECT 1"))
                return True
            elif connection_config["type"] == "excel":
                # Test Excel file access
                df = pd.read_excel(connection_config["file_path"])
                return True
            elif connection_config["type"] == "csv":
                # Test CSV file access
                df = pd.read_csv(connection_config["file_path"])
                return True
        except Exception as e:
            print(f"Connection test failed: {str(e)}")
            return False
    
    def execute_query(self, connection_id: str, query: str) -> pd.DataFrame:
        """Execute SQL query and return results as DataFrame"""
        if connection_id not in self.connections:
            raise ValueError("Connection not found")
        
        connection = self.connections[connection_id]
        
        if isinstance(connection, str):  # File-based connection (Excel/CSV)
            if connection.endswith('.xlsx') or connection.endswith('.xls'):
                df = pd.read_excel(connection)
            else:
                df = pd.read_csv(connection)
            # For file-based connections, we'll need to implement query parsing
            # This is a simplified version
            return df
        else:  # Database connection
            with connection.connect() as conn:
                result = conn.execute(text(query))
                return pd.DataFrame(result.fetchall(), columns=result.keys())
    
    def get_schema(self, connection_id: str) -> dict:
        """Get database schema information"""
        if connection_id not in self.connections:
            raise ValueError("Connection not found")
        
        connection = self.connections[connection_id]
        
        if isinstance(connection, str):  # File-based connection
            if connection.endswith('.xlsx') or connection.endswith('.xls'):
                df = pd.read_excel(connection)
            else:
                df = pd.read_csv(connection)
            
            return {
                "tables": [{
                    "name": "main_table",
                    "columns": [{"name": col, "type": str(dtype)} for col, dtype in df.dtypes.items()]
                }]
            }
        else:  # Database connection
            # DB-agnostic introspection via SQLAlchemy Inspector
            inspector = inspect(connection)
            tables = inspector.get_table_names()
            views = inspector.get_view_names()
            all_relations = []
            schema: Dict[str, Any] = {"tables": []}

            for table_name in tables + views:
                try:
                    columns_info = inspector.get_columns(table_name)
                except Exception:
                    columns_info = []
                columns = [
                    {"name": col.get("name"), "type": str(col.get("type"))}
                    for col in columns_info
                ]

                # Foreign keys
                try:
                    fks = inspector.get_foreign_keys(table_name)
                except Exception:
                    fks = []
                relations = [
                    {
                        "constrained_columns": fk.get("constrained_columns", []),
                        "referred_table": fk.get("referred_table"),
                        "referred_columns": fk.get("referred_columns", []),
                    }
                    for fk in fks
                ]
                all_relations.extend(
                    [
                        {
                            "from_table": table_name,
                            "from_columns": r["constrained_columns"],
                            "to_table": r["referred_table"],
                            "to_columns": r["referred_columns"],
                        }
                        for r in relations
                    ]
                )

                # Row count (best-effort, may be slow on very large tables)
                row_count = None
                try:
                    with connection.connect() as conn:
                        rc = conn.execute(text(f"SELECT COUNT(*) AS c FROM {table_name}"))
                        row_count = int(list(rc)[0][0])
                except Exception:
                    row_count = None

                schema["tables"].append({
                    "name": table_name,
                    "columns": columns,
                    "row_count": row_count,
                })

            schema["relationships"] = all_relations
            return schema

def get_redis_client():
    """Get Redis client for caching"""
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", 6379)),
        db=0,
        decode_responses=True
    )

# Global database manager instance
db_manager = DatabaseManager()
