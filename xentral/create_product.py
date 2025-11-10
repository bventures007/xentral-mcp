"""
Xentral API implementation for create_product tool.

This module implements the create_product MCP tool which creates new products
in Xentral using the /api/v2/products endpoint with POST method.
"""

from typing import Dict, Any
from .base import XentralAPIBase, XentralAPIError


class CreateProduct(XentralAPIBase):
    """Handle create_product with Xentral API v2/products endpoint."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute create_product API call.
        
        Args:
            arguments: MCP tool arguments containing product data
            
        Returns:
            Formatted string with product creation result
        """
        try:
            # Build API URL
            url = self.build_api_url('api/v2/products')
            
            # Build product data from arguments
            product_data = self._build_product_data(arguments)
            
            # Validate required fields
            self._validate_required_fields(product_data, arguments)
            
            # Make API request
            response_data = self.make_request('POST', url, data=product_data)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response_data)
            
            # Format and return response
            return self._format_product_creation_response(response_data, product_data)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_product_data(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build product data payload from MCP arguments.
        
        Maps MCP parameter names to Xentral API product data keys.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with product data for Xentral API
        """
        # Mapping from MCP parameter names to Xentral API data keys
        # Note: Only certain fields are supported during creation
        param_mapping = {
            'name': 'name',
            'number': 'number',
            'description': 'description',
            'ean': 'ean'
        }
        
        data = {}
        
        # Only basic fields are supported during product creation
        for mcp_param, xentral_key in param_mapping.items():
            if mcp_param in arguments and arguments[mcp_param] is not None:
                value = arguments[mcp_param]
                data[xentral_key] = str(value).strip() if value else None
        
        # Handle project field - must be object with id as string
        if 'project_id' in arguments and arguments['project_id']:
            data['project'] = {'id': str(arguments['project_id'])}
        
        return data

    def _validate_required_fields(self, product_data: Dict[str, Any], arguments: Dict[str, Any]) -> None:
        """
        Validate that required fields are provided.
        
        Args:
            product_data: Built product data
            arguments: Original MCP arguments
            
        Raises:
            XentralAPIError: If required fields are missing
        """
        # name is required
        if not product_data.get('name'):
            raise XentralAPIError(
                "name is required to create a product"
            )
        
        # number is required
        if not product_data.get('number'):
            raise XentralAPIError(
                "number is required to create a product"
            )
        
        # project is required
        if not product_data.get('project') or not product_data.get('project', {}).get('id'):
            # Set default project to 1 if not specified
            product_data['project'] = {'id': '1'}

    def _format_product_creation_response(self, response_data: Dict[str, Any], sent_data: Dict[str, Any]) -> str:
        """
        Format product creation API response data for user-friendly display.
        
        Args:
            response_data: Raw API response data
            sent_data: Data that was sent to API
            
        Returns:
            Formatted string with product creation confirmation
        """
        if not response_data:
            return "❌ Product creation failed - no response data received."
        
        # Handle different response formats
        if response_data.get('status') == 'created':
            # New format from base.py for 201 responses
            product = response_data.get('data', {})
            product_id = product.get('id')
            location = response_data.get('location', '')
        else:
            # Standard format
            product = response_data.get('data', response_data)
            product_id = product.get('id')
            location = ''
        
        product_number = product.get('number') or sent_data.get('number')
        
        if not product_id and not location:
            return "❌ Product creation failed - no product ID in response."
        
        # Extract product ID from location if available
        if not product_id and location:
            try:
                product_id = location.split('/')[-1]
            except:
                pass
        
        # Build success response
        output = []
        output.append("✅ **Product successfully created!**")
        output.append("")
        
        # Product basic info
        name = product.get('name') or sent_data.get('name', 'N/A')
        output.append(f"**{name}**")
        
        if product_number:
            output.append(f"Product Number: {product_number}")
        
        if product_id:
            output.append(f"Product ID: {product_id}")
        
        output.append("")
        
        # Product details
        description = product.get('description') or sent_data.get('description')
        if description:
            output.append(f"📝 Description: {description}")
        
        ean = product.get('ean') or sent_data.get('ean')
        if ean:
            output.append(f"🔢 EAN: {ean}")
        
        # Category and merchandise group
        category = product.get('category') or sent_data.get('category')
        merchandise_group = product.get('merchandiseGroup') or sent_data.get('merchandiseGroup')
        
        if category:
            output.append(f"🏷️  Category: {category}")
        if merchandise_group:
            output.append(f"📊 Merchandise Group: {merchandise_group}")
        
        # Prices
        purchase_price_net = product.get('purchasePriceNet') or sent_data.get('purchasePriceNet')
        sales_price_net = product.get('salesPriceNet') or sent_data.get('salesPriceNet')
        
        if purchase_price_net:
            output.append(f"💰 Purchase Price (Net): {purchase_price_net} EUR")
        if sales_price_net:
            output.append(f"💸 Sales Price (Net): {sales_price_net} EUR")
        
        # Stock information
        available_count = product.get('availableCount') or sent_data.get('availableCount')
        if available_count is not None:
            output.append(f"📦 Available: {available_count}")
        
        # Manufacturer info
        manufacturer_name = product.get('manufacturerName') or sent_data.get('manufacturerName')
        manufacturer_number = product.get('manufacturerNumber') or sent_data.get('manufacturerNumber')
        
        if manufacturer_name:
            output.append(f"🏭 Manufacturer: {manufacturer_name}")
        if manufacturer_number:
            output.append(f"🔢 Manufacturer Number: {manufacturer_number}")
        
        # Product flags
        flags = []
        if product.get('isStockItem') or sent_data.get('isStockItem'):
            flags.append("Stock Item")
        if product.get('isVariant') or sent_data.get('isVariant'):
            flags.append("Variant")
        if product.get('isDiscountProduct') or sent_data.get('isDiscountProduct'):
            flags.append("Discount Product")
        if product.get('isShippingCostsProduct') or sent_data.get('isShippingCostsProduct'):
            flags.append("Shipping Costs Product")
        
        if flags:
            output.append(f"🏷️  Flags: {', '.join(flags)}")
        
        # Project information
        project = sent_data.get('project', {})
        if project.get('id'):
            output.append(f"🎯 Project ID: {project['id']}")
        
        # API links if available
        if location:
            output.append("")
            output.append(f"🔗 API Link: {location}")
        
        output.append("")
        output.append("💡 **Next steps:**")
        output.append("   • Use `search_products` with product_id or number to view full details")
        output.append("   • Use product ID for creating orders, invoices, etc.")
        
        return "\n".join(output)