# Special Commands Guide

## Issue Fixed

**Problem**: Commands like "clear cache" were being processed as regular queries instead of special commands, causing the RAG system to search for information about clearing browser cookies.

**Solution**: Improved command detection to catch multiple variations and process them BEFORE sending to the RAG pipeline.

## Available Commands

### 🗑️ Cache Management

**Clear Cache:**
```
clear cache
cache clear
clear
reset cache
```
All variations work! Clears all cached responses and embeddings.

**View Cache Stats:**
```
cache stats
stats
cache info
```
Shows cache statistics including hit rate, memory usage, and key counts.

### 📖 Help & Information

**Show Help:**
```
help
commands
?
```
Displays all available commands.

**Exit:**
```
exit
quit
```
Closes the chatbot and cleans up connections.

## How It Works

### Command Processing Flow

```
User Input
    ↓
Convert to lowercase & strip whitespace
    ↓
Check if matches special command
    ├─ YES → Execute command & continue loop
    └─ NO → Process as RAG query
```

### Before Fix

```
You: clear cache
    ↓
Treated as regular query
    ↓
Searches database for "clear cache"
    ↓
Finds documents about browser cookies
    ↓
Returns answer about clearing cookies ❌
```

### After Fix

```
You: clear cache
    ↓
Detected as special command
    ↓
Executes cache.clear_cache()
    ↓
Shows "🗑️ Cleared X cache entries" ✅
```

## Command Variations

### Cache Clear
All these work:
- `cache clear`
- `clear cache`
- `clear`
- `reset cache`

### Cache Stats
All these work:
- `cache stats`
- `stats`
- `cache info`

### Help
All these work:
- `help`
- `commands`
- `?`

### Exit
All these work:
- `exit`
- `quit`

## Example Session

```
🤖 Shree Cement AI Assistant
============================================================
Ask me anything about the company!

Commands: 'help' for options, 'exit' to quit

You: help

📖 Available Commands:
============================================================
• cache stats    - View cache statistics
• cache clear    - Clear all cached responses
• help           - Show this help message
• exit           - Exit the chatbot

Or just ask any question about the company!

------------------------------------------------------------

You: cache stats

📊 Cache Statistics
============================================================
enabled: True
total_keys: 15
query_cache_count: 8
embedding_cache_count: 7
memory_used: 1.2M
hit_rate: 2.5

------------------------------------------------------------

You: What is Shree Cement?

🤖 Assistant:
Shree Cement is India's **third largest cement manufacturer**! 🏭
[... rest of answer ...]

You: clear cache

🗑️  Cleared 15 cache entries

You: exit

Exiting chatbot...
✅ Connections closed successfully
```

## Implementation Details

### Command Detection

```python
# Normalize input
user_input_lower = user_input.lower().strip()

# Check against command list
if user_input_lower in ["cache clear", "clear cache", "clear", "reset cache"]:
    # Execute command
    deleted = cache.clear_cache()
    print(f"\n🗑️  Cleared {deleted} cache entries\n")
    continue  # Don't process as query
```

### Priority Order

1. **Exit commands** (checked first)
2. **Special commands** (cache, help)
3. **Regular queries** (RAG processing)

This ensures commands are always caught before being sent to the RAG system.

## Adding New Commands

To add a new command:

```python
# In main.py, add to the command checks
if user_input_lower in ["your command", "alias1", "alias2"]:
    # Your command logic here
    print("Command executed!")
    continue  # Important: skip RAG processing
```

### Example: Add "status" command

```python
if user_input_lower in ["status", "health", "check"]:
    print("\n✅ System Status:")
    print(f"• Redis: {'Connected' if cache.enabled else 'Disconnected'}")
    print(f"• PostgreSQL: Connected")
    print(f"• Gemini API: Active")
    print()
    continue
```

## Best Practices

### ✅ DO:

- Use lowercase for command matching
- Strip whitespace from input
- Provide multiple aliases for commands
- Use `continue` to skip RAG processing
- Give clear feedback for command execution

### ❌ DON'T:

- Make commands case-sensitive
- Forget to `continue` after command execution
- Use commands that could be confused with queries
- Make commands too long or complex

## Troubleshooting

### Command Not Working

**Check:**
1. Is the command spelled correctly?
2. Is there extra whitespace?
3. Is the command in the list of variations?

**Debug:**
```python
# Add temporary debug line
print(f"DEBUG: Input = '{user_input_lower}'")
```

### Command Treated as Query

**Cause**: Command not in the variation list or `continue` statement missing.

**Fix**: Add the variation or ensure `continue` is present.

## Future Enhancements

### Potential Commands

- `reload` - Reload configuration
- `debug` - Toggle debug mode
- `export` - Export conversation history
- `settings` - View/change settings
- `benchmark` - Run performance tests

### Smart Command Detection

```python
# Fuzzy matching for typos
from difflib import get_close_matches

def is_command(input_text):
    commands = ["cache clear", "cache stats", "help", "exit"]
    matches = get_close_matches(input_text, commands, n=1, cutoff=0.8)
    return matches[0] if matches else None
```

## Summary

✅ **Fixed**: Commands are now properly detected before RAG processing
✅ **Flexible**: Multiple variations for each command
✅ **User-Friendly**: Help command shows all options
✅ **Clean**: No more accidental RAG queries for commands

**Test it**: Restart your chatbot and try `clear cache`, `cache clear`, or just `clear` - they all work now! 🎉
