import os
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from scrapli import AsyncScrapli
from pydantic import BaseModel, Field

# load environment variable from .env
load_dotenv()

# Initialize MCP server
mcp = FastMCP("network-mcp")

# Device Inventory - in prod this comes NetBox
DEVICES = {
    "r1": {"host": "10.255.255.32", "platform": "cisco_iosxe"},
    "r2": {"host": "10.255.255.33", "platform": "cisco_iosxe"},
}

# Cred from env - never hardcode these
USERNAME = os.environ.get("LAB_USERNAME", "admin")
PASSWORD = os.environ.get("LAB_PASSWORD")

class DeviceCommand(BaseModel):
    """Input model for running commands on devices."""
    device: str = Field(..., description="Device name (r1, r2)")
    command: str = Field(..., description= "Show command to execute")

@mcp.tool(name="run_show_command")
async def run_show_command(params: DeviceCommand) -> str:
    """Execute a show command on a network device and return the output"""
    if params.device not in DEVICES:
        return f"Error: unknown device. Available: {list(DEVICES.keys())}"

    device_info = DEVICES[params.device]

    conn_params = {
        "host": device_info["host"],
        "platform": device_info["platform"],
        "auth_username": USERNAME,
        "auth_password": PASSWORD,
        "auth_strict_key": False,
        "transport": "asyncssh",
        "timeout_socket": 10,
        "timeout_transport": 10,
    }

    async with AsyncScrapli(**conn_params) as conn:
        result = await conn.send_command(params.command)
        return result.result

@mcp.tool(name="list_devices")
async def list_devices() -> str:
    """List all devices in the lab"""
    output = "Available Devices:\n"
    for name, info in DEVICES.items():
        output += f"  - {name}: {info['host']}\n"
    return output

if __name__ == "__main__":
    mcp.run()
