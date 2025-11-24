#!/usr/bin/env python3
"""
Test suite for Clayboard MCP Server

Run this to verify everything works before deploying.
"""

import sys
import time
import pyperclip
from clipboard_server import (
    _read_clipboard_impl as read_clipboard,
    _write_clipboard_impl as write_clipboard,
    _get_clipboard_history_impl as get_clipboard_history,
    _wait_for_clipboard_change_impl as wait_for_clipboard_change,
    get_clipboard_hash,
    get_platform_info,
    clipboard_history
)


def print_test(test_name: str, status: str, message: str = ""):
    """Pretty print test results."""
    symbols = {"PASS": "✅", "FAIL": "❌", "INFO": "ℹ️", "WARN": "⚠️"}
    symbol = symbols.get(status, "•")
    print(f"{symbol} {test_name}: {status}")
    if message:
        print(f"   {message}")
    print()


def test_platform_detection():
    """Test platform detection."""
    print("=" * 60)
    print("TEST 1: Platform Detection")
    print("=" * 60)

    try:
        info = get_platform_info()
        print_test("Platform Detection", "PASS", f"Detected: {info}")
        return True
    except Exception as e:
        print_test("Platform Detection", "FAIL", str(e))
        return False


def test_basic_read_write():
    """Test basic clipboard read/write operations."""
    print("=" * 60)
    print("TEST 2: Basic Read/Write Operations")
    print("=" * 60)

    test_content = "Hello from Clayboard MCP Server! 🎉"

    try:
        # Test write
        result = write_clipboard(test_content)
        if "Successfully copied" not in result:
            print_test("Write Operation", "FAIL", result)
            return False
        print_test("Write Operation", "PASS", f"Wrote {len(test_content)} characters")

        # Test read
        read_result = read_clipboard()
        if read_result != test_content:
            print_test("Read Operation", "FAIL", f"Expected: {test_content}, Got: {read_result}")
            return False
        print_test("Read Operation", "PASS", f"Read matches written content")

        return True
    except Exception as e:
        print_test("Read/Write Operations", "FAIL", str(e))
        return False


def test_clipboard_history():
    """Test clipboard history tracking."""
    print("=" * 60)
    print("TEST 3: Clipboard History Tracking")
    print("=" * 60)

    try:
        # Clear history by accessing the deque directly
        clipboard_history.clear()

        # Write multiple items
        test_items = [
            "First item",
            "Second item",
            "Third item"
        ]

        for item in test_items:
            write_clipboard(item)
            time.sleep(0.1)  # Small delay to ensure different timestamps

        # Get history
        history = get_clipboard_history()

        if "[HISTORY_EMPTY]" in history:
            print_test("Clipboard History", "FAIL", "History should not be empty")
            return False

        # Check that all items appear in history
        all_present = all(item in history for item in test_items)

        if all_present:
            print_test("Clipboard History", "PASS", f"All {len(test_items)} items tracked")
            print(f"   History preview:\n{history[:300]}...")
            return True
        else:
            print_test("Clipboard History", "FAIL", "Not all items found in history")
            return False

    except Exception as e:
        print_test("Clipboard History", "FAIL", str(e))
        return False


def test_hash_detection():
    """Test clipboard change detection using hashing."""
    print("=" * 60)
    print("TEST 4: Clipboard Change Detection (Hash)")
    print("=" * 60)

    try:
        # Set initial content
        write_clipboard("Content A")
        hash_a = get_clipboard_hash()

        # Change content
        write_clipboard("Content B")
        hash_b = get_clipboard_hash()

        if hash_a != hash_b:
            print_test("Hash Change Detection", "PASS", "Hashes differ correctly")
            print(f"   Hash A: {hash_a[:16]}...")
            print(f"   Hash B: {hash_b[:16]}...")
            return True
        else:
            print_test("Hash Change Detection", "FAIL", "Hashes should be different")
            return False
    except Exception as e:
        print_test("Hash Change Detection", "FAIL", str(e))
        return False


def test_unicode_support():
    """Test Unicode and special characters."""
    print("=" * 60)
    print("TEST 5: Unicode and Special Characters")
    print("=" * 60)

    test_cases = [
        "Hello 世界",
        "Emoji: 🎉🚀💻🎯",
        "Special: ñ é ü ö à",
        "Symbols: © ® ™ € £ ¥"
    ]

    all_passed = True
    for test_case in test_cases:
        try:
            write_clipboard(test_case)
            result = read_clipboard()
            if result == test_case:
                print_test(f"Unicode Test: {test_case[:20]}", "PASS")
            else:
                print_test(f"Unicode Test: {test_case[:20]}", "FAIL", f"Got: {result}")
                all_passed = False
        except Exception as e:
            print_test(f"Unicode Test: {test_case[:20]}", "FAIL", str(e))
            all_passed = False

    return all_passed


def test_large_content():
    """Test handling of large clipboard content."""
    print("=" * 60)
    print("TEST 6: Large Content Handling")
    print("=" * 60)

    try:
        # Generate ~100KB of content
        large_content = "A" * 102400

        result = write_clipboard(large_content)
        if "Successfully copied" in result:
            read_result = read_clipboard()
            if len(read_result) == len(large_content):
                print_test("Large Content", "PASS", f"Successfully handled {len(large_content):,} characters")
                return True
            else:
                print_test("Large Content", "FAIL", f"Size mismatch: {len(read_result)} vs {len(large_content)}")
                return False
        else:
            print_test("Large Content", "FAIL", result)
            return False
    except Exception as e:
        print_test("Large Content", "FAIL", str(e))
        return False


def test_empty_clipboard():
    """Test handling of empty clipboard."""
    print("=" * 60)
    print("TEST 7: Empty Clipboard Handling")
    print("=" * 60)

    try:
        # Clear clipboard by writing empty string
        pyperclip.copy("")
        result = read_clipboard()

        if "[CLIPBOARD_EMPTY]" in result:
            print_test("Empty Clipboard", "PASS", "Correctly detected empty clipboard")
            return True
        else:
            print_test("Empty Clipboard", "FAIL", f"Unexpected result: {result}")
            return False
    except Exception as e:
        print_test("Empty Clipboard", "FAIL", str(e))
        return False


def test_wait_for_change_timeout():
    """Test wait_for_clipboard_change timeout functionality."""
    print("=" * 60)
    print("TEST 8: Wait for Change (Timeout)")
    print("=" * 60)

    try:
        # Set initial clipboard
        write_clipboard("Initial content")

        print("   Testing timeout (will wait 3 seconds)...")
        start = time.time()
        result = wait_for_clipboard_change(timeout_seconds=3)
        elapsed = time.time() - start

        if "[TIMEOUT]" in result and 2.5 <= elapsed <= 3.5:
            print_test("Wait Timeout", "PASS", f"Timed out correctly after {elapsed:.1f}s")
            return True
        else:
            print_test("Wait Timeout", "FAIL", f"Unexpected result or timing: {elapsed:.1f}s")
            return False
    except Exception as e:
        print_test("Wait Timeout", "FAIL", str(e))
        return False


def test_history_deduplication():
    """Test that duplicate clipboard entries are not added to history."""
    print("=" * 60)
    print("TEST 9: History Deduplication")
    print("=" * 60)

    try:
        # Clear history
        clipboard_history.clear()

        # Write same content multiple times
        write_clipboard("Duplicate content")
        initial_count = len(clipboard_history)

        write_clipboard("Duplicate content")
        write_clipboard("Duplicate content")

        final_count = len(clipboard_history)

        if initial_count == final_count == 1:
            print_test("Deduplication", "PASS", "Duplicate entries correctly prevented")
            return True
        else:
            print_test("Deduplication", "FAIL", f"Expected 1 entry, got {final_count}")
            return False
    except Exception as e:
        print_test("Deduplication", "FAIL", str(e))
        return False


def run_all_tests():
    """Run all tests and report results."""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 12 + "CLAYBOARD MCP SERVER - TEST SUITE" + " " * 13 + "║")
    print("╚" + "=" * 58 + "╝")
    print("\n")

    tests = [
        ("Platform Detection", test_platform_detection),
        ("Basic Read/Write", test_basic_read_write),
        ("Clipboard History", test_clipboard_history),
        ("Hash Detection", test_hash_detection),
        ("Unicode Support", test_unicode_support),
        ("Large Content", test_large_content),
        ("Empty Clipboard", test_empty_clipboard),
        ("Wait Timeout", test_wait_for_change_timeout),
        ("History Deduplication", test_history_deduplication),
    ]

    results = []

    for test_name, test_func in tests:
        try:
            passed = test_func()
            results.append((test_name, passed))
        except Exception as e:
            print_test(test_name, "FAIL", f"Unexpected error: {e}")
            results.append((test_name, False))

    # Summary
    print("\n")
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")

    print("\n")
    print(f"Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Ready for production.")
        return 0
    else:
        print(f"⚠️  {total - passed} test(s) failed. Please review.")
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
