import os
import asyncio
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from scrapli import AsyncScrapli
from pydantic import BaseModel, Field
from genie.testbed import load as load_testbed

# load environment variable from .env
load_dotenv()

# Initialize MCP server
mcp = FastMCP("network-mcp")

# Device Inventory - in prod this comes NetBox or other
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
    command: str = Field(..., description="Show command to execute")


class DeviceFeature(BaseModel):
    """Input model for learning device features with pyATS."""
    device: str = Field(..., description="Device name (r1, r2)")
    feature: str = Field(..., description="Feature to learn (interface, ospf, bgp, routing, vlan, etc.)")


class DeviceConfig(BaseModel):
    """Input model for sending configuration to devices."""
    device: str = Field(..., description="Device name (r1, r2)")
    config: list[str] = Field(..., description="List of configuration commands to send")


def build_testbed(device_name: str, host: str) -> dict:
    """Build a pyATS testbed dictionary for a single device."""
    return {
        "testbed": {"name": "dynamic_testbed"},
        "devices": {
            device_name: {
                "os": "iosxe",
                "type": "router",
                "connections": {
                    "default": {
                        "protocol": "ssh",
                        "ip": host,
                    }
                },
                "credentials": {
                    "default": {
                        "username": USERNAME,
                        "password": PASSWORD,
                    }
                },
            }
        },
    }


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


@mcp.tool(name="learn_feature")
async def learn_feature(params: DeviceFeature) -> str:
    """Use pyATS/Genie to learn a feature from a network device and return structured data"""
    if params.device not in DEVICES:
        return f"Error: unknown device. Available: {list(DEVICES.keys())}"

    device_info = DEVICES[params.device]
    device_name = params.device
    feature = params.feature

    def sync_learn() -> dict:
        """Synchronous pyATS operations run in thread pool."""
        testbed_dict = build_testbed(device_name, device_info["host"])
        testbed = load_testbed(testbed_dict)
        device = testbed.devices[device_name]
        device.connect(log_stdout=False, learn_hostname=True)
        try:
            learned = device.learn(feature)
            return learned.info
        finally:
            device.disconnect()

    try:
        result = await asyncio.to_thread(sync_learn)
        return str(result)
    except Exception as e:
        return f"Error learning {feature}: {str(e)}"


@mcp.tool(name="parse_command")
async def parse_command(params: DeviceCommand) -> str:
    """Run a show command and return pyATS/Genie parsed structured output"""
    if params.device not in DEVICES:
        return f"Error: unknown device. Available: {list(DEVICES.keys())}"

    device_info = DEVICES[params.device]
    device_name = params.device
    command = params.command

    def sync_parse() -> dict:
        """Synchronous pyATS operations run in thread pool."""
        testbed_dict = build_testbed(device_name, device_info["host"])
        testbed = load_testbed(testbed_dict)
        device = testbed.devices[device_name]
        device.connect(log_stdout=False, learn_hostname=True)
        try:
            parsed = device.parse(command)
            return parsed
        finally:
            device.disconnect()

    try:
        result = await asyncio.to_thread(sync_parse)
        return str(result)
    except Exception as e:
        return f"Error parsing command: {str(e)}"


@mcp.tool(name="send_config")
async def send_config(params: DeviceConfig) -> str:
    """Send configuration commands to a network device"""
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

    try:
        async with AsyncScrapli(**conn_params) as conn:
            result = await conn.send_configs(params.config)
            if result.failed:
                return f"Configuration failed: {result.result}"
            return f"Configuration applied successfully:\n{result.result}"
    except Exception as e:
        return f"Error sending config: {str(e)}"


if __name__ == "__main__":
    mcp.run()
