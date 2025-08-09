from mcp.server.fastmcp import FastMCP
from github_integration import fetch_pr_changes
from notion_client import Client
from dotenv import load_dotenv
import os, sys, traceback
from typing import Dict, Any

load_dotenv()

# Create global MCP object
mcp = FastMCP("github_pr_analyzer")

# Initialize Notion client
notion_api_key = os.getenv('NOTION_API_KEY')
notion_page_id = os.getenv('NOTION_PAGE_ID')

if not notion_api_key or not notion_page_id:
    raise ValueError("Notion API key or page ID is not set in environment variables.")

notion = Client(auth=notion_api_key)

@mcp.tool()
async def fetch_pr(repo_owner: str, repo_name: str, pr_number: int) -> Dict[str, Any]:
    pr_info = fetch_pr_changes(repo_owner, repo_name, pr_number)
    return pr_info or {}

@mcp.tool()
async def create_notion_page(title: str, content: str) -> str:
    notion.pages.create(
        parent={"type": "page_id", "page_id": notion_page_id},
        properties={"title": {"title": [{"text": {"content": title}}]}},
        children=[{
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": content}}]
            }
        }]
    )
    return "Page created successfully."

if __name__ == "__main__":
    mcp.run(transport="stdio")
