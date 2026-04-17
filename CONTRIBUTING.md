# Contributing

Contributions are welcome! Here's how you can help.

## Ways to Contribute

- Report bugs or suggest features via [Issues](https://github.com/YOUR_USERNAME/mcp-demo/issues)
- Add new MCP tool examples
- Improve documentation
- Add examples for other languages (TypeScript, Go, Rust, etc.)
- Add integration examples for other AI clients

## Development Setup

```bash
git clone https://github.com/YOUR_USERNAME/mcp-demo.git
cd mcp-demo
pip install -r requirements.txt

# Test stdio server
mcp dev examples/server_stdio.py

# Test HTTP server
python examples/server_http.py
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Make your changes
4. Test your changes with `mcp dev` or a compatible AI client
5. Commit with a clear message (`git commit -m "Add: new tool example"`)
6. Push to your fork (`git push origin feature/my-feature`)
7. Open a Pull Request

## Code Style

- Follow PEP 8 for Python code
- Add docstrings to all tools (AI uses them to understand the tool)
- Keep tool descriptions clear and concise
- Handle errors gracefully (return error messages, don't raise exceptions)

## Adding a New Tool

```python
@mcp.tool()
def my_tool(param: str) -> str:
    """Clear description of what this tool does."""
    try:
        # your logic
        return result
    except Exception as e:
        return f"Error: {e}"
```

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
