from arxiv_mcp_server.clients import mcp
from arxiv_mcp_server.tools.search_tool import SearchTool
from arxiv_mcp_server.tools.load_tool import LoadTool
import yaml


def load_config(
        config_path: str
) -> dict:
    with open(config_path, 'r') as f:
        config_data = yaml.safe_load(f)
    return config_data


def setup_server(config_path: str) -> None:
    config_data = load_config(config_path)

    search_service = SearchTool(
        **config_data["search_tool"]
    )

    load_service = LoadTool(
        **config_data["load_tool"]
    )

    mcp.tool()(search_service.search_papers)
    mcp.tool()(load_service.load_paper)


if __name__ == "__main__":
    config_path = "/Users/viktornovoselcev/arXiv_agent/src/arxiv_mcp_server/config.yaml"
    setup_server(config_path)
    mcp.run(transport="http", port=8000, host="0.0.0.0")
