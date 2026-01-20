# Network MCP Server with pyATS

An MCP (Model Context Protocol) server that enables AI assistants to interact with Cisco network devices using structured data parsing via pyATS/Genie.

## Features

- **list_devices** - List available network devices
- **run_show_command** - Execute show commands and return raw output
- **parse_command** - Parse show commands into structured data using pyATS
- **learn_feature** - Learn device features (interfaces, OSPF, BGP, routing, etc.)
- **send_config** - Push configuration to devices

## Requirements

- Python 3.13+
- Network devices accessible via SSH (Cisco IOS-XE tested)
- [uv](https://github.com/astral-sh/uv) package manager

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/network-mcp.git
cd network-mcp

# Install dependencies
uv sync
```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
LAB_USERNAME=admin
LAB_PASSWORD=your_password
```

### Device Inventory

Edit `server.py` to configure your devices:

```python
DEVICES = {
    "r1": {"host": "10.255.255.32", "platform": "cisco_iosxe"},
    "r2": {"host": "10.255.255.33", "platform": "cisco_iosxe"},
}
```

### MCP Server Registration

```bash
# Add to Claude Code (user-level, available in all projects)
claude mcp add network_mcp -s user -- uv run --directory /path/to/network-mcp python server.py

# Verify connection
claude mcp list
```

## Usage

### With Claude Code

Once registered, Claude Code can use the tools directly:

```
"List all devices in the lab"
"Show me the interfaces on r1"
"Parse the routing table on r2"
"Configure a loopback interface on r1"
```

### Testing Standalone

```bash
# Run the TDD test suite
uv run python test_tools.py

# Individual tool tests
uv run python -c "
import asyncio
from server import list_devices
print(asyncio.run(list_devices()))
"
```

## Project Structure

```
network-mcp/
├── server.py          # MCP server with all tools
├── test_tools.py      # TDD test suite
├── pyproject.toml     # Dependencies
└── README.md
```

## Dependencies

- `mcp` - Model Context Protocol SDK
- `python-dotenv` - Environment variable management
- `scrapli[asyncssh]` - Async SSH connections to devices
- `pyats[full]` - Cisco pyATS/Genie for structured parsing

## Supported pyATS Features

Features available with `learn_feature`:
- `interface` - Interface details
- `ospf` - OSPF state and neighbors
- `bgp` - BGP state and neighbors
- `routing` - Routing table
- `vlan` - VLAN configuration
- `arp` - ARP table
- `acl` - Access control lists
- `ntp` - NTP configuration

## License

MIT
