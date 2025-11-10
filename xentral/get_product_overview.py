"""
Xentral API implementation for get_product_overview tool.

This module implements the get_product_overview MCP tool which retrieves a single
product with complete details using multiple Xentral API endpoints in parallel.
"""

import json
import asyncio
from typing import Dict, Any, List
from datetime import datetime
from .base import XentralAPIBase, XentralAPIError


class GetProductOverview(XentralAPIBase):
    """Handle get_product_overview with multiple Xentral API endpoints."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute get_product_overview API call.
        
        Args:
            arguments: MCP tool arguments containing product identification
            
        Returns:
            Formatted string with detailed product information
        """
        try:
            # Validate product identification
            product_filter = self._build_product_filter(arguments)
            if not product_filter:
                return "❌ Error: Please provide product_id, product_number, or sku"
            
            # Execute all API calls in parallel using asyncio
            return asyncio.run(self._execute_parallel_api_calls(product_filter, arguments))
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_product_filter(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build product filter for single product lookup.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with filter parameters and product ID if available
        """
        # Priority order for product identification
        filter_options = [
            ('product_id', 'id'),
            ('product_number', 'number'),
            ('sku', 'number')  # SKU is usually stored in number field
        ]
        
        for mcp_param, xentral_key in filter_options:
            if mcp_param in arguments and arguments[mcp_param]:
                # For direct product ID access, store it separately
                if mcp_param == 'product_id':
                    return {
                        'product_id': str(arguments[mcp_param]),
                        'filter_type': 'direct'
                    }
                else:
                    # Use array-style filters for number/sku searches
                    return {
                        'filter[0][key]': xentral_key,
                        'filter[0][op]': 'equals',
                        'filter[0][value]': str(arguments[mcp_param]),
                        'filter_type': 'search'
                    }
        
        return {}

    async def _execute_parallel_api_calls(self, product_filter: Dict[str, str], arguments: Dict[str, Any]) -> str:
        """
        Execute all API calls in parallel and format the response.
        
        Args:
            product_filter: Filter parameters for product lookup
            arguments: Original MCP arguments
            
        Returns:
            Formatted product overview
        """
        try:
            # First, load product data to get the product ID for nested APIs
            product_data = await self._load_product_data(product_filter)
            
            # Update filter with product ID for nested APIs
            updated_filter = product_filter.copy()
            if isinstance(product_data, dict) and product_data.get('id'):
                updated_filter['product_id'] = str(product_data['id'])
                updated_filter['filter_type'] = 'direct'
            
            # Execute remaining API calls in parallel using the updated filter
            tasks = [
                self._load_inventory_data(updated_filter),
                self._load_sales_prices_data(updated_filter),
                self._load_purchase_prices_data(updated_filter),
                self._load_product_storage_locations_data(updated_filter),
                self._load_product_sales_orders_data(updated_filter),
                self._load_product_purchase_orders_data(updated_filter),
                self._load_product_production_orders_data(updated_filter),
                self._load_product_reservations_data(updated_filter),
                self._load_product_parts_data(updated_filter),
                self._load_product_properties_data(updated_filter)
            ]
            
            # Execute all tasks in parallel
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Assign results and handle exceptions
            (inventory_data, sales_prices_data, purchase_prices_data,
             product_storage_locations_data, product_sales_orders_data,
             product_purchase_orders_data, product_production_orders_data,
             product_reservations_data, product_parts_data, product_properties_data) = results
            
            # Handle exceptions in results
            if isinstance(product_data, Exception):
                product_data = {}
            if isinstance(inventory_data, Exception):
                inventory_data = {}
            if isinstance(sales_prices_data, Exception):
                sales_prices_data = []
            if isinstance(purchase_prices_data, Exception):
                purchase_prices_data = []
            if isinstance(product_storage_locations_data, Exception):
                product_storage_locations_data = []
            if isinstance(product_sales_orders_data, Exception):
                product_sales_orders_data = []
            if isinstance(product_purchase_orders_data, Exception):
                product_purchase_orders_data = []
            if isinstance(product_production_orders_data, Exception):
                product_production_orders_data = []
            if isinstance(product_reservations_data, Exception):
                product_reservations_data = []
            if isinstance(product_parts_data, Exception):
                product_parts_data = []
            if isinstance(product_properties_data, Exception):
                product_properties_data = []
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                raw_data = {
                    'product_data': product_data,
                    'inventory_data': inventory_data,
                    'sales_prices_data': sales_prices_data,
                    'purchase_prices_data': purchase_prices_data,
                    'product_storage_locations_data': product_storage_locations_data,
                    'product_sales_orders_data': product_sales_orders_data,
                    'product_purchase_orders_data': product_purchase_orders_data,
                    'product_production_orders_data': product_production_orders_data,
                    'product_reservations_data': product_reservations_data,
                    'product_parts_data': product_parts_data,
                    'product_properties_data': product_properties_data
                }
                return self.format_raw_response(raw_data)
            
            # Extract product identifier for display
            product_id = product_filter.get('filter[0][value]', 'Unknown')
            
            # Format and return response
            return self._format_product_overview(
                product_data, inventory_data, sales_prices_data, purchase_prices_data,
                product_storage_locations_data, product_sales_orders_data,
                product_purchase_orders_data, product_production_orders_data,
                product_reservations_data, product_parts_data, product_properties_data,
                product_id
            )
            
        except Exception as e:
            return f"❌ Error executing parallel API calls: {str(e)}"

    async def _load_product_data(self, product_filter: Dict[str, str]) -> Dict[str, Any]:
        """Load product data from Xentral API"""
        try:
            # Use direct product ID access if available
            if product_filter.get('filter_type') == 'direct' and product_filter.get('product_id'):
                url = self.build_api_url(f'api/v1/products/{product_filter["product_id"]}')
                response_data = self.make_request('GET', url)
                
                if response_data.get('data'):
                    product = response_data['data']
                    return {
                        'id': product.get('id'),
                        'name': product.get('name'),
                        'sku': product.get('number'),  # Xentral uses 'number' field for SKU
                        'description': product.get('description_short') or product.get('description'),
                        'price': product.get('sales_price'),
                        'cost_price': product.get('purchase_price'),
                        'currency': 'EUR',  # Default currency
                        'unit': product.get('unit'),
                        'weight': product.get('weight'),
                        'status': product.get('status'),
                        'tax_rate': product.get('tax_rate'),
                        'barcode': product.get('ean'),
                        'category': product.get('category'),
                        'brand': product.get('manufacturer'),
                        'created_at': product.get('created_at'),
                        'updated_at': product.get('updated_at'),
                        'stock_count': product.get('stockCount', 0)  # Include stock data
                    }
            else:
                # Search via filters
                url = self.build_api_url('api/v1/products')
                params = {}
                # Add array-style filters, excluding filter_type
                for key, value in product_filter.items():
                    if key != 'filter_type':
                        params[key] = value
                
                response_data = self.make_request('GET', url, params=params)
                
                if response_data.get('data'):
                    product = response_data['data'][0]
                    return {
                        'id': product.get('id'),
                        'name': product.get('name'),
                        'sku': product.get('number'),  # Xentral uses 'number' field for SKU
                        'description': product.get('description_short') or product.get('description'),
                        'price': product.get('sales_price'),
                        'cost_price': product.get('purchase_price'),
                        'currency': 'EUR',  # Default currency
                        'unit': product.get('unit'),
                        'weight': product.get('weight'),
                        'status': product.get('status'),
                        'tax_rate': product.get('tax_rate'),
                        'barcode': product.get('ean'),
                        'category': product.get('category'),
                        'brand': product.get('manufacturer'),
                        'created_at': product.get('created_at'),
                        'updated_at': product.get('updated_at'),
                        'stock_count': product.get('stockCount', 0)  # Include stock data
                    }
            return {}
        except Exception as e:
            raise XentralAPIError(f"Failed to load product data: {str(e)}")

    async def _load_inventory_data(self, product_filter: Dict[str, str]) -> Dict[str, Any]:
        """Load inventory data from product data (inventory API doesn't exist)"""
        try:
            # Inventory data comes from the main product API via stockCount
            # This method is kept for compatibility but returns empty data
            # as stockCount is already included in product data
            return {
                'quantity_on_hand': 0,
                'quantity_reserved': 0,
                'quantity_available': 0,
                'quantity_on_order': 0,
                'warehouses': []
            }
        except Exception as e:
            raise XentralAPIError(f"Failed to load inventory data: {str(e)}")

    async def _load_sales_prices_data(self, product_filter: Dict[str, str]) -> List[Dict[str, Any]]:
        """Load sales prices from Xentral API"""
        try:
            url = self.build_api_url('api/v1/salesPrices')  # Correct API name
            params = {}
            
            # Add product filter using correct provider.py syntax
            if product_filter.get('product_id'):
                params['filter[0][key]'] = 'productId'
                params['filter[0][op]'] = 'equals'
                params['filter[0][value]'] = product_filter['product_id']
                params['page[number]'] = '1'
                params['page[size]'] = '50'
            
            response_data = self.make_request('GET', url, params=params)
            
            prices_data = []
            if response_data.get('data'):
                for price in response_data['data']:
                    # Map based on provider.py structure
                    price_info = price.get('price', {})
                    price_value = price_info.get('amount', 0) if isinstance(price_info, dict) else price.get('price', 0)
                    prices_data.append({
                        'price_group': price.get('customerGroup', 'Standard'),
                        'price': float(price_value),
                        'currency': price_info.get('currency', 'EUR') if isinstance(price_info, dict) else 'EUR',
                        'min_quantity': int(price.get('amount', 1)),  # amount field for min quantity
                        'valid_until': price.get('expiresAt', 'unbegrenzt'),
                        'is_active': price.get('isActive', True)
                    })
            
            return prices_data
        except Exception as e:
            raise XentralAPIError(f"Failed to load sales prices: {str(e)}")

    async def _load_purchase_prices_data(self, product_filter: Dict[str, str]) -> List[Dict[str, Any]]:
        """Load purchase prices from Xentral API"""
        try:
            url = self.build_api_url('api/v1/purchasePrices')  # Correct API name
            params = {}
            
            # Add product filter using correct provider.py syntax
            if product_filter.get('product_id'):
                params['filter[0][key]'] = 'product'
                params['filter[0][op]'] = 'equals'
                params['filter[0][value]'] = product_filter['product_id']
                params['page[number]'] = '1'
                params['page[size]'] = '50'
            
            response_data = self.make_request('GET', url, params=params)
            
            prices_data = []
            if response_data.get('data'):
                for price in response_data['data']:
                    # Map based on provider.py structure
                    supplier_data = price.get('supplier', {})
                    price_info = price.get('price', {})
                    price_value = price_info.get('amount', 0) if isinstance(price_info, dict) else price.get('price', 0)
                    supplier_id = str(supplier_data.get('id', '')) if isinstance(supplier_data, dict) else str(price.get('supplier', ''))
                    
                    prices_data.append({
                        'supplier_name': supplier_id,  # Use supplier ID as name (as per provider.py)
                        'supplier_designation': price.get('supplierDesignation'),
                        'supplier_item_number': price.get('supplierItemNumber'),
                        'price': float(price_value),
                        'currency': price_info.get('currency', 'EUR') if isinstance(price_info, dict) else 'EUR',
                        'from_quantity': int(price.get('fromQuantity', 1)),
                        'expires_at': price.get('expiresAt', 'unbegrenzt'),
                        'is_standard_supplier': price.get('isStandardSupplier', False),
                        'is_active': price.get('isActive', True)
                    })
            
            return prices_data
        except Exception as e:
            raise XentralAPIError(f"Failed to load purchase prices: {str(e)}")

    async def _load_product_storage_locations_data(self, product_filter: Dict[str, str]) -> List[Dict[str, Any]]:
        """Load product storage locations from Xentral API"""
        try:
            # Use the correct nested API pattern with product ID
            product_id = None
            if product_filter.get('filter_type') == 'direct':
                product_id = product_filter.get('product_id')
            elif product_filter.get('filter[0][value]'):
                # Try to get product ID from previous lookup
                product_id = product_filter.get('filter[0][value]')
            
            if not product_id:
                return []
                
            url = self.build_api_url(f'api/v1/products/{product_id}/storageLocations')  # Correct nested API
            params = {}
            
            response_data = self.make_request('GET', url, params=params)
            
            locations_data = []
            if response_data.get('data'):
                for location in response_data['data']:
                    locations_data.append({
                        'storage_location_name': location.get('storage_location_name'),
                        'warehouse_name': location.get('warehouse_name'),
                        'amount': float(location.get('amount', 0)),
                        'storage_location_id': location.get('storage_location_id'),
                        'warehouse_id': location.get('warehouse_id')
                    })
            
            return locations_data
        except Exception as e:
            raise XentralAPIError(f"Failed to load product storage locations: {str(e)}")

    async def _load_product_sales_orders_data(self, product_filter: Dict[str, str]) -> List[Dict[str, Any]]:
        """Load product sales orders from Xentral API"""
        try:
            # Use the correct nested API pattern from provider.py
            product_id = product_filter.get('product_id')
            if not product_id:
                return []
                
            url = self.build_api_url(f'api/v1/products/{product_id}/salesOrdersPositions')
            params = {}
            
            response_data = self.make_request('GET', url, params=params)
            
            orders_data = []
            if response_data.get('data'):
                for item in response_data['data']:
                    # Map based on provider.py ProductSalesOrder structure
                    sales_order = item.get('salesOrder', {})
                    customer_data = sales_order.get('customer', {})
                    
                    orders_data.append({
                        'sales_order_id': sales_order.get('id'),
                        'sales_order_number': sales_order.get('number'),  # 'number' not 'documentNumber'
                        'customer_name': customer_data.get('name', ''),
                        'customer_number': customer_data.get('number', ''),
                        'quantity': float(item.get('amount', 0)),  # 'amount' not 'quantity'
                        'unit_price': 0,  # Not available in this API
                        'total_price': 0,  # Not available in this API
                        'currency': 'EUR',
                        'order_date': None,  # Not available in this API
                        'delivery_date': item.get('desiredDeliveryDate'),
                        'status': sales_order.get('status', '')
                    })
            
            return orders_data
        except Exception as e:
            raise XentralAPIError(f"Failed to load product sales orders: {str(e)}")

    async def _load_product_purchase_orders_data(self, product_filter: Dict[str, str]) -> List[Dict[str, Any]]:
        """Load product purchase orders from Xentral API"""
        try:
            # Use the correct nested API pattern from provider.py
            product_id = product_filter.get('product_id')
            if not product_id:
                return []
                
            url = self.build_api_url(f'api/v1/products/{product_id}/purchaseOrdersPositions')
            params = {}
            
            response_data = self.make_request('GET', url, params=params)
            
            orders_data = []
            if response_data.get('data'):
                for item in response_data['data']:
                    # Map based on provider.py ProductPurchaseOrder structure
                    purchase_order = item.get('purchaseOrder', {})
                    supplier_data = purchase_order.get('supplier', {})
                    
                    orders_data.append({
                        'purchase_order_id': purchase_order.get('id'),
                        'purchase_order_number': purchase_order.get('number'),  # 'number' not 'documentNumber'
                        'supplier_name': supplier_data.get('name', ''),
                        'supplier_number': supplier_data.get('number', ''),
                        'quantity': float(item.get('amount', 0)),  # 'amount' not 'quantity'
                        'unit_price': 0,  # Not available in this API
                        'total_price': 0,  # Not available in this API
                        'currency': 'EUR',
                        'order_date': None,  # Not available in this API
                        'expected_delivery_date': item.get('expectedDeliveryDate'),
                        'status': purchase_order.get('status', '')
                    })
            
            return orders_data
        except Exception as e:
            raise XentralAPIError(f"Failed to load product purchase orders: {str(e)}")

    async def _load_product_production_orders_data(self, product_filter: Dict[str, str]) -> List[Dict[str, Any]]:
        """Load product production orders from Xentral API"""
        try:
            # Use the correct nested API pattern from provider.py
            product_id = product_filter.get('product_id')
            if not product_id:
                return []
                
            url = self.build_api_url(f'api/v1/products/{product_id}/productionsPositions')
            params = {}
            
            response_data = self.make_request('GET', url, params=params)
            
            orders_data = []
            if response_data.get('data'):
                for item in response_data['data']:
                    # Map based on provider.py ProductProductionOrder structure
                    production_data = item.get('production', {})  # 'production' not 'productionOrder'
                    customer_data = production_data.get('customer', {})
                    
                    orders_data.append({
                        'production_order_id': production_data.get('id'),
                        'production_order_number': production_data.get('number'),  # 'number' not 'documentNumber'
                        'facility_name': '',  # Not available in production structure
                        'customer_name': customer_data.get('name', ''),
                        'quantity': float(item.get('amount', 0)),  # 'amount' not 'quantity'
                        'order_date': None,  # Loaded separately in provider.py
                        'expected_completion_date': None,  # Loaded separately in provider.py
                        'status': production_data.get('status', '')
                    })
            
            return orders_data
        except Exception as e:
            raise XentralAPIError(f"Failed to load product production orders: {str(e)}")

    async def _load_product_reservations_data(self, product_filter: Dict[str, str]) -> List[Dict[str, Any]]:
        """Load product reservations from Xentral API"""
        try:
            # Use the correct nested API pattern from provider.py
            product_id = product_filter.get('product_id')
            if not product_id:
                return []
                
            url = self.build_api_url(f'api/v1/products/{product_id}/reservations')
            params = {}
            
            response_data = self.make_request('GET', url, params=params)
            
            reservations_data = []
            if response_data.get('data'):
                for reservation in response_data['data']:
                    # Map based on provider.py ProductReservation structure
                    customer_data = reservation.get('customer', {})
                    reason = reservation.get('reason', '')
                    
                    # Extract order number from reason field
                    order_number = ''
                    if 'Auftrag' in reason:
                        import re
                        match = re.search(r'Auftrag\s+(\d+)', reason)
                        if match:
                            order_number = match.group(1)
                    
                    reservations_data.append({
                        'order_number': order_number,
                        'customer_name': customer_data.get('name', ''),
                        'quantity': float(reservation.get('amount', 0)),  # 'amount' not 'quantity'
                        'delivery_date': None,  # Not available in API
                        'reserved_at': None,  # Not available in API
                        'status': reason,  # Use reason as status
                        'warehouse_name': '',  # Not available in API
                        'storage_location_name': ''  # Not available in API
                    })
            
            return reservations_data
        except Exception as e:
            raise XentralAPIError(f"Failed to load product reservations: {str(e)}")

    async def _load_product_parts_data(self, product_filter: Dict[str, str]) -> List[Dict[str, Any]]:
        """Load product parts (BOM) from Xentral API"""
        try:
            # Use the correct nested API pattern from provider.py
            product_id = product_filter.get('product_id')
            if not product_id:
                return []
                
            url = self.build_api_url(f'api/v1/products/{product_id}/parts')
            params = {}
            
            response_data = self.make_request('GET', url, params=params)
            
            parts_data = []
            if response_data.get('data'):
                for part in response_data['data']:
                    # Map based on provider.py ProductPart structure
                    product_data = part.get('product', {})  # Component product info
                    
                    parts_data.append({
                        'part_product_id': str(product_data.get('id', '')),
                        'part_product_sku': product_data.get('number', ''),
                        'part_product_name': product_data.get('name', ''),
                        'quantity': float(part.get('amount', 0)),  # 'amount' not 'quantity'
                        'unit': part.get('unit', ''),
                        'position': part.get('position'),
                        'part_type': part.get('type', ''),
                        'is_optional': part.get('isOptional', False)
                    })
            
            return parts_data
        except Exception as e:
            raise XentralAPIError(f"Failed to load product parts: {str(e)}")

    async def _load_product_properties_data(self, product_filter: Dict[str, str]) -> List[Dict[str, Any]]:
        """Load product properties from Xentral API"""
        try:
            # Use the correct nested API pattern from provider.py
            product_id = product_filter.get('product_id')
            if not product_id:
                return []
                
            url = self.build_api_url(f'api/v1/products/{product_id}/properties')
            params = {}
            
            response_data = self.make_request('GET', url, params=params)
            
            properties_data = []
            if response_data.get('data'):
                for prop in response_data['data']:
                    # Map based on provider.py ProductProperty structure
                    properties_data.append({
                        'property_name': prop.get('name'),
                        'property_value': prop.get('value'),
                        'property_type': prop.get('type'),
                        'property_unit': prop.get('unit'),
                        'property_group': prop.get('group'),
                        'is_visible': prop.get('isVisible', True)
                    })
            
            return properties_data
        except Exception as e:
            raise XentralAPIError(f"Failed to load product properties: {str(e)}")

    def _format_product_overview(self, product_data: Dict[str, Any], inventory_data: Dict[str, Any],
                                sales_prices_data: List[Dict[str, Any]], purchase_prices_data: List[Dict[str, Any]],
                                product_storage_locations_data: List[Dict[str, Any]], product_sales_orders_data: List[Dict[str, Any]],
                                product_purchase_orders_data: List[Dict[str, Any]], product_production_orders_data: List[Dict[str, Any]],
                                product_reservations_data: List[Dict[str, Any]], product_parts_data: List[Dict[str, Any]],
                                product_properties_data: List[Dict[str, Any]], product_id: str) -> str:
        """
        Format product API response data for detailed overview display.
        
        Args:
            All product-related data dictionaries and lists
            product_id: The product ID
            
        Returns:
            Formatted string with complete product information
        """
        if not product_data:
            return f"🔍 No product found with ID '{product_id}'."
        
        output = []
        
        # Product Header
        product_name = product_data.get('name', 'N/A')
        product_sku = product_data.get('sku', product_id)
        output.append(f"📦 **Product Overview: {product_name}** (#{product_sku})")
        output.append("=" * 60)
        output.append("")
        
        # Basic Product Information
        output.append("## 📊 Product Details")
        
        description = product_data.get('description', 'N/A')
        category = product_data.get('category', 'N/A')
        brand = product_data.get('brand', 'N/A')
        unit = product_data.get('unit', 'N/A')
        weight = product_data.get('weight', 'N/A')
        barcode = product_data.get('barcode', 'N/A')
        status = product_data.get('status', 'N/A')
        
        output.append(f"**Description:** {description}")
        output.append(f"**Category:** {category}")
        output.append(f"**Brand:** {brand}")
        output.append(f"**Unit:** {unit}")
        if weight and weight != 'N/A':
            output.append(f"**Weight:** {weight}")
        if barcode and barcode != 'N/A':
            output.append(f"**Barcode:** {barcode}")
        output.append(f"**Status:** {status}")
        output.append("")
        
        # Pricing Information
        sales_price = product_data.get('price')
        cost_price = product_data.get('cost_price')
        currency = product_data.get('currency', 'EUR')
        
        if sales_price or cost_price:
            output.append("## 💰 Pricing")
            if sales_price:
                output.append(f"**Sales Price:** {sales_price} {currency}")
            if cost_price:
                output.append(f"**Cost Price:** {cost_price} {currency}")
            output.append("")
        
        # Inventory Information
        output.append("## 📈 Inventory Status")
        
        # Use stockCount from product data instead of inventory API
        stock_count = product_data.get('stock_count', 0)
        quantity_on_hand = inventory_data.get('quantity_on_hand', stock_count)
        quantity_reserved = inventory_data.get('quantity_reserved', 0)
        quantity_available = inventory_data.get('quantity_available', stock_count)
        quantity_on_order = inventory_data.get('quantity_on_order', 0)
        
        output.append(f"**Stock Count:** {stock_count}")
        if quantity_on_hand != stock_count:
            output.append(f"**On Hand:** {quantity_on_hand}")
        if quantity_reserved > 0:
            output.append(f"**Reserved:** {quantity_reserved}")
        if quantity_available != stock_count:
            output.append(f"**Available:** {quantity_available}")
        if quantity_on_order > 0:
            output.append(f"**On Order:** {quantity_on_order}")
        output.append("")
        
        # Sales Prices - Always show section
        output.append("## 💵 Sales Prices")
        if sales_prices_data:
            for price in sales_prices_data[:5]:  # Show max 5 prices
                price_group = price.get('price_group', 'Standard')
                price_value = price.get('price', 0)
                currency = price.get('currency', 'EUR')
                min_qty = price.get('min_quantity', 1)
                output.append(f"• **{price_group}:** {price_value} {currency} (from {min_qty} units)")
            if len(sales_prices_data) > 5:
                output.append(f"• *... and {len(sales_prices_data) - 5} more price levels*")
        else:
            output.append("No sales prices defined for this product.")
        output.append("")
        
        # Purchase Prices - Always show section
        output.append("## 🛒 Purchase Prices")
        if purchase_prices_data:
            for price in purchase_prices_data[:5]:  # Show max 5 suppliers
                supplier = price.get('supplier_name', 'Unknown')
                price_value = price.get('price', 0)
                currency = price.get('currency', 'EUR')
                from_qty = price.get('from_quantity', 1)
                is_standard = " ⭐" if price.get('is_standard_supplier') else ""
                output.append(f"• **{supplier}:** {price_value} {currency} (from {from_qty} units){is_standard}")
            if len(purchase_prices_data) > 5:
                output.append(f"• *... and {len(purchase_prices_data) - 5} more suppliers*")
        else:
            output.append("No purchase prices defined for this product.")
        output.append("")
        
        # Storage Locations
        if product_storage_locations_data:
            output.append("## 📍 Storage Locations")
            for location in product_storage_locations_data:
                warehouse = location.get('warehouse_name', 'Unknown')
                storage_loc = location.get('storage_location_name', 'Unknown')
                amount = location.get('amount', 0)
                output.append(f"• **{warehouse}** - {storage_loc}: {amount}")
            output.append("")
        
        # Recent Sales Orders - Always show section
        output.append("## 📋 Recent Sales Orders")
        if product_sales_orders_data:
            for order in product_sales_orders_data[:5]:  # Show max 5 orders
                order_number = order.get('sales_order_number', 'N/A')
                customer = order.get('customer_name', 'N/A')
                quantity = order.get('quantity', 0)
                status = order.get('status', 'N/A')
                order_date = order.get('order_date', 'N/A')
                output.append(f"• **{order_number}** - {customer} ({quantity} units) - {status}")
                if order_date != 'N/A':
                    output.append(f"  Date: {order_date}")
            if len(product_sales_orders_data) > 5:
                output.append(f"• *... and {len(product_sales_orders_data) - 5} more orders*")
        else:
            output.append("No recent sales orders found for this product.")
        output.append("")
        
        # Recent Purchase Orders - Always show section
        output.append("## 🛒 Recent Purchase Orders")
        if product_purchase_orders_data:
            for order in product_purchase_orders_data[:5]:  # Show max 5 orders
                order_number = order.get('purchase_order_number', 'N/A')
                supplier = order.get('supplier_name', 'N/A')
                quantity = order.get('quantity', 0)
                status = order.get('status', 'N/A')
                order_date = order.get('order_date', 'N/A')
                output.append(f"• **{order_number}** - {supplier} ({quantity} units) - {status}")
                if order_date != 'N/A':
                    output.append(f"  Date: {order_date}")
            if len(product_purchase_orders_data) > 5:
                output.append(f"• *... and {len(product_purchase_orders_data) - 5} more orders*")
        else:
            output.append("No recent purchase orders found for this product.")
        output.append("")
        
        # Production Orders - Always show section
        output.append("## 🏭 Production Orders")
        if product_production_orders_data:
            for order in product_production_orders_data[:5]:  # Show max 5 orders
                order_number = order.get('production_order_number', 'N/A')
                facility = order.get('facility_name', 'N/A')
                quantity = order.get('quantity', 0)
                status = order.get('status', 'N/A')
                output.append(f"• **{order_number}** - {facility} ({quantity} units) - {status}")
            if len(product_production_orders_data) > 5:
                output.append(f"• *... and {len(product_production_orders_data) - 5} more orders*")
        else:
            output.append("No production orders found for this product.")
        output.append("")
        
        # Reservations - Always show section
        output.append("## 📋 Active Reservations")
        if product_reservations_data:
            for reservation in product_reservations_data[:5]:  # Show max 5 reservations
                order_number = reservation.get('order_number', 'N/A')
                customer = reservation.get('customer_name', 'N/A')
                quantity = reservation.get('quantity', 0)
                status = reservation.get('status', 'N/A')
                output.append(f"• **{order_number}** - {customer} ({quantity} units) - {status}")
            if len(product_reservations_data) > 5:
                output.append(f"• *... and {len(product_reservations_data) - 5} more reservations*")
        else:
            output.append("No active reservations found for this product.")
        output.append("")
        
        # Bill of Materials - Always show section
        output.append("## 🔧 Bill of Materials")
        if product_parts_data:
            for part in product_parts_data:
                part_name = part.get('part_product_name', 'N/A')
                part_sku = part.get('part_product_sku', 'N/A')
                quantity = part.get('quantity', 0)
                unit = part.get('unit', 'pcs')
                optional = " (Optional)" if part.get('is_optional') else ""
                output.append(f"• **{part_name}** (#{part_sku}): {quantity} {unit}{optional}")
        else:
            output.append("No bill of materials defined for this product.")
        output.append("")
        
        # Product Properties - Always show section
        output.append("## 🏷️ Properties")
        if product_properties_data:
            visible_props = [p for p in product_properties_data if p.get('is_visible', True)]
            if visible_props:
                for prop in visible_props:
                    prop_name = prop.get('property_name', 'N/A')
                    prop_value = prop.get('property_value', 'N/A')
                    prop_unit = prop.get('property_unit', '')
                    unit_suffix = f" {prop_unit}" if prop_unit else ""
                    output.append(f"• **{prop_name}:** {prop_value}{unit_suffix}")
            else:
                output.append("No visible properties defined for this product.")
        else:
            output.append("No properties defined for this product.")
        output.append("")
        
        # Timestamps
        created_at = product_data.get('created_at')
        updated_at = product_data.get('updated_at')
        
        if created_at or updated_at:
            output.append("## 🕒 Timestamps")
            if created_at:
                output.append(f"**Created:** {created_at}")
            if updated_at:
                output.append(f"**Updated:** {updated_at}")
        
        return "\n".join(output)