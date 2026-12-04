# MCP & Azure diagrams — what exists

## azurediagrams.com

**No official MCP** from [Azure Diagrams](https://azurediagrams.com/). It is a browser UI only.

## What we use in this repo (no extra MCP required)

| Piece | Role |
|-------|------|
| `scripts/generate_azure_architecture.py` | Builds `agroguard-azure-architecture.png` with **Azure icons** via Python `diagrams` + Graphviz |
| Azure MCP already in Cursor (`plugin-azure-azure`) | Deploy / cloudarchitect helpers — **not** azurediagrams.com canvas |

```bash
pip install diagrams
# Graphviz: install system-wide, or unzip under .tools/graphviz (gitignored)
python scripts/generate_azure_architecture.py
```

## Optional community MCP (if you want chat → PNG in Cursor)

Not affiliated with azurediagrams.com:

1. [dminkovski/azure-diagram-mcp](https://github.com/dminkovski/azure-diagram-mcp)  
2. [rajesh-ms/azurediagrams-mcp](https://github.com/rajesh-ms/azurediagrams-mcp)

Example Cursor MCP entry (`~/.cursor/mcp.json` — adjust paths):

```json
{
  "mcpServers": {
    "azure-diagram": {
      "command": "python",
      "args": ["-m", "azure_diagram_mcp_server.server"],
      "cwd": "C:/path/to/cloned/azure-diagram-mcp"
    }
  }
}
```

Requires Graphviz + following that repo’s README. For AgroGuard, the **committed PNG + generate script** is enough for GitHub.