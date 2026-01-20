"""
TDD Test Script for Network MCP Server
Run each tool and verify output
"""
import asyncio
import sys

# Add color output for terminal
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
RESET = '\033[0m'
BOLD = '\033[1m'


def header(msg):
    print(f"\n{BOLD}{YELLOW}{'='*60}{RESET}")
    print(f"{BOLD}{YELLOW}{msg}{RESET}")
    print(f"{BOLD}{YELLOW}{'='*60}{RESET}\n")


def success(msg):
    print(f"{GREEN}✓ {msg}{RESET}")


def fail(msg):
    print(f"{RED}✗ {msg}{RESET}")


async def main():
    # Import after path setup
    from server import (
        list_devices,
        run_show_command,
        learn_feature,
        parse_command,
        send_config,
        DeviceCommand,
        DeviceFeature,
        DeviceConfig
    )

    results = []

    # Test 1: list_devices
    header("TEST 1: list_devices")
    try:
        result = await list_devices()
        print(result)
        if "r1" in result and "r2" in result:
            success("list_devices returned both devices")
            results.append(True)
        else:
            fail("list_devices missing devices")
            results.append(False)
    except Exception as e:
        fail(f"list_devices failed: {e}")
        results.append(False)

    # Test 2: run_show_command
    header("TEST 2: run_show_command")
    try:
        params = DeviceCommand(device='r1', command='show version | include Software')
        result = await run_show_command(params)
        print(result[:500])
        if "Software" in result or "IOS" in result:
            success("run_show_command returned version info")
            results.append(True)
        else:
            fail("run_show_command unexpected output")
            results.append(False)
    except Exception as e:
        fail(f"run_show_command failed: {e}")
        results.append(False)

    # Test 3: parse_command (pyATS)
    header("TEST 3: parse_command (pyATS structured parsing)")
    try:
        params = DeviceCommand(device='r1', command='show ip interface brief')
        result = await parse_command(params)
        print(result[:800])
        if "interface" in result and "GigabitEthernet" in result:
            success("parse_command returned structured data")
            results.append(True)
        else:
            fail("parse_command unexpected output")
            results.append(False)
    except Exception as e:
        fail(f"parse_command failed: {e}")
        results.append(False)

    # Test 4: learn_feature (pyATS)
    header("TEST 4: learn_feature (pyATS feature learning)")
    try:
        params = DeviceFeature(device='r1', feature='interface')
        result = await learn_feature(params)
        print(result[:1000])
        if "oper_status" in result or "bandwidth" in result:
            success("learn_feature returned interface details")
            results.append(True)
        else:
            fail("learn_feature unexpected output")
            results.append(False)
    except Exception as e:
        fail(f"learn_feature failed: {e}")
        results.append(False)

    # Test 5: send_config
    header("TEST 5: send_config (apply configuration)")
    try:
        params = DeviceConfig(
            device='r1',
            config=[
                'interface Loopback99',
                'description MCP_TDD_TEST',
                'ip address 99.99.99.99 255.255.255.255'
            ]
        )
        result = await send_config(params)
        print(result)
        if "successfully" in result.lower():
            success("send_config applied configuration")
            results.append(True)
        else:
            fail("send_config may have failed")
            results.append(False)
    except Exception as e:
        fail(f"send_config failed: {e}")
        results.append(False)

    # Test 6: Verify config was applied
    header("TEST 6: Verify configuration (show run)")
    try:
        params = DeviceCommand(device='r1', command='show run interface Loopback99')
        result = await run_show_command(params)
        print(result)
        if "MCP_TDD_TEST" in result and "99.99.99.99" in result:
            success("Configuration verified on device")
            results.append(True)
        else:
            fail("Configuration not found")
            results.append(False)
    except Exception as e:
        fail(f"Verification failed: {e}")
        results.append(False)

    # Test 7: Cleanup - remove test config
    header("TEST 7: Cleanup (remove test config)")
    try:
        params = DeviceConfig(
            device='r1',
            config=['no interface Loopback99']
        )
        result = await send_config(params)
        print(result)
        if "successfully" in result.lower():
            success("Cleanup completed")
            results.append(True)
        else:
            fail("Cleanup may have failed")
            results.append(False)
    except Exception as e:
        fail(f"Cleanup failed: {e}")
        results.append(False)

    # Summary
    header("TEST SUMMARY")
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    if passed == total:
        success("ALL TESTS PASSED!")
        return 0
    else:
        fail(f"{total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
