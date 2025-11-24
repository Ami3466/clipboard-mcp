# Clayboard Time Machine - Clipboard History Feature

## Overview

Your clipboard server has been upgraded with **Time Machine** capabilities - it now automatically tracks the last 15 unique things you copy, allowing you (and the AI) to go back in time and retrieve clipboard content from minutes or hours ago.

## How the Deque Memory Works

### What is a Deque?

A `deque` (double-ended queue) from Python's `collections` module is a specialized data structure that:

- Acts like a list but with efficient operations at both ends
- Supports a `maxlen` parameter for automatic size management
- **Automatically removes the oldest item when full** (FIFO - First In, First Out)

### Our Implementation

```python
from collections import deque

clipboard_history = deque(maxlen=15)
```

**How it behaves:**

1. **Empty State**: Starts with 0 items
2. **Growing Phase**: Items 1-15 are added normally
3. **Full State**: When you add the 16th item:
   - Item #1 (oldest) is automatically removed
   - Item #16 becomes the new entry
   - Total stays at 15 items
4. **Continuous Operation**: Always maintains the 15 most recent items

### Example Timeline

```
Copy 1: "Hello"          → History: [Hello]
Copy 2: "World"          → History: [Hello, World]
...
Copy 15: "API_KEY_123"   → History: [Hello, World, ..., API_KEY_123]
Copy 16: "New Item"      → History: [World, ..., API_KEY_123, New Item]
                             ↑ "Hello" was automatically removed
```

### Deduplication Logic

The server uses SHA-256 hashing to avoid duplicate consecutive entries:

```python
def _add_to_history(content: str) -> None:
    content_hash = hashlib.sha256(content.encode('utf-8')).hexdigest()

    if content_hash != _last_seen_hash:  # Only add if different
        clipboard_history.append(entry)
        _last_seen_hash = content_hash
```

**What this means:**
- Copying the same thing twice in a row → Only stored once
- Copying A, B, A → Stored as [A, B, A] (three separate entries)
- Prevents history pollution from accidental re-copies

## New Tools Available

### 1. `get_clipboard_history()`
**Purpose**: View all 15 history items with previews

**Returns**: Formatted list showing:
- Position number (1 = most recent)
- Timestamp (HH:MM:SS)
- Character count
- Preview (first 100 chars)

**Example Output:**
```
Clipboard History (Most Recent First):
======================================================================

[3] 14:23:45 | 156 chars
    sk-proj-abc123def456...

[2] 14:22:10 | 89 chars
    SELECT * FROM users WHERE status = 'active';

[1] 14:20:33 | 1,234 chars
    def process_payment(amount: float, currency: str):\n    \"\"\"Process...
```

### 2. `get_history_item(position: int)`
**Purpose**: Retrieve the FULL content of a specific history item

**Args**:
- `position`: 1 = most recent, 2 = second most recent, etc.

**Example**:
```python
get_history_item(3)  # Returns full content of the 3rd most recent item
```

### 3. `clear_history()`
**Purpose**: Wipe all history (for privacy/security)

**Note**: This does NOT clear your current clipboard, only the history buffer.

## Automatic Tracking

History tracking happens automatically in two scenarios:

### 1. Reading Clipboard (`read_clipboard`)
```python
@mcp.tool()
def read_clipboard() -> str:
    content = pyperclip.paste()
    _add_to_history(content)  # ← Automatic tracking
    return content
```

Every time the AI reads your clipboard, if the content is new/different, it's added to history.

### 2. Writing Clipboard (`write_clipboard`)
```python
@mcp.tool()
def write_clipboard(text: str) -> str:
    pyperclip.copy(text)
    _add_to_history(text)  # ← Automatic tracking
    return "✓ Successfully copied..."
```

Every time the AI writes to your clipboard, that content is added to history.

## Testing the Time Machine

### Test Scenario 1: Basic History Building

**Steps:**
1. Copy three different things manually (from any app):
   - Copy: `Hello World`
   - Copy: `print("Python")`
   - Copy: `sk-proj-abc123...` (fake API key)

2. In your AI chat, say:
   ```
   "Show me my clipboard history"
   ```

**Expected**: You should see all 3 items listed with timestamps.

### Test Scenario 2: Retrieve Specific Item

**Prompt:**
```
"Find the API key I copied three items ago"
```

**What happens:**
1. AI calls `get_clipboard_history()` to see all items
2. AI identifies position 3 as the API key
3. AI calls `get_history_item(3)` to retrieve full content
4. AI shows you the API key

### Test Scenario 3: Mixed Sources (Manual + AI)

**Steps:**
1. Manually copy: `user@example.com`
2. Ask AI: `"Generate a random UUID and copy it to my clipboard"`
3. Manually copy: `password123`
4. Ask AI: `"What are the last 3 things in my clipboard history?"`

**Expected**: History shows all 3 items (email, UUID, password) in order.

### Test Scenario 4: History Privacy

**Prompt:**
```
"I just copied a sensitive password. Show me the history, then clear it for security."
```

**Expected:**
1. AI shows history with the password
2. AI calls `clear_history()`
3. Confirmation: "Removed X items"
4. Your current clipboard still has the password (only history was cleared)

## Advanced Use Cases

### Use Case 1: Code Snippet Collection
```
"I'm going to copy 5 different SQL queries from StackOverflow.
After I'm done, show me all of them and help me pick the best one."
```

### Use Case 2: API Key Retrieval
```
"I copied an API key 10 minutes ago before copying other stuff.
Can you find it and format it as an environment variable?"
```

### Use Case 3: Error Message Analysis
```
"I copied three different error messages while debugging.
Show me all of them and identify the common root cause."
```

### Use Case 4: Diff Comparison
```
"I copied the 'before' code 5 minutes ago and just copied the 'after' code.
Show me both versions and explain what changed."
```

## Specific Example Prompts to Test

### Prompt 1: Find Old API Key
```
"Find the API key I copied three items ago and show me just that key."
```

### Prompt 2: History Timeline
```
"Show me everything I've copied in the last 10 minutes with timestamps."
```

### Prompt 3: Retrieve and Modify
```
"Get the SQL query from 2 items ago in my history and rewrite it to use PostgreSQL syntax."
```

### Prompt 4: Compare History Items
```
"Compare history item 1 and history item 3 - are they the same?"
```

### Prompt 5: Extract from History
```
"Look through my clipboard history and find any API keys or tokens. List them all."
```

### Prompt 6: Security Check
```
"Check my clipboard history for any passwords or sensitive data, then clear the history."
```

## Technical Details

### Memory Footprint

Each history entry stores:
```python
{
    'content': str,        # Full clipboard text
    'timestamp': str,      # ISO 8601 format
    'hash': str,          # SHA-256 (64 chars)
    'preview': str        # First 100 chars + ellipsis
}
```

**Typical memory usage:**
- Empty: ~1 KB (deque overhead)
- 15 small items (100 chars each): ~15 KB
- 15 large items (10,000 chars each): ~1.5 MB
- Maximum realistic: ~5 MB (15 items × ~300 KB each)

### Session Persistence

**Important**: History is stored in RAM and is:
- ✅ Persistent during the MCP server session
- ❌ Lost when the server restarts
- ❌ Not saved to disk (privacy by design)

To implement persistent history, you would need to:
1. Add a JSON file writer in `_add_to_history()`
2. Load from file on server startup
3. Consider encryption for sensitive data

### Performance

- `append()`: O(1) - constant time
- `clear()`: O(n) - linear time (n = 15)
- Deduplication hash: O(1) - constant time
- History retrieval: O(n) - linear scan

For 15 items, all operations are effectively instant.

## Privacy & Security

### What's Tracked
- Everything you copy that the AI reads
- Everything the AI writes to your clipboard

### What's NOT Tracked
- Clipboard changes the AI never sees
- Images or non-text content
- Clipboard from other apps (unless AI calls read_clipboard)

### Security Best Practices

1. **Clear sensitive data**: Use `clear_history()` after copying passwords/keys
2. **Session-only**: History is RAM-only, not persisted to disk
3. **No auto-logging**: History only grows when AI tools are called
4. **Deduplication**: Prevents accidental logging of same item multiple times

## Troubleshooting

### "History is empty"
- Cause: No clipboard operations since server started
- Solution: Copy something or ask AI to read clipboard

### "Item not in history"
- Cause: Item was pushed out (older than 15 items ago)
- Solution: Increase `maxlen` in code if needed

### "Duplicate items in history"
- Cause: You copied A, then B, then A again (intentional)
- Solution: This is correct behavior - only consecutive duplicates are filtered

## Summary

The Time Machine feature transforms your clipboard from a single-item buffer into a 15-item rolling history, enabling powerful workflows where you can:

- Reference things you copied minutes ago
- Let the AI search through your clipboard timeline
- Build collections of copied items
- Compare before/after clipboard states
- Maintain context across multiple copy operations

All with zero configuration - just start using your clipboard normally, and the AI can now look back in time!
