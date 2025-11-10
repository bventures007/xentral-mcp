#!/usr/bin/env python3
"""
MCP Client - Command Line Testing Tool for Xentral MCP Server

Simple CLI tool to test all MCP tools with parameters.
Usage:
    python mcp_client.py --help
    python mcp_client.py list-tools
    python mcp_client.py call search_customers --name "Miller" --city "Berlin"
    python mcp_client.py call get_order_overview --order_number "12345"
"""

import argparse
import json
import requests
import sys
from typing import Dict, Any, List
import re

class MCPClient:
    def __init__(self, server_url: str = "http://localhost:8888"):
        # Ensure we use the correct MCP endpoint
        if not server_url.endswith('/mcp'):
            if server_url.endswith('/'):
                server_url = server_url + 'mcp'
            else:
                server_url = server_url + '/mcp'
        self.server_url = server_url
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })

    def make_request(self, method: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Make a JSON-RPC 2.0 request to the MCP server"""
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params or {}
        }
        
        try:
            response = self.session.post(self.server_url, json=payload, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            print(f"❌ Error: Cannot connect to MCP server at {self.server_url}")
            print("   Make sure the server is running: python3 mcp_server.py")
            sys.exit(1)
        except requests.exceptions.RequestException as e:
            print(f"❌ Request error: {e}")
            sys.exit(1)

    def list_tools(self) -> List[Dict[str, Any]]:
        """Get all available tools from the server"""
        response = self.make_request("tools/list")
        if "result" in response and "tools" in response["result"]:
            return response["result"]["tools"]
        else:
            print("❌ Error: Invalid response from server")
            print(json.dumps(response, indent=2))
            return []

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a specific tool with arguments"""
        params = {
            "name": tool_name,
            "arguments": arguments
        }
        return self.make_request("tools/call", params)

    def show_tool_help(self, tool_name: str = None):
        """Show help for a specific tool or all tools"""
        tools = self.list_tools()
        
        if not tools:
            print("❌ No tools available or server not responding")
            return

        if tool_name:
            # Show help for specific tool
            tool = next((t for t in tools if t["name"] == tool_name), None)
            if not tool:
                print(f"❌ Tool '{tool_name}' not found")
                self.list_available_tools(tools)
                return
            
            print(f"\n🔧 Tool: {tool['name']}")
            print(f"📝 Description: {tool.get('description', 'No description')}")
            
            if "inputSchema" in tool and "properties" in tool["inputSchema"]:
                print("\n📋 Parameters:")
                for param, details in tool["inputSchema"]["properties"].items():
                    param_type = details.get("type", "string")
                    required = "(required)" if param in tool["inputSchema"].get("required", []) else "(optional)"
                    description = details.get("description", "No description")
                    print(f"  • {param} ({param_type}) {required}: {description}")
            
            print(f"\n💡 Example usage:")
            example_args = self.generate_example_args(tool)
            args_str = " ".join([f'--{k} "{v}"' for k, v in example_args.items()])
            print(f"   python mcp_client.py call {tool_name} {args_str}")
        
        else:
            # Show all tools
            self.list_available_tools(tools)

    def list_available_tools(self, tools: List[Dict[str, Any]]):
        """List all available tools grouped by category"""
        print(f"\n🛠️  Available MCP Tools ({len(tools)} total):\n")
        
        # Group tools by category (based on prefix or description)
        categories = {}
        for tool in tools:
            category = self.get_tool_category(tool["name"])
            if category not in categories:
                categories[category] = []
            categories[category].append(tool)
        
        for category, category_tools in sorted(categories.items()):
            print(f"📁 {category}:")
            for tool in sorted(category_tools, key=lambda x: x["name"]):
                desc = tool.get("description", "No description")[:80]
                if len(tool.get("description", "")) > 80:
                    desc += "..."
                print(f"   • {tool['name']} - {desc}")
            print()
        
        print("💡 Usage examples:")
        print("   python mcp_client.py list-tools")
        print("   python mcp_client.py help search_customers")
        print("   python mcp_client.py call search_customers --name 'Miller' --city 'Berlin'")
        print("   python mcp_client.py call get_order_overview --order_number '12345'")

    def get_tool_category(self, tool_name: str) -> str:
        """Determine tool category based on name"""
        if tool_name.startswith(("search_", "get_", "list_")):
            return "📊 Data Retrieval"
        elif tool_name.startswith(("create_", "add_", "new_")):
            return "➕ Create Operations"
        elif tool_name.startswith(("update_", "edit_", "modify_", "change_")):
            return "✏️  Update Operations"
        elif tool_name.startswith(("send_", "mail_", "notify_")):
            return "📧 Communication"
        elif tool_name.startswith(("process_", "handle_", "manage_")):
            return "⚙️  Process Management"
        elif "customer" in tool_name:
            return "👥 Customer Management"
        elif "order" in tool_name or "quote" in tool_name:
            return "📋 Orders & Quotes"
        elif "inventory" in tool_name or "stock" in tool_name or "warehouse" in tool_name:
            return "📦 Inventory & Warehouse"
        elif "payment" in tool_name or "invoice" in tool_name or "financial" in tool_name:
            return "💰 Finance & Accounting"
        else:
            return "🔧 Other Tools"

    def generate_example_args(self, tool: Dict[str, Any]) -> Dict[str, str]:
        """Generate example arguments for a tool"""
        examples = {}
        if "inputSchema" in tool and "properties" in tool["inputSchema"]:
            for param, details in tool["inputSchema"]["properties"].items():
                param_type = details.get("type", "string")
                
                # Generate example values based on parameter name and type
                if "id" in param.lower():
                    examples[param] = "123"
                elif "number" in param.lower():
                    examples[param] = "12345"
                elif "name" in param.lower():
                    examples[param] = "Miller"
                elif "email" in param.lower():
                    examples[param] = "test@example.com"
                elif "phone" in param.lower():
                    examples[param] = "+49123456789"
                elif "city" in param.lower():
                    examples[param] = "Berlin"
                elif "date" in param.lower():
                    examples[param] = "2024-01-15"
                elif "amount" in param.lower() or "price" in param.lower():
                    examples[param] = "99.99"
                elif "quantity" in param.lower():
                    examples[param] = "5"
                elif param_type == "boolean":
                    examples[param] = "true"
                elif param_type == "integer":
                    examples[param] = "42"
                else:
                    examples[param] = "example_value"
        
        return examples

def main():
    parser = argparse.ArgumentParser(
        description="MCP Client - Test tool for Xentral MCP Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python mcp_client.py list-tools                    # List all available tools
  python mcp_client.py help search_customers         # Show help for specific tool
  python mcp_client.py call search_customers \\
    --name "Miller" --city "Berlin"                  # Call tool with parameters
  python mcp_client.py call get_order_overview \\
    --order_number "12345"                           # Call with order number
        """
    )
    
    parser.add_argument(
        "--server", 
        default="http://localhost:8888",
        help="MCP server URL (default: http://localhost:8888)"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # List tools command
    list_parser = subparsers.add_parser("list-tools", help="List all available tools")
    
    # Help command
    help_parser = subparsers.add_parser("help", help="Show help for a specific tool")
    help_parser.add_argument("tool_name", nargs="?", help="Tool name to show help for")
    
    # Call command
    call_parser = subparsers.add_parser("call", help="Call a tool with parameters")
    call_parser.add_argument("tool_name", help="Name of the tool to call")
    call_parser.add_argument("--raw", action="store_true", help="Show raw API response data (for debugging)")
    
    # Parse known args to handle dynamic parameters
    args, unknown = parser.parse_known_args()
    
    if not args.command:
        parser.print_help()
        return
    
    client = MCPClient(args.server)
    
    if args.command == "list-tools":
        tools = client.list_tools()
        client.list_available_tools(tools)
    
    elif args.command == "help":
        client.show_tool_help(args.tool_name)
    
    elif args.command == "call":
        # Parse remaining arguments as tool parameters
        tool_args = {}
        
        # Add --raw flag if specified
        if hasattr(args, 'raw') and args.raw:
            tool_args['raw'] = True
            
        i = 0
        while i < len(unknown):
            if unknown[i].startswith("--"):
                param_name = unknown[i][2:]  # Remove --
                # Skip --raw as it's already handled
                if param_name == "raw":
                    i += 1
                    continue
                    
                if i + 1 < len(unknown) and not unknown[i + 1].startswith("--"):
                    param_value = unknown[i + 1]
                    # Try to convert to appropriate type
                    if param_value.lower() in ("true", "false"):
                        tool_args[param_name] = param_value.lower() == "true"
                    elif param_value.isdigit():
                        tool_args[param_name] = int(param_value)
                    elif re.match(r'^\d+\.\d+$', param_value):
                        tool_args[param_name] = float(param_value)
                    else:
                        tool_args[param_name] = param_value
                    i += 2
                else:
                    tool_args[param_name] = True  # Flag parameter
                    i += 1
            else:
                i += 1
        
        print(f"🔧 Calling tool: {args.tool_name}")
        print(f"📋 Parameters: {json.dumps(tool_args, indent=2)}")
        print("---")
        
        result = client.call_tool(args.tool_name, tool_args)
        
        if "result" in result:
            print("✅ Success:")
            if "content" in result["result"]:
                for content_item in result["result"]["content"]:
                    if content_item["type"] == "text":
                        print(content_item["text"])
            else:
                print(json.dumps(result["result"], indent=2))
        elif "error" in result:
            print("❌ Error:")
            print(f"   Code: {result['error']['code']}")
            print(f"   Message: {result['error']['message']}")
        else:
            print("🤔 Unexpected response:")
            print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()