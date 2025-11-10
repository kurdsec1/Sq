import re
import json
import logging

logger = logging.getLogger(__name__)

class SQLMapOutputParser:
    """Utility class for parsing SQLMap output"""
    
    @staticmethod
    def extract_databases(output):
        """Extract database names from SQLMap output"""
        databases = []
        db_section = False
        
        for line in output.split('\n'):
            if 'available databases' in line.lower():
                db_section = True
                continue
            
            if db_section and line.strip().startswith('[*]'):
                db_match = re.search(r'\[\*\] (.*)', line)
                if db_match:
                    db_name = db_match.group(1).strip()
                    databases.append(db_name)
            elif db_section and (not line.strip() or '[*]' not in line):
                # End of database list
                db_section = False
        
        return databases
    
    @staticmethod
    def extract_tables(output, db_name):
        """Extract table names for a specific database from SQLMap output"""
        tables = []
        table_section = False
        
        for line in output.split('\n'):
            if f"tables for database: '{db_name}'" in line.lower():
                table_section = True
                continue
            
            if table_section and line.strip().startswith('[*]'):
                table_match = re.search(r'\[\*\] (.*)', line)
                if table_match:
                    table_name = table_match.group(1).strip()
                    tables.append(table_name)
            elif table_section and (not line.strip() or '[*]' not in line):
                # End of table list
                table_section = False
        
        return tables
    
    @staticmethod
    def extract_columns(output, table_name):
        """Extract column names for a specific table from SQLMap output"""
        columns = []
        column_section = False
        
        for line in output.split('\n'):
            if "columns for table" in line.lower() and table_name.lower() in line.lower():
                column_section = True
                continue
            
            if column_section and line.strip().startswith('[*]'):
                column_match = re.search(r'\[\*\] (.*)', line)
                if column_match:
                    column_info = column_match.group(1).strip()
                    column_parts = column_info.split(' ')
                    if len(column_parts) >= 1:
                        column_name = column_parts[0]
                        columns.append(column_name)
            elif column_section and (not line.strip() or '[*]' not in line):
                # End of column list
                column_section = False
        
        return columns
    
    @staticmethod
    def extract_dump_data(output, table_name):
        """Extract dumped data for a specific table from SQLMap output"""
        data = []
        data_section = False
        data_lines = []
        
        for line in output.split('\n'):
            if "entries for table" in line.lower() and table_name.lower() in line.lower():
                data_section = True
                continue
            
            if data_section and '|' in line:
                data_lines.append(line.strip())
            elif data_section and not line.strip():
                # End of data section
                data_section = False
        
        # Process the dump data
        if data_lines:
            try:
                headers = SQLMapOutputParser._parse_table_row(data_lines[0])
                for i in range(2, len(data_lines)):
                    if '+' in data_lines[i]:
                        continue
                    row_data = SQLMapOutputParser._parse_table_row(data_lines[i])
                    if row_data and len(row_data) == len(headers):
                        data.append(dict(zip(headers, row_data)))
            except Exception as e:
                logger.error(f"Error parsing table data: {e}")
        
        return data
    
    @staticmethod
    def _parse_table_row(row):
        """Parse a table row from SQLMap output"""
        # Remove outer pipes and split by pipe
        if not row or not row.strip().startswith('|'):
            return []
        
        clean_row = row.strip()[1:-1]  # Remove outer pipes
        cells = [cell.strip() for cell in clean_row.split('|')]
        return cells
    
    @staticmethod
    def parse_scan_progress(output):
        """Estimate the scan progress from SQLMap output"""
        progress = 0
        
        if 'the faster' in output:
            progress = max(progress, 1)
        if 'testing ' in output and ' for SQL injection' in output:
            progress = max(progress, 10)
        if 'heuristic test' in output:
            progress = max(progress, 20)
        if 'testing with ' in output:
            progress = max(progress, 40)
        if 'the back-end DBMS is' in output:
            progress = max(progress, 60)
        if 'fetching database names' in output:
            progress = max(progress, 80)
        if 'available databases' in output:
            progress = max(progress, 95)
        
        return progress