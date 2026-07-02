# Database MCP Server with FastMCP and SQLite

This project implements a Model Context Protocol (MCP) server that exposes a small SQLite database to MCP clients like Antigravity, Claude Code, and Gemini.

## Features
- **Tools**:
  - `search`: Find records with optional filters, ordering, and limits.
  - `insert`: Safely insert new records.
  - `aggregate`: Compute `count`, `avg`, `sum`, `min`, `max` with optional groupings.
- **Resources**:
  - `schema://database`: Full schema of all allowed tables.
  - `schema://table/{table_name}`: Schema of a specific table.
- **Safety**: Validates inputs to prevent SQL injection and unauthorized schema access.

## Setup Instructions

1. **Install dependencies**:
   ```bash
   pip install fastmcp pytest
   ```
2. **Initialize Database**:
   This command will create `lab.db` and insert seed data.
   ```bash
   python implementation/init_db.py
   ```

3. **Run tests**:
   Validate everything works correctly using pytest:
   ```bash
   python -m pytest implementation/tests/test_server.py
   ```

## Using MCP Inspector

To test the MCP server manually via a web UI:
```bash
npx -y @modelcontextprotocol/inspector python implementation/mcp_server.py
```
This will open a browser tab where you can connect, discover the schema resources, and test the `search`, `insert`, and `aggregate` tools.

## Antigravity Client Configuration

To use this server with the **Antigravity** client, create or edit the `mcp_config.json` file. Ensure you use **absolute paths** to your `python` executable (or the global python command) and the `mcp_server.py` file.

Example `mcp_config.json` fragment:
```json
{
  "mcpServers": {
    "sqlite-lab": {
      "command": "python",
      "args": ["D:/AI Vin Thực Chiến/VinAI-Day26/Day26-Track3-MCP-tool-integration/implementation/mcp_server.py"],
      "cwd": "D:/AI Vin Thực Chiến/VinAI-Day26/Day26-Track3-MCP-tool-integration/implementation"
    }
  }
}
```

Once configured, restart Antigravity, and it will be able to see the database schema and query the records using this MCP server!
