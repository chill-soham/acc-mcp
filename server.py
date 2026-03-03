# server.py
from fastmcp import FastMCP
from src.tools.acc_tools import fetch_all_issues, list_issues_page

mcp = FastMCP("acc-mcp-server")

# Register MCP tools
mcp.tool()(fetch_all_issues)
mcp.tool()(list_issues_page)

if __name__ == "__main__":
    mcp.run()