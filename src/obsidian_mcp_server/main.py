from fastmcp import FastMCP
from obsidian_mcp_server.resources import ObsidianResources
from obsidian_mcp_server.tools import FileSystemTools
import yaml


mcp = FastMCP("obsidian MCP server")


def load_config(
        config_path: str
) -> dict:
    with open(config_path, 'r') as f:
        config_data = yaml.safe_load(f)
    return config_data


def setup_server(config_path: str) -> None:
    config_data = load_config(config_path)

    resource_service = ObsidianResources(
        **config_data["resources"]
    )

    mcp.resource("template://article-analysis")(
        resource_service.get_report_template
    )
    mcp.resource("template://code-snippet")(
        resource_service.get_code_snippet_template
    )
    mcp.resource("file:///{rel_path*}")(
        resource_service.read_file
    )

    tool_service = FileSystemTools(
        **config_data["tools"]
    )

    mcp.tool()(
        tool_service.create_file
    )
    mcp.tool()(
        tool_service.create_directory
    )
    mcp.tool()(
        tool_service.list_directory_content
    )


if __name__ == "__main__":
    config_path = "/Users/viktornovoselcev/arXiv_agent/src/obsidian_mcp_server/config.yaml"
    setup_server(config_path)
    mcp.run(transport="http", port=8080, host="0.0.0.0")
