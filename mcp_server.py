#!/usr/bin/env python3
"""
Xentral MCP HTTP Server
A Model Context Protocol (MCP) server for Xentral ERP integration.

Configuration section for API credentials - update these as needed:
"""

import os
import sys
import logging
import json
from datetime import datetime

# Import our modules
from config import XentralConfig, config
from mcp_protocol import MCPProtocol
# Removed organization_manager import - functionality simplified

# =============================================================================
# CONFIGURATION SECTION - API URL and Key configurable here
# =============================================================================

class XentralConfig:
    """Configuration class for Xentral MCP Server with runtime credential updates."""
    
    def __init__(self):
        """Initialize configuration by loading from environment variables."""
        # Load .env file if it exists
        from dotenv import load_dotenv
        load_dotenv()
        
        # API Configuration - Primary configuration point
        self.api_url = os.getenv('XENTRAL_API_URL', 'https://api.xentral.com')
        self.api_key = os.getenv('XENTRAL_API_KEY', '')
        
        # Server Configuration
        self.server_host = os.getenv('MCP_SERVER_HOST', '0.0.0.0')
        self.server_port = int(os.getenv('MCP_SERVER_PORT', '8888'))
        self.debug_mode = os.getenv('MCP_DEBUG', 'false').lower() == 'true'
        
        # Logging Configuration
        self.log_level = os.getenv('LOG_LEVEL', 'INFO')
        self.log_requests = os.getenv('LOG_REQUESTS', 'true').lower() == 'true'
        
        # MCP Protocol Configuration
        self.mcp_version = "2024-11-05"
        self.server_name = "xentral-mcp-server"
        self.server_version = "1.0.0"
        
    def update_credentials(self, api_url: str, api_key: str):
        """Update API credentials at runtime for future dynamic determination."""
        self.api_url = api_url.rstrip('/')
        self.api_key = api_key
        # Silent in all modes - no print statement needed

# Initialize global configuration
app_config = XentralConfig()

# =============================================================================
# LOGGING SETUP
# =============================================================================

def setup_logging():
    """Configure logging for the MCP server."""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Create handlers list
    handlers = [logging.StreamHandler(sys.stderr)]
    
    # Only add file handler if we can write to the directory
    try:
        handlers.append(logging.FileHandler('mcp_server.log'))
    except (OSError, PermissionError):
        # Skip file logging if we can't write (e.g., read-only filesystem)
        pass
    
    logging.basicConfig(
        level=getattr(logging, app_config.log_level),
        format=log_format,
        handlers=handlers
    )
    
    # Set specific loggers
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    return logging.getLogger(__name__)

logger = setup_logging()

# Initialize MCP protocol handler
mcp_protocol = MCPProtocol(
    server_name=app_config.server_name,
    server_version=app_config.server_version
)

# =============================================================================
# MCP TOOLS INITIALIZATION
# =============================================================================

def initialize_tools():
    """Initialize MCP tools by scanning the xentral directory for implementations."""
    try:
        # Import required modules for dynamic tool discovery
        import importlib
        import inspect
        from pathlib import Path
        from mcp_protocol import MCPTool, MCPToolParameter
        
        logger.info("Initializing MCP tools by scanning xentral directory...")
        
        # Step 1: Discover implemented tools in xentral directory
        xentral_dir = Path("xentral")
        implemented_tools = {}
        
        if not xentral_dir.exists():
            logger.warning(f"Xentral directory {xentral_dir} does not exist")
            return False
        
        # Add current directory to Python path if not already there
        current_path = str(Path.cwd())
        if current_path not in sys.path:
            sys.path.insert(0, current_path)
        
        # Scan for Python files in xentral directory
        for py_file in xentral_dir.glob("*.py"):
            if py_file.name.startswith("__") or py_file.name == "base.py":
                continue
                
            module_name = py_file.stem
            try:
                # Import the module
                full_module_name = f"xentral.{module_name}"
                module = importlib.import_module(full_module_name)
                
                # Find classes that have an execute method (tool implementations)
                for name, obj in inspect.getmembers(module, inspect.isclass):
                    if (hasattr(obj, 'execute') and
                        callable(getattr(obj, 'execute')) and
                        name != 'XentralAPIBase'):
                        
                        # Convert class name to tool name (CamelCase to snake_case)
                        tool_name = _class_name_to_tool_name(name)
                        implemented_tools[tool_name] = obj
                        logger.info(f"✅ Found implemented tool: {tool_name} ({name})")
                        
            except Exception as e:
                logger.error(f"Error importing {full_module_name}: {e}")
                continue
        
        # Step 2: Create MCP tools for implemented tools ONLY
        all_tools = []
        
        for tool_name, tool_class in implemented_tools.items():
            # Infer parameters and description based on tool name
            parameters = _infer_tool_parameters(tool_name)
            description = _infer_tool_description(tool_name)
            
            mcp_tool = MCPTool(
                name=tool_name,
                description=description,
                parameters=parameters
            )
            
            # Store reference to implementation class for execution
            mcp_tool._implementation_class = tool_class
            mcp_tool._is_implemented = True
            
            all_tools.append(mcp_tool)
            logger.info(f"✅ Created MCP tool: {tool_name}")
        
        # Step 3: Skip skeleton tools - only show implemented tools
        # skeleton_tools = _create_skeleton_tools(implemented_tools.keys())
        # all_tools.extend(skeleton_tools)
        
        if not all_tools:
            logger.warning("No implemented tools were found")
            return False
            
        # Register all tools with the MCP protocol
        mcp_protocol.register_tools(all_tools)
        
        implemented_count = len(implemented_tools)
        total_count = len(all_tools)
        
        logger.info(f"✅ Successfully initialized {total_count} implemented MCP tools:")
        
        # Log implemented tools for verification
        if implemented_tools:
            logger.info("📋 Available tools:")
            for tool_name in implemented_tools.keys():
                logger.info(f"   • {tool_name}")
            
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize tools: {e}")
        return False


def _class_name_to_tool_name(class_name: str) -> str:
    """Convert CamelCase class name to snake_case tool name."""
    result = ""
    for i, char in enumerate(class_name):
        if char.isupper() and i > 0:
            result += "_"
        result += char.lower()
    return result


def _infer_tool_parameters(tool_name: str) -> list:
    """Infer parameters for a tool based on its name."""
    from mcp_protocol import MCPToolParameter
    
    
    if "search" in tool_name:
        if "customer" in tool_name:
            return [
                MCPToolParameter("customer_id", "integer", "Customer ID", required=False),
                MCPToolParameter("customer_number", "string", "Customer Number", required=False),
                MCPToolParameter("name", "string", "Customer Name", required=False),
                MCPToolParameter("email", "string", "Email Address", required=False),
                MCPToolParameter("phone", "string", "Phone Number", required=False),
                MCPToolParameter("city", "string", "City", required=False),
                MCPToolParameter("page", "integer", "Page Number", required=False),
                MCPToolParameter("limit", "integer", "Results Limit", required=False),
                MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
            ]
        elif "order" in tool_name:
            if "overview" in tool_name:
                # get_order_overview specific parameters
                return [
                    MCPToolParameter("order_id", "integer", "Order ID", required=False),
                    MCPToolParameter("order_number", "string", "Order Number", required=False),
                    MCPToolParameter("external_order_number", "string", "External Order Number", required=False),
                    MCPToolParameter("customer_order_number", "string", "Customer Order Number", required=False),
                    MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
                ]
            else:
                # search_orders parameters
                return [
                    MCPToolParameter("order_id", "integer", "Order ID", required=False),
                    MCPToolParameter("order_number", "string", "Order Number", required=False),
                    MCPToolParameter("document_date", "string", "Document Date", required=False),
                    MCPToolParameter("document_date_from", "string", "Date From", required=False),
                    MCPToolParameter("document_date_to", "string", "Date To", required=False),
                    MCPToolParameter("customer_name", "string", "Customer Name", required=False),
                    MCPToolParameter("customer_email", "string", "Customer Email", required=False),
                    MCPToolParameter("customer_number", "string", "Customer Number", required=False),
                    MCPToolParameter("customer_id", "integer", "Customer ID", required=False),
                    MCPToolParameter("external_order_number", "string", "External Order Number", required=False),
                    MCPToolParameter("customer_order_number", "string", "Customer Order Number", required=False),
                    MCPToolParameter("sort", "string", "Sort options: id, -id, documentNumber, -documentNumber, documentDate, -documentDate, status, -status, createdAt, -createdAt, updatedAt, -updatedAt (- prefix for descending)", required=False),
                    MCPToolParameter("include", "string", "Include Additional Data", required=False),
                    MCPToolParameter("page", "integer", "Page number (starts from 1)", required=False),
                    MCPToolParameter("per_page", "integer", "Number of items per page. Default: 15, Max: 100", required=False),
                    MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
                ]
        elif "delivery_note" in tool_name:
            return [
                MCPToolParameter("delivery_note_id", "integer", "Delivery Note ID", required=False),
                MCPToolParameter("delivery_note_number", "string", "Delivery Note Number", required=False),
                MCPToolParameter("document_date", "string", "Document Date", required=False),
                MCPToolParameter("document_date_from", "string", "Date From", required=False),
                MCPToolParameter("document_date_to", "string", "Date To", required=False),
                MCPToolParameter("customer_name", "string", "Customer Name", required=False),
                MCPToolParameter("customer_email", "string", "Customer Email", required=False),
                MCPToolParameter("customer_number", "string", "Customer Number", required=False),
                MCPToolParameter("customer_id", "integer", "Customer ID", required=False),
                MCPToolParameter("external_delivery_note_number", "string", "External Delivery Note Number", required=False),
                MCPToolParameter("tracking_number", "string", "Tracking Number", required=False),
                MCPToolParameter("sort", "string", "Sort options: id, -id, documentNumber, -documentNumber, documentDate, -documentDate, status, -status, createdAt, -createdAt, updatedAt, -updatedAt (- prefix for descending)", required=False),
                MCPToolParameter("include", "string", "Include Additional Data", required=False),
                MCPToolParameter("page", "integer", "Page number (starts from 1)", required=False),
                MCPToolParameter("per_page", "integer", "Number of items per page. Default: 15, Max: 100", required=False),
                MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
            ]
        elif "invoice" in tool_name:
            return [
                MCPToolParameter("invoice_id", "integer", "Invoice ID", required=False),
                MCPToolParameter("invoice_number", "string", "Invoice Number", required=False),
                MCPToolParameter("document_date", "string", "Document Date", required=False),
                MCPToolParameter("document_date_from", "string", "Date From", required=False),
                MCPToolParameter("document_date_to", "string", "Date To", required=False),
                MCPToolParameter("due_date", "string", "Due Date", required=False),
                MCPToolParameter("due_date_from", "string", "Due Date From", required=False),
                MCPToolParameter("due_date_to", "string", "Due Date To", required=False),
                MCPToolParameter("customer_name", "string", "Customer Name", required=False),
                MCPToolParameter("customer_email", "string", "Customer Email", required=False),
                MCPToolParameter("customer_number", "string", "Customer Number", required=False),
                MCPToolParameter("customer_id", "integer", "Customer ID", required=False),
                MCPToolParameter("external_invoice_number", "string", "External Invoice Number", required=False),
                MCPToolParameter("order_reference", "string", "Order Reference", required=False),
                MCPToolParameter("status", "string", "Status", required=False),
                MCPToolParameter("payment_status", "string", "Payment Status", required=False),
                MCPToolParameter("sort", "string", "Sort options: id, -id, documentNumber, -documentNumber, documentDate, -documentDate, dueDate, -dueDate, status, -status, paymentStatus, -paymentStatus, createdAt, -createdAt, updatedAt, -updatedAt (- prefix for descending)", required=False),
                MCPToolParameter("include", "string", "Include Additional Data", required=False),
                MCPToolParameter("page", "integer", "Page number (starts from 1)", required=False),
                MCPToolParameter("per_page", "integer", "Number of items per page. Default: 15, Max: 100", required=False),
                MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
            ]
        elif "production" in tool_name:
            return [
                MCPToolParameter("production_id", "integer", "Production ID", required=False),
                MCPToolParameter("production_number", "string", "Production Number", required=False),
                MCPToolParameter("start_date", "string", "Start Date", required=False),
                MCPToolParameter("start_date_from", "string", "Start Date From", required=False),
                MCPToolParameter("start_date_to", "string", "Start Date To", required=False),
                MCPToolParameter("end_date", "string", "End Date", required=False),
                MCPToolParameter("end_date_from", "string", "End Date From", required=False),
                MCPToolParameter("end_date_to", "string", "End Date To", required=False),
                MCPToolParameter("product_id", "string", "Product ID", required=False),
                MCPToolParameter("product_number", "string", "Product Number", required=False),
                MCPToolParameter("product_name", "string", "Product Name", required=False),
                MCPToolParameter("status", "string", "Status", required=False),
                MCPToolParameter("production_status", "string", "Production Status", required=False),
                MCPToolParameter("external_reference", "string", "External Reference", required=False),
                MCPToolParameter("order_reference", "string", "Order Reference", required=False),
                MCPToolParameter("sort", "string", "Sort options: id, -id, productionNumber, -productionNumber, startDate, -startDate, endDate, -endDate, status, -status, createdAt, -createdAt, updatedAt, -updatedAt (- prefix for descending)", required=False),
                MCPToolParameter("include", "string", "Include Additional Data", required=False),
                MCPToolParameter("page", "integer", "Page number (starts from 1)", required=False),
                MCPToolParameter("per_page", "integer", "Number of items per page. Default: 15, Max: 100", required=False),
                MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
            ]
        elif "product" in tool_name:
            return [
                MCPToolParameter("product_id", "string", "Product ID", required=False),
                MCPToolParameter("product_number", "string", "Product Number", required=False),
                MCPToolParameter("name", "string", "Product Name", required=False),
                MCPToolParameter("name_contains", "string", "Product Name Contains", required=False),
                MCPToolParameter("description", "string", "Product Description", required=False),
                MCPToolParameter("description_contains", "string", "Description Contains", required=False),
                MCPToolParameter("ean", "string", "EAN Code", required=False),
                MCPToolParameter("category", "string", "Category Name", required=False),
                MCPToolParameter("category_id", "integer", "Category ID", required=False),
                MCPToolParameter("merchandise_group", "string", "Merchandise Group", required=False),
                MCPToolParameter("manufacturer_name", "string", "Manufacturer Name", required=False),
                MCPToolParameter("manufacturer_number", "string", "Manufacturer Number", required=False),
                MCPToolParameter("project", "string", "Project", required=False),
                MCPToolParameter("project_name", "string", "Project Name", required=False),
                MCPToolParameter("sales_price_net_min", "number", "Minimum Sales Price Net", required=False),
                MCPToolParameter("sales_price_net_max", "number", "Maximum Sales Price Net", required=False),
                MCPToolParameter("purchase_price_net_min", "number", "Minimum Purchase Price Net", required=False),
                MCPToolParameter("purchase_price_net_max", "number", "Maximum Purchase Price Net", required=False),
                MCPToolParameter("available_count_min", "integer", "Minimum Available Count", required=False),
                MCPToolParameter("only_stock_items", "boolean", "Only Stock Items", required=False),
                MCPToolParameter("only_active", "boolean", "Only Active Products", required=False),
                MCPToolParameter("only_in_stock", "boolean", "Only Products In Stock", required=False),
                MCPToolParameter("is_variant", "boolean", "Is Variant Product", required=False),
                MCPToolParameter("variant_of", "integer", "Variant Of Product ID", required=False),
                MCPToolParameter("updated_at_from", "string", "Updated From Date (YYYY-MM-DD)", required=False),
                MCPToolParameter("updated_at_to", "string", "Updated To Date (YYYY-MM-DD)", required=False),
                MCPToolParameter("free_field_1", "string", "Free Field 1", required=False),
                MCPToolParameter("free_field_2", "string", "Free Field 2", required=False),
                MCPToolParameter("free_field_3", "string", "Free Field 3", required=False),
                MCPToolParameter("sort", "string", "Sort options: id, number, name, description, purchasePriceNet, salesPriceNet, availableCount, updatedAt, createdAt (- prefix for descending)", required=False),
                MCPToolParameter("page", "integer", "Page Number", required=False),
                MCPToolParameter("per_page", "integer", "Items Per Page (recommended: 10-50, automatically adjusted if outside range)", required=False),
                MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
            ]
    elif "list" in tool_name and "project" in tool_name:
        return [
            MCPToolParameter("page", "integer", "Page Number", required=False),
            MCPToolParameter("limit", "integer", "Results Limit", required=False),
            MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
        ]
    elif "track" in tool_name and "order" in tool_name:
        return [
            MCPToolParameter("order_id", "integer", "Order ID", required=False),
            MCPToolParameter("order_number", "string", "Order Number", required=False),
            MCPToolParameter("external_order_number", "string", "External Order Number", required=False),
            MCPToolParameter("customer_order_number", "string", "Customer Order Number", required=False),
            MCPToolParameter("customer_id", "integer", "Customer ID", required=False),
            MCPToolParameter("customer_number", "string", "Customer Number", required=False),
            MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
        ]
    elif "get_customer_history" in tool_name:
        return [
            MCPToolParameter("customer_id", "integer", "Customer ID", required=False),
            MCPToolParameter("customer_number", "string", "Customer Number", required=False),
            MCPToolParameter("history_type", "string", "Type of history to retrieve (default: all)", required=False),
            MCPToolParameter("date_range", "string", "Date range filter (e.g., '2023-01-01,2023-12-31' or '2023-01-01')", required=False),
            MCPToolParameter("limit", "integer", "Maximum number of orders to retrieve (default: 50, max: 100)", required=False),
            MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
        ]
    elif "create_customer" in tool_name:
        return [
            MCPToolParameter("name", "string", "Customer Name (required)", required=True),
            MCPToolParameter("customer_type", "string", "Customer Type: 'person' or 'company' (defaults to 'person')", required=False),
            MCPToolParameter("lastname", "string", "Last Name (required for person type)", required=False),
            MCPToolParameter("firstname", "string", "First Name", required=False),
            MCPToolParameter("email", "string", "Email Address", required=False),
            MCPToolParameter("phone", "string", "Phone Number", required=False),
            MCPToolParameter("street", "string", "Street Address", required=False),
            MCPToolParameter("city", "string", "City", required=False),
            MCPToolParameter("zip", "string", "ZIP/Postal Code", required=False),
            MCPToolParameter("country", "string", "Country", required=False),
            MCPToolParameter("salutation", "string", "Salutation", required=False),
            MCPToolParameter("title", "string", "Title", required=False),
            MCPToolParameter("department", "string", "Department", required=False),
            MCPToolParameter("website", "string", "Website", required=False),
            MCPToolParameter("fax", "string", "Fax Number", required=False),
            MCPToolParameter("customer_number", "string", "Customer Number", required=False),
            MCPToolParameter("account_manager", "string", "Account Manager", required=False),
            MCPToolParameter("project_id", "integer", "Project ID", required=False),
            MCPToolParameter("is_lead", "boolean", "Is Lead", required=False),
            MCPToolParameter("state", "string", "State/Province", required=False),
            MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
        ]
    elif "create_product" in tool_name:
        return [
            MCPToolParameter("name", "string", "Product Name (required)", required=True),
            MCPToolParameter("number", "string", "Product Number (required)", required=True),
            MCPToolParameter("project_id", "integer", "Project ID (defaults to 1)", required=False),
            MCPToolParameter("description", "string", "Product Description", required=False),
            MCPToolParameter("ean", "string", "EAN Code", required=False),
            MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
        ]
    elif "create_sales_order" in tool_name:
        return [
            MCPToolParameter("customer_id", "integer", "Customer ID (required)", required=True),
            MCPToolParameter("project_id", "integer", "Project ID (defaults to 1)", required=False),
            MCPToolParameter("product_id", "integer", "Product ID for simple order", required=False),
            MCPToolParameter("quantity", "integer", "Product quantity (defaults to 1)", required=False),
            MCPToolParameter("document_date", "string", "Document date (YYYY-MM-DD, defaults to today)", required=False),
            MCPToolParameter("language", "string", "Language (e.g., 'en', 'de')", required=False),
            MCPToolParameter("currency", "string", "Currency (e.g., 'EUR', 'USD')", required=False),
            MCPToolParameter("customer_order_number", "string", "Customer Order Number", required=False),
            MCPToolParameter("external_order_number", "string", "External Order Number", required=False),
            MCPToolParameter("internal_designation", "string", "Internal Designation", required=False),
            MCPToolParameter("tags", "string", "Tags (comma-separated)", required=False),
            MCPToolParameter("product_name", "string", "Product Name for line item", required=False),
            MCPToolParameter("product_number", "string", "Product Number for line item", required=False),
            MCPToolParameter("document_address_name", "string", "Override billing address name", required=False),
            MCPToolParameter("document_address_email", "string", "Override billing address email", required=False),
            MCPToolParameter("tax_taxation", "string", "Tax type (e.g., 'domestic', 'eu', 'export')", required=False),
            MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
        ]
    elif "get_product_overview" in tool_name:
        return [
            MCPToolParameter("product_id", "string", "Product ID", required=False),
            MCPToolParameter("product_number", "string", "Product Number", required=False),
            MCPToolParameter("sku", "string", "Product SKU", required=False),
            MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
        ]
    
    # Default parameters for unknown tools
    return [
        MCPToolParameter("id", "integer", "Record ID", required=False),
        MCPToolParameter("page", "integer", "Page Number", required=False),
        MCPToolParameter("limit", "integer", "Results Limit", required=False),
        MCPToolParameter("raw", "boolean", "Show raw API response for debugging", required=False)
    ]


def _infer_tool_description(tool_name: str) -> str:
    """Infer description for a tool based on its name."""
    descriptions = {
        "search_customers": "Search and find customers by various criteria",
        "create_customer": "Create a new customer with contact and address information",
        "search_orders": "Search and find sales orders by various criteria with comprehensive filtering",
        "search_delivery_notes": "Search and find delivery notes by various criteria with comprehensive filtering",
        "search_invoices": "Search and find invoices by various criteria with comprehensive filtering",
        "search_productions": "Search and find production orders by various criteria with comprehensive filtering",
        "search_products": "Search and find products by various criteria including name, category, prices, stock levels and custom fields",
        "create_product": "Create a new product with name, number, pricing, and stock information",
        "create_sales_order": "Create a new sales order with customer, products, and order details",
        "list_projects": "List all available projects/sales channels in the Xentral system"
    }
    
    return descriptions.get(tool_name, f"Execute {tool_name.replace('_', ' ')} operation")


class SkeletonTool:
    """Skeleton implementation for tools that are not yet implemented."""
    
    def __init__(self, tool_name: str, description: str):
        self.tool_name = tool_name
        self.description = description
    
    def execute(self, arguments: dict) -> str:
        """Execute skeleton tool - returns a placeholder message."""
        param_info = []
        if arguments:
            for key, value in arguments.items():
                param_info.append(f"  • {key}: {value}")
        
        result = f"🚧 **{self.tool_name}** - Tool not yet implemented\n"
        result += f"📝 {self.description}\n\n"
        
        if param_info:
            result += "📋 **Received parameters:**\n"
            result += "\n".join(param_info) + "\n\n"
        
        result += "💡 This tool is planned for future implementation. "
        result += f"To implement, create `xentral/{self.tool_name}.py` with the corresponding class."
        
        return result


def _create_skeleton_tools(implemented_tool_names: set) -> list:
    """Create skeleton tools for important tools that are not yet implemented."""
    from mcp_protocol import MCPTool, MCPToolParameter
    
    # Define important skeleton tools with their parameters
    skeleton_definitions = {
        "get_customer_overview": {
            "description": "Display complete customer overview with key data",
            "parameters": [
                MCPToolParameter("customer_id", "integer", "Customer ID", required=False),
                MCPToolParameter("customer_number", "string", "Customer Number", required=False)
            ]
        },
        "get_order_overview": {
            "description": "Display clear summary of an order with status",
            "parameters": [
                MCPToolParameter("order_id", "integer", "Order ID", required=False),
                MCPToolParameter("order_number", "string", "Order Number", required=False),
                MCPToolParameter("external_order_number", "string", "External Order Number", required=False),
                MCPToolParameter("customer_order_number", "string", "Customer Order Number", required=False)
            ]
        },
        "track_order_progress": {
            "description": "Track detailed progress of order processing",
            "parameters": [
                MCPToolParameter("order_id", "integer", "Order ID", required=False),
                MCPToolParameter("order_number", "string", "Order Number", required=False),
                MCPToolParameter("external_order_number", "string", "External Order Number", required=False),
                MCPToolParameter("customer_order_number", "string", "Customer Order Number", required=False),
                MCPToolParameter("customer_id", "integer", "Customer ID", required=False),
                MCPToolParameter("customer_number", "string", "Customer Number", required=False)
            ]
        },
        "create_ticket_from_call": {
            "description": "Create support ticket based on customer call",
            "parameters": [
                MCPToolParameter("customer_id", "integer", "Customer ID", required=False),
                MCPToolParameter("customer_number", "string", "Customer Number", required=False),
                MCPToolParameter("description", "string", "Issue Description", required=True),
                MCPToolParameter("priority", "string", "Priority Level", required=False)
            ]
        },
        "check_product_availability": {
            "description": "Check current stock availability of products",
            "parameters": [
                MCPToolParameter("product_id", "integer", "Product ID", required=False),
                MCPToolParameter("product_number", "string", "Product Number", required=False),
                MCPToolParameter("quantity", "integer", "Required Quantity", required=False)
            ]
        }
    }
    
    skeleton_tools = []
    
    for tool_name, definition in skeleton_definitions.items():
        # Only create skeleton if not already implemented
        if tool_name not in implemented_tool_names:
            mcp_tool = MCPTool(
                name=tool_name,
                description=definition["description"],
                parameters=definition["parameters"]
            )
            
            # Create skeleton tool instance and attach it
            skeleton_instance = SkeletonTool(tool_name, definition["description"])
            mcp_tool._implementation_class = skeleton_instance
            mcp_tool._is_implemented = False
            
            skeleton_tools.append(mcp_tool)
            logger.info(f"🚧 Created skeleton tool: {tool_name}")
    
    return skeleton_tools


# =============================================================================
# HTTP MODE FUNCTIONS (only loaded when needed)
# =============================================================================

def setup_flask_app():
    """Set up Flask application with all routes."""
    from flask import Flask, request, jsonify, Response, g
    from flask_cors import CORS
    
    app = Flask(__name__)
    CORS(app)  # Enable CORS for MCP clients
    
    # =============================================================================
    # REQUEST LOGGING MIDDLEWARE
    # =============================================================================
    
    def generate_curl_command(request_obj):
        """Generate CURL command equivalent for the incoming request."""
        try:
            # Base curl command
            curl_parts = ['curl', '-X', request_obj.method]
            
            # Headers to skip (proxy/forwarding headers and other noise)
            skip_headers = {
                'host', 'content-length', 'connection', 'accept-encoding',
                'x-forwarded-for', 'x-forwarded-proto', 'x-forwarded-port', 'x-forwarded-host', 'x-forwarded-server',
                'x-amzn-trace-id', 'x-datadog-trace-id', 'x-datadog-parent-id', 'x-datadog-sampling-priority', 'x-datadog-tags',
                'traceparent', 'tracestate', 'cookie', 'awsalb', 'awsalbcors'
            }
            
            # Add only important headers
            important_headers = []
            for header_name, header_value in request_obj.headers:
                header_lower = header_name.lower()
                if header_lower not in skip_headers:
                    # Clean up authorization header if it's just a dot
                    if header_lower == 'authorization' and header_value.strip() in ['Bearer .', 'Bearer', '.']:
                        continue  # Skip empty/invalid auth headers
                    important_headers.append((header_name, header_value))
            
            # Add the important headers
            for header_name, header_value in important_headers:
                curl_parts.extend(['-H', f"'{header_name}: {header_value}'"])
            
            # Add Content-Type if not already present and needed
            if request_obj.is_json and not any('content-type' in h.lower() for h, _ in important_headers):
                curl_parts.extend(['-H', "'Content-Type: application/json'"])
            
            # Add data if present
            if request_obj.is_json and request_obj.json:
                json_data = json.dumps(request_obj.json, separators=(',', ':'))
                curl_parts.extend(['-d', f"'{json_data}'"])
            
            # Determine the right URL to use
            # If X-Forwarded-Host is present, use that, otherwise use localhost
            forwarded_host = request_obj.headers.get('X-Forwarded-Host')
            if forwarded_host:
                protocol = 'https' if request_obj.headers.get('X-Forwarded-Proto') == 'https' else 'http'
                # Use the full URL from the request (which shows the actual path being accessed)
                url = f"{protocol}://{forwarded_host}/mcp-server{request_obj.path}"
            else:
                url = f"http://localhost:{app_config.server_port}{request_obj.path}"
            
            curl_parts.append(f"'{url}'")
            
            return ' '.join(curl_parts)
            
        except Exception as e:
            return f"Error generating CURL: {e}"

    @app.before_request
    def setup_organization_context():
        """Extract organization ID from GET parameters or Authorization header and setup API configuration."""
        organization_id = None
        org_source = None
        
        # Priority 1: Check GET parameter 'org_id' (highest priority)
        get_org_id = request.args.get('org_id')
        if get_org_id and get_org_id.strip() and get_org_id.strip() not in ['.', '']:
            organization_id = get_org_id.strip()
            org_source = "GET parameter"
        
        # Priority 2: Extract organization ID from Authorization header (fallback)
        if not organization_id:
            auth_header = request.headers.get('Authorization', '')
            if auth_header.startswith('Bearer ') and len(auth_header) > 7:
                potential_org_id = auth_header[7:].strip()
                # Only accept valid organization IDs (not empty, not just dots, etc.)
                if potential_org_id and potential_org_id not in ['.', '']:
                    organization_id = potential_org_id
                    org_source = "Authorization header"
        
        # Use default configuration from .env (organization manager removed)
        api_config = {
            'api_url': app_config.api_url,
            'api_key': app_config.api_key
        }
        
        # Store in Flask's request-local context
        g.organization_id = organization_id
        g.api_config = api_config
        g.org_source = org_source
        
        # Log organization context if debug mode
        if app_config.debug_mode and (request.path == '/mcp' or request.path.startswith('/mcp/')):
            if organization_id:
                logger.info(f"🏢 Request for organization: {organization_id} (from {org_source})")
                logger.debug(f"Using API URL: {api_config['api_url']}")
            else:
                logger.info("🏢 Request using fallback .env configuration")

    @app.before_request
    def log_request():
        """Log incoming MCP requests with CURL equivalent."""
        if app_config.log_requests and (request.path == '/mcp' or request.path.startswith('/mcp/')):
            timestamp = datetime.now().isoformat()
            method = request.method
            path = request.path
            
            # Log request details
            logger.info(f"[{timestamp}] MCP Request: {method} {path}")
            
            # Generate and log CURL equivalent
            curl_command = generate_curl_command(request)
            logger.info(f"[{timestamp}] CURL Equivalent: {curl_command}")
            
            if request.is_json and request.json:
                request_data = request.json
                logger.info(f"[{timestamp}] Request Data: {request_data}")
                
                # Extract and log specific MCP details
                if 'method' in request_data:
                    mcp_method = request_data['method']
                    logger.info(f"[{timestamp}] MCP Method: {mcp_method}")
                    
                    if mcp_method == 'tools/call' and 'params' in request_data:
                        params = request_data['params']
                        tool_name = params.get('name', 'unknown')
                        tool_args = params.get('arguments', {})
                        logger.info(f"[{timestamp}] Tool Call: {tool_name}")
                        logger.info(f"[{timestamp}] Tool Arguments: {tool_args}")
    
    # =============================================================================
    # MCP HTTP ENDPOINTS
    # =============================================================================
    
    @app.route('/mcp', methods=['POST'])
    def handle_mcp_request():
        """Handle MCP JSON-RPC requests."""
        try:
            if not request.is_json:
                return jsonify({
                    "jsonrpc": "2.0",
                    "error": {
                        "code": -32700,
                        "message": "Request must be JSON"
                    }
                }), 400
                
            # Process the MCP request
            request_data = request.get_data(as_text=True)
            response_json = mcp_protocol.handle_request(request_data)
            
            return Response(
                response_json,
                mimetype='application/json',
                headers={'Access-Control-Allow-Origin': '*'}
            )
            
        except Exception as e:
            logger.exception(f"Error handling MCP request: {e}")
            return jsonify({
                "jsonrpc": "2.0",
                "error": {
                    "code": -32603,
                    "message": "Internal server error"
                }
            }), 500
    
    # Alternative endpoints for different MCP client implementations
    @app.route('/mcp/list_tools', methods=['POST'])
    def list_tools():
        """Alternative endpoint for listing tools."""
        return handle_mcp_request()
    
    @app.route('/mcp/call_tool', methods=['POST'])
    def call_tool():
        """Alternative endpoint for calling tools."""
        return handle_mcp_request()
    
    @app.route('/mcp/initialize', methods=['POST'])
    def initialize():
        """Alternative endpoint for initialization."""
        return handle_mcp_request()
    
    # =============================================================================
    # ERROR HANDLERS
    # =============================================================================
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors."""
        return jsonify({
            "error": "Endpoint not found",
            "available_endpoints": [
                "/mcp (POST) - Main MCP JSON-RPC endpoint",
                "/mcp/list_tools (POST) - List tools",
                "/mcp/call_tool (POST) - Call tool",
                "/mcp/initialize (POST) - Initialize"
            ]
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors."""
        logger.exception(f"Internal server error: {error}")
        return jsonify({
            "error": "Internal server error",
            "message": "Check server logs for details"
        }), 500
    
    return app

# =============================================================================
# MAIN EXECUTION
# =============================================================================

def validate_configuration():
    """Validate server configuration before starting."""
    errors = []
    
    if not app_config.api_url:
        errors.append("XENTRAL_API_URL is not configured")
    if not app_config.api_key:
        errors.append("XENTRAL_API_KEY is not configured")
        
    return errors

def main():
    """Main entry point for the MCP server."""
    # Run in HTTP mode - import Flask here
    try:
        app = setup_flask_app()
    except ImportError:
        print("❌ Flask is required for HTTP mode. Install with: pip install flask flask-cors")
        return 1
    
    print("=" * 60)
    print("🚀 Xentral MCP HTTP Server")
    print("=" * 60)
    
    # Display configuration
    print(f"Server: {app_config.server_name} v{app_config.server_version}")
    print(f"API URL: {app_config.api_url}")
    print(f"API Key: {'✓ Configured' if app_config.api_key else '✗ Not configured'}")
    print(f"Host: {app_config.server_host}")
    print(f"Port: {app_config.server_port}")
    print(f"Debug: {app_config.debug_mode}")
    print("-" * 60)
    
    # Validate configuration
    config_errors = validate_configuration()
    if config_errors:
        print("⚠️  Configuration Issues:")
        for error in config_errors:
            print(f"   - {error}")
        print("\n💡 You can update credentials later via POST /config/credentials")
        print("-" * 60)
    
    # Initialize tools
    if not initialize_tools():
        print("❌ Failed to initialize tools. Server will start but may not function properly.")
        return 1
    
    print(f"✅ Loaded {len(mcp_protocol.tools)} MCP tools")
    print("-" * 60)
    
    # Start server
    print(f"🌐 Starting MCP server on http://{app_config.server_host}:{app_config.server_port}")
    print("📋 Available MCP endpoints:")
    print("   - POST /mcp - Main MCP JSON-RPC endpoint")
    print("   - POST /mcp/list_tools - List tools")
    print("   - POST /mcp/call_tool - Call tool")
    print("   - POST /mcp/initialize - Initialize")
    print()
    print("🏢 Configuration:")
    print("   - Using .env configuration for API credentials")
    print("=" * 60)
    
    try:
        app.run(
            host=app_config.server_host,
            port=app_config.server_port,
            debug=app_config.debug_mode,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        return 1
        
    return 0

if __name__ == '__main__':
    sys.exit(main())