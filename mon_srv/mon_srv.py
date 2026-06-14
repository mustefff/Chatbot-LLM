from mcp.server.fastmcp import FastMCP

# Initialiser le serveur MCP
mcp = FastMCP("mon_srv")

@mcp.tool()
def additionner(a: int, b: int) -> int:
    """
    Additionne deux nombres entiers et renvoie le résultat.
    
    Args:
        a: Premier nombre entier.
        b: Deuxième nombre entier.
    """
    return a + b

if __name__ == "__main__":
    mcp.run()
