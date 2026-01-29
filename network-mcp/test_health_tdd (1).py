#!/usr/bin/env python3
"""
TDD Health Check Implementation
================================
Following the TDD workflow from Video 3:
  1. Write the test (RED)
  2. Run it, watch it fail
  3. Implement the code (GREEN)
  4. Refactor and repeat

Usage:
    cd ~/PycharmProjects/MCP_LAB/network-mcp
    uv run python test_health_tdd.py

Run this BEFORE implementing the health check functions to see the tests fail,
then implement the functions and run again to see them pass.
"""

import asyncio
import sys
import os

# Colors for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
CYAN = '\033[96m'
RESET = '\033[0m'
BOLD = '\033[1m'

def header(msg):
    print(f"\n{BOLD}{YELLOW}{'='*60}{RESET}")
    print(f"{BOLD}{YELLOW}{msg}{RESET}")
    print(f"{BOLD}{YELLOW}{'='*60}{RESET}\n")

def subheader(msg):
    print(f"\n{CYAN}{'-'*50}{RESET}")
    print(f"{CYAN}{msg}{RESET}")
    print(f"{CYAN}{'-'*50}{RESET}\n")

def success(msg):
    print(f"{GREEN}✓ PASS: {msg}{RESET}")

def fail(msg):
    print(f"{RED}✗ FAIL: {msg}{RESET}")

def info(msg):
    print(f"{CYAN}ℹ {msg}{RESET}")


async def run_tests():
    """Run all TDD tests for health check implementation."""
    
    results = []
    
    header("TDD HEALTH CHECK TESTS")
    info("Testing health check implementation...")
    info("If tests fail, implement the missing functionality!\n")

    # =========================================================================
    # TEST 1: Health check models exist
    # =========================================================================
    subheader("TEST 1: HealthCheckResult model exists")
    try:
        from server import HealthCheckResult
        
        # Test that we can create a HealthCheckResult
        check = HealthCheckResult(
            name="Test Check",
            status="PASS",
            message="Test message",
            value="100%",
            threshold="warn>80%"
        )
        
        assert check.name == "Test Check"
        assert check.status == "PASS"
        assert check.message == "Test message"
        
        success("HealthCheckResult model exists and works")
        results.append(True)
        
    except ImportError:
        fail("HealthCheckResult not found in server.py")
        info("Add this to server.py:")
        print("""
    class HealthCheckResult(BaseModel):
        name: str = Field(..., description="Name of the check")
        status: str = Field(..., description="PASS, WARN, or FAIL")
        message: str = Field(..., description="Details about the check result")
        value: str = Field(default="", description="The measured value")
        threshold: str = Field(default="", description="The threshold used")
        """)
        results.append(False)
    except Exception as e:
        fail(f"HealthCheckResult error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 2: DeviceHealthReport model exists
    # =========================================================================
    subheader("TEST 2: DeviceHealthReport model exists")
    try:
        from server import DeviceHealthReport, HealthCheckResult
        
        # Test that we can create a DeviceHealthReport
        report = DeviceHealthReport(
            device="r1",
            overall_status="HEALTHY",
            checks=[
                HealthCheckResult(name="CPU", status="PASS", message="OK")
            ],
            timestamp="2025-01-26T12:00:00"
        )
        
        assert report.device == "r1"
        assert report.overall_status == "HEALTHY"
        assert len(report.checks) == 1
        
        success("DeviceHealthReport model exists and works")
        results.append(True)
        
    except ImportError:
        fail("DeviceHealthReport not found in server.py")
        info("Add this to server.py:")
        print("""
    class DeviceHealthReport(BaseModel):
        device: str = Field(..., description="Device name")
        overall_status: str = Field(..., description="HEALTHY, DEGRADED, or CRITICAL")
        checks: list[HealthCheckResult] = Field(..., description="Individual check results")
        timestamp: str = Field(..., description="When the check was run")
        """)
        results.append(False)
    except Exception as e:
        fail(f"DeviceHealthReport error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 3: THRESHOLDS constant exists
    # =========================================================================
    subheader("TEST 3: THRESHOLDS constant exists")
    try:
        from server import THRESHOLDS
        
        # Verify required thresholds exist
        assert "cpu_warning" in THRESHOLDS, "Missing cpu_warning"
        assert "cpu_critical" in THRESHOLDS, "Missing cpu_critical"
        assert "memory_warning" in THRESHOLDS, "Missing memory_warning"
        assert "memory_critical" in THRESHOLDS, "Missing memory_critical"
        assert "interface_errors" in THRESHOLDS, "Missing interface_errors"
        
        # Verify they're sensible values
        assert THRESHOLDS["cpu_warning"] < THRESHOLDS["cpu_critical"]
        assert THRESHOLDS["memory_warning"] < THRESHOLDS["memory_critical"]
        
        success(f"THRESHOLDS exists with correct keys: {list(THRESHOLDS.keys())}")
        results.append(True)
        
    except ImportError:
        fail("THRESHOLDS not found in server.py")
        info("Add this to server.py:")
        print("""
    THRESHOLDS = {
        "cpu_warning": 70,
        "cpu_critical": 90,
        "memory_warning": 80,
        "memory_critical": 95,
        "interface_errors": 100,
    }
        """)
        results.append(False)
    except AssertionError as e:
        fail(f"THRESHOLDS missing key: {e}")
        results.append(False)
    except Exception as e:
        fail(f"THRESHOLDS error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 4: parse_cpu_check function exists and works
    # =========================================================================
    subheader("TEST 4: parse_cpu_check function works")
    try:
        from server import parse_cpu_check, HealthCheckResult
        
        # Test with sample output
        sample_output = "CPU utilization for five seconds: 0%/0%; one minute: 0%; five minutes: 1%"
        result = parse_cpu_check(sample_output)
        
        assert isinstance(result, HealthCheckResult), "Should return HealthCheckResult"
        assert result.name == "CPU Utilization", f"Name should be 'CPU Utilization', got '{result.name}'"
        assert result.status == "PASS", f"1% CPU should be PASS, got {result.status}"
        assert "1%" in result.value, f"Value should contain '1%', got '{result.value}'"
        
        success("parse_cpu_check works correctly")
        results.append(True)
        
    except ImportError:
        fail("parse_cpu_check not found in server.py")
        info("Implement the parse_cpu_check function")
        results.append(False)
    except AssertionError as e:
        fail(f"parse_cpu_check assertion failed: {e}")
        results.append(False)
    except Exception as e:
        fail(f"parse_cpu_check error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 5: parse_cpu_check handles high CPU correctly
    # =========================================================================
    subheader("TEST 5: parse_cpu_check handles high CPU (threshold test)")
    try:
        from server import parse_cpu_check, THRESHOLDS
        
        # Test WARNING threshold
        warn_output = f"CPU utilization for five seconds: 0%/0%; one minute: 0%; five minutes: {THRESHOLDS['cpu_warning'] + 5}%"
        result = parse_cpu_check(warn_output)
        assert result.status == "WARN", f"CPU at {THRESHOLDS['cpu_warning'] + 5}% should be WARN, got {result.status}"
        
        # Test CRITICAL threshold
        crit_output = f"CPU utilization for five seconds: 0%/0%; one minute: 0%; five minutes: {THRESHOLDS['cpu_critical'] + 5}%"
        result = parse_cpu_check(crit_output)
        assert result.status == "FAIL", f"CPU at {THRESHOLDS['cpu_critical'] + 5}% should be FAIL, got {result.status}"
        
        success("parse_cpu_check correctly applies thresholds")
        results.append(True)
        
    except ImportError:
        fail("parse_cpu_check or THRESHOLDS not found")
        results.append(False)
    except AssertionError as e:
        fail(f"Threshold test failed: {e}")
        results.append(False)
    except Exception as e:
        fail(f"Error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 6: parse_memory_check function exists and works
    # =========================================================================
    subheader("TEST 6: parse_memory_check function works")
    try:
        from server import parse_memory_check, HealthCheckResult
        
        # Test with sample output
        sample_output = """
Load Average
 Slot  Status  1-Min  5-Min 15-Min
RP0 Healthy   0.26   0.35   0.32

Memory (kB)
 Slot  Status    Total     Used (Pct)     Free (Pct) Committed (Pct)
RP0 Healthy  8137648  3698044 (45%)  4439604 (55%)   5765498 (71%)
        """
        result = parse_memory_check(sample_output)
        
        assert isinstance(result, HealthCheckResult), "Should return HealthCheckResult"
        assert result.name == "Memory Utilization", f"Name should be 'Memory Utilization', got '{result.name}'"
        assert result.status in ["PASS", "WARN", "FAIL"], f"Invalid status: {result.status}"
        
        success("parse_memory_check works correctly")
        results.append(True)
        
    except ImportError:
        fail("parse_memory_check not found in server.py")
        info("Implement the parse_memory_check function")
        results.append(False)
    except AssertionError as e:
        fail(f"parse_memory_check assertion failed: {e}")
        results.append(False)
    except Exception as e:
        fail(f"parse_memory_check error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 7: parse_interface_check function exists and works
    # =========================================================================
    subheader("TEST 7: parse_interface_check function works")
    try:
        from server import parse_interface_check, HealthCheckResult
        
        # Test with sample output - all up
        sample_output = """Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet1       unassigned      YES NVRAM  up                    up      
GigabitEthernet2       10.0.0.1        YES NVRAM  up                    up      
        """
        result = parse_interface_check(sample_output)
        
        assert isinstance(result, HealthCheckResult), "Should return HealthCheckResult"
        assert result.name == "Interface Status", f"Name should be 'Interface Status', got '{result.name}'"
        assert result.status == "PASS", f"All interfaces up should be PASS, got {result.status}"
        
        # Test with some down
        down_output = """Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet1       unassigned      YES NVRAM  up                    up      
GigabitEthernet2       10.0.0.1        YES NVRAM  administratively down down    
        """
        result = parse_interface_check(down_output)
        assert result.status == "WARN", f"Interface down should be WARN, got {result.status}"
        
        success("parse_interface_check works correctly")
        results.append(True)
        
    except ImportError:
        fail("parse_interface_check not found in server.py")
        info("Implement the parse_interface_check function")
        results.append(False)
    except AssertionError as e:
        fail(f"parse_interface_check assertion failed: {e}")
        results.append(False)
    except Exception as e:
        fail(f"parse_interface_check error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 8: parse_error_check function exists and works
    # =========================================================================
    subheader("TEST 8: parse_error_check function works")
    try:
        from server import parse_error_check, HealthCheckResult
        
        # Test with no errors
        sample_output = """GigabitEthernet1 is up, line protocol is up
     0 input errors, 0 CRC, 0 frame, 0 overrun, 0 ignored
     0 output errors, 0 collisions, 0 interface resets
        """
        result = parse_error_check(sample_output)
        
        assert isinstance(result, HealthCheckResult), "Should return HealthCheckResult"
        assert result.name == "Interface Errors", f"Name should be 'Interface Errors', got '{result.name}'"
        assert result.status == "PASS", f"No errors should be PASS, got {result.status}"
        
        success("parse_error_check works correctly")
        results.append(True)
        
    except ImportError:
        fail("parse_error_check not found in server.py")
        info("Implement the parse_error_check function")
        results.append(False)
    except AssertionError as e:
        fail(f"parse_error_check assertion failed: {e}")
        results.append(False)
    except Exception as e:
        fail(f"parse_error_check error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 9: parse_route_check function exists and works
    # =========================================================================
    subheader("TEST 9: parse_route_check function works")
    try:
        from server import parse_route_check, HealthCheckResult
        
        # Test with routes present
        sample_output = """IP routing table name is default (0x0)
IP routing table maximum-paths is 32
Route Source    Networks    Subnets     Replicates  Overhead    Memory (bytes)
application     0           0           0           0           0
connected       0           4           0           384         1216
static          0           0           0           0           0
Total           0           4           0           384         1216
        """
        result = parse_route_check(sample_output)
        
        assert isinstance(result, HealthCheckResult), "Should return HealthCheckResult"
        assert result.name == "Routing Table", f"Name should be 'Routing Table', got '{result.name}'"
        assert result.status == "PASS", f"Routes present should be PASS, got {result.status}"
        
        success("parse_route_check works correctly")
        results.append(True)
        
    except ImportError:
        fail("parse_route_check not found in server.py")
        info("Implement the parse_route_check function")
        results.append(False)
    except AssertionError as e:
        fail(f"parse_route_check assertion failed: {e}")
        results.append(False)
    except Exception as e:
        fail(f"parse_route_check error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 10: run_health_check tool exists
    # =========================================================================
    subheader("TEST 10: run_health_check tool exists")
    try:
        from server import run_health_check
        import inspect
        
        # Verify it's async
        assert inspect.iscoroutinefunction(run_health_check), "run_health_check should be async"
        
        success("run_health_check tool exists and is async")
        results.append(True)
        
    except ImportError:
        fail("run_health_check not found in server.py")
        info("Add the @mcp.tool decorated run_health_check function")
        results.append(False)
    except AssertionError as e:
        fail(f"run_health_check error: {e}")
        results.append(False)
    except Exception as e:
        fail(f"Error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 11: run_health_check returns error for unknown device
    # =========================================================================
    subheader("TEST 11: run_health_check handles unknown device")
    try:
        from server import run_health_check
        
        result = await run_health_check("unknown_device")
        
        assert "Error" in result or "error" in result.lower(), "Should return error for unknown device"
        assert "unknown" in result.lower() or "available" in result.lower(), "Should mention device is unknown"
        
        success("run_health_check correctly rejects unknown devices")
        results.append(True)
        
    except ImportError:
        fail("run_health_check not found")
        results.append(False)
    except AssertionError as e:
        fail(f"Unknown device handling failed: {e}")
        results.append(False)
    except Exception as e:
        fail(f"Error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 12: run_health_check_all tool exists
    # =========================================================================
    subheader("TEST 12: run_health_check_all tool exists")
    try:
        from server import run_health_check_all
        import inspect
        
        assert inspect.iscoroutinefunction(run_health_check_all), "run_health_check_all should be async"
        
        success("run_health_check_all tool exists and is async")
        results.append(True)
        
    except ImportError:
        fail("run_health_check_all not found in server.py")
        info("Add the @mcp.tool decorated run_health_check_all function")
        results.append(False)
    except AssertionError as e:
        fail(f"run_health_check_all error: {e}")
        results.append(False)
    except Exception as e:
        fail(f"Error: {e}")
        results.append(False)

    # =========================================================================
    # TEST 13: INTEGRATION - run_health_check against real device
    # =========================================================================
    subheader("TEST 13: INTEGRATION - run_health_check on r1 (live device)")
    try:
        from server import run_health_check
        
        info("Connecting to r1... (this may take a few seconds)")
        result = await run_health_check("r1")
        
        # Verify we got a health report
        assert "HEALTH REPORT" in result, "Should contain HEALTH REPORT header"
        assert "R1" in result.upper(), "Should mention device r1"
        assert any(status in result for status in ["HEALTHY", "DEGRADED", "CRITICAL"]), "Should have overall status"
        assert "CPU" in result, "Should include CPU check"
        assert "Memory" in result, "Should include Memory check"
        
        print(result)  # Show the actual output
        
        success("run_health_check works against live device!")
        results.append(True)
        
    except ImportError:
        fail("run_health_check not found")
        results.append(False)
    except AssertionError as e:
        fail(f"Integration test failed: {e}")
        results.append(False)
    except Exception as e:
        fail(f"Connection/execution error: {e}")
        info("Make sure r1 (10.255.255.32) is reachable and credentials are correct")
        results.append(False)

    # =========================================================================
    # SUMMARY
    # =========================================================================
    header("TEST SUMMARY")
    
    passed = sum(results)
    total = len(results)
    
    print(f"Passed: {passed}/{total}")
    print()
    
    if passed == total:
        print(f"{GREEN}{BOLD}🎉 ALL TESTS PASSED!{RESET}")
        print(f"\n{CYAN}Your health check implementation is complete.{RESET}")
        print(f"{CYAN}Try it with Claude Code: \"Is r1 healthy?\"{RESET}")
        return 0
    elif passed == 0:
        print(f"{RED}{BOLD}All tests failed - implementation not started{RESET}")
        print(f"\n{YELLOW}This is expected if you're following TDD!{RESET}")
        print(f"{YELLOW}Start implementing the models and functions.{RESET}")
        return 1
    else:
        print(f"{YELLOW}{BOLD}Some tests passed - keep implementing!{RESET}")
        print(f"\n{CYAN}Follow the TDD cycle:{RESET}")
        print(f"  1. See which test failed")
        print(f"  2. Implement just enough to make it pass")
        print(f"  3. Run tests again")
        print(f"  4. Repeat until all green!")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(run_tests()))
