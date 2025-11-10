"""
Xentral API implementation for search_products tool.

This module implements the search_products MCP tool which searches for products
in Xentral using the /v2/products endpoint with comprehensive filtering options.
"""

from typing import Dict, Any, List, Union
from .base import XentralAPIBase, XentralAPIError


class SearchProducts(XentralAPIBase):
    """Handle search_products with Xentral API v2/products endpoint."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute search_products API call.
        
        Args:
            arguments: MCP tool arguments containing search parameters
            
        Returns:
            Formatted string with product search results
        """
        try:
            # Build API URL - v2 API needs /api/ prefix
            url = self.build_api_url('api/v2/products')
            
            # Build request parameters
            params = {}
            
            # Add filters - v2 API uses different filter format
            filter_params = self._build_product_filters(arguments)
            params.update(filter_params)
            
            # Add sorting
            sort_params = self._build_product_sorting(arguments)
            params.update(sort_params)
            
            # Add pagination
            pagination_params = self._build_product_pagination(arguments)
            params.update(pagination_params)
            
            # Debug: Log the exact API call being made
            print(f"DEBUG: API URL: {url}")
            print(f"DEBUG: API params: {params}")
            
            # Make API request
            response_data = self.make_request('GET', url, params=params)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response_data)
            
            # Format and return response
            return self._format_product_response(response_data)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_product_filters(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build product-specific filters from MCP arguments for Xentral API v2.
        
        The v2 API uses filter arrays with key, op, value structure.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with filter parameters for Xentral API v2
        """
        filters = []
        
        # Simple text search filters (equals operation)
        text_filters = [
            ('product_id', 'id'),
            ('product_number', 'number'),
            ('name', 'name'),
            ('description', 'description'),
            ('ean', 'ean'),
            ('category', 'category'),
            ('merchandise_group', 'merchandiseGroup'),
            ('manufacturer_name', 'manufacturerName'),
            ('manufacturer_number', 'manufacturerNumber'),
            ('customs_tariff_number', 'customsTariffNumber'),
            ('project', 'project'),
            ('project_name', 'projectName'),
            ('external_reference_number', 'externalReferenceNumber'),
            ('external_reference_name', 'externalReferenceName'),
            ('uuid', 'uuid')
        ]
        
        for mcp_param, api_key in text_filters:
            if mcp_param in arguments and arguments[mcp_param] and str(arguments[mcp_param]).strip():
                filters.append({
                    "key": api_key,
                    "op": "equals",
                    "value": str(arguments[mcp_param]).strip()
                })
        
        # Contains text search filters
        contains_filters = [
            ('name_contains', 'name'),
            ('description_contains', 'description'),
            ('number_contains', 'number')
        ]
        
        for mcp_param, api_key in contains_filters:
            if mcp_param in arguments and arguments[mcp_param] and str(arguments[mcp_param]).strip():
                filters.append({
                    "key": api_key,
                    "op": "contains",
                    "value": str(arguments[mcp_param]).strip()
                })
        
        # Numeric filters
        numeric_filters = [
            ('category_id', 'categoryId'),
            ('tag_id', 'tagId'),
            ('standard_supplier', 'standardSupplier'),
            ('sales_channel', 'salesChannel'),
            ('variant_of', 'variantOf'),
            ('external_reference_target_id', 'externalReferenceTargetId')
        ]
        
        for mcp_param, api_key in numeric_filters:
            if mcp_param in arguments and arguments[mcp_param] and arguments[mcp_param] != 0:
                filters.append({
                    "key": api_key,
                    "op": "equals",
                    "value": str(arguments[mcp_param])
                })
        
        # Price filters (greater than or equals)
        price_filters = [
            ('purchase_price_net_min', 'purchasePriceNet'),
            ('purchase_price_gross_min', 'purchasePriceGross'),
            ('sales_price_net_min', 'salesPriceNet'),
            ('sales_price_gross_min', 'salesPriceGross')
        ]
        
        for mcp_param, api_key in price_filters:
            if mcp_param in arguments and arguments[mcp_param] and arguments[mcp_param] != 0:
                filters.append({
                    "key": api_key,
                    "op": "greaterThanOrEquals",
                    "value": str(arguments[mcp_param])
                })
        
        # Max price filters (less than or equals)
        max_price_filters = [
            ('purchase_price_net_max', 'purchasePriceNet'),
            ('purchase_price_gross_max', 'purchasePriceGross'),
            ('sales_price_net_max', 'salesPriceNet'),
            ('sales_price_gross_max', 'salesPriceGross')
        ]
        
        for mcp_param, api_key in max_price_filters:
            if mcp_param in arguments and arguments[mcp_param] and arguments[mcp_param] != 0:
                filters.append({
                    "key": api_key,
                    "op": "lessThanOrEquals",
                    "value": str(arguments[mcp_param])
                })
        
        # Quantity filters
        quantity_filters = [
            ('purchased_count_min', 'purchasedCount'),
            ('available_count_min', 'availableCount'),
            ('in_production_count_min', 'inProductionCount')
        ]
        
        for mcp_param, api_key in quantity_filters:
            if mcp_param in arguments and arguments[mcp_param] and arguments[mcp_param] != 0:
                filters.append({
                    "key": api_key,
                    "op": "greaterThanOrEquals",
                    "value": str(arguments[mcp_param])
                })
        
        # Boolean filters
        boolean_filters = [
            ('only_stock_items', 'onlyStockItems'),
            ('no_stock_items', 'noStockItems'),
            ('only_variants', 'onlyVariants'),
            ('no_variants', 'noVariants'),
            ('only_parts_list', 'onlyPartsList'),
            ('no_parts_list', 'noPartsList'),
            ('only_active', 'onlyActive'),
            ('only_locked', 'onlyLocked'),
            ('only_in_stock', 'onlyInStock'),
            ('is_stock_item', 'isStockItem'),
            ('is_discount_product', 'isDiscountProduct'),
            ('is_shipping_costs_product', 'isShippingCostsProduct'),
            ('is_variant', 'isVariant')
        ]
        
        for mcp_param, api_key in boolean_filters:
            if mcp_param in arguments and arguments[mcp_param] is not None:
                # Convert to boolean if it's a string
                value = arguments[mcp_param]
                if isinstance(value, str):
                    value = value.lower() in ('true', '1', 'yes', 'on')
                # Only add boolean filters when they are True (v2 API doesn't like false filters)
                if value:
                    filters.append({
                        "key": api_key,
                        "op": "is",
                        "value": "true"
                    })
        
        # Date filters
        if 'updated_at_from' in arguments and arguments['updated_at_from'] and str(arguments['updated_at_from']).strip():
            filters.append({
                "key": "updatedAt",
                "op": "greaterThanOrEquals",
                "value": str(arguments['updated_at_from']).strip()
            })
        
        if 'updated_at_to' in arguments and arguments['updated_at_to'] and str(arguments['updated_at_to']).strip():
            filters.append({
                "key": "updatedAt",
                "op": "lessThanOrEquals",
                "value": str(arguments['updated_at_to']).strip()
            })
        
        # Free field filters (example for first few)
        for i in range(1, 11):  # Support first 10 free fields
            free_field_param = f'free_field_{i}'
            if free_field_param in arguments and arguments[free_field_param] and str(arguments[free_field_param]).strip():
                filters.append({
                    "key": f"freeField{i}",
                    "op": "equals",
                    "value": str(arguments[free_field_param]).strip()
                })
        
        # Convert filters to v2 API format - v2 uses URL parameters not JSON
        params = {}
        if filters:
            for i, filter_obj in enumerate(filters):
                params[f'filter[{i}][key]'] = filter_obj['key']
                params[f'filter[{i}][op]'] = filter_obj['op']
                params[f'filter[{i}][value]'] = filter_obj['value']
        
        return params

    def _build_product_sorting(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build sorting parameters for products.
        v2 API doesn't support sorting parameters.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Empty dict - no sorting for v2 API
        """
        # v2 Products API doesn't support sorting parameters
        return {}

    def _build_product_pagination(self, arguments: Dict[str, Any]) -> Dict[str, Union[str, int]]:
        """
        Build pagination parameters for products.
        v2 API uses page[number] and page[size] format.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with pagination parameters in v2 format
        """
        params = {}
        
        # Page number - v2 API uses page[number] format
        if 'page' in arguments and arguments['page'] and int(arguments['page']) > 0:
            params['page[number]'] = int(arguments['page'])
        
        # Items per page - v2 API uses page[size] format (recommended: 10-50)
        if 'per_page' in arguments and arguments['per_page'] and int(arguments['per_page']) > 0:
            per_page = int(arguments['per_page'])
            # Ensure page size is between 10 and 50 as recommended by v2 API
            per_page = max(10, min(per_page, 50))
            params['page[size]'] = per_page
        elif 'limit' in arguments and arguments['limit'] and int(arguments['limit']) > 0:
            limit = int(arguments['limit'])
            # Ensure page size is between 10 and 50 as recommended by v2 API
            limit = max(10, min(limit, 50))
            params['page[size]'] = limit
        
        return params

    def _format_product_response(self, response_data: Dict[str, Any]) -> str:
        """
        Format product API response data for user-friendly display.
        
        Args:
            response_data: Raw API response data
            
        Returns:
            Formatted string with product information
        """
        if not response_data.get('data'):
            return "🔍 No products found matching the search criteria."
        
        products = response_data['data']
        pagination = response_data.get('pagination', {})
        total = pagination.get('total', len(products))
        current_page = pagination.get('currentPage', 1)
        per_page = pagination.get('perPage', len(products))
        
        # Build response header
        output = [f"📋 Found {total} products"]
        
        if total > per_page:
            total_pages = pagination.get('lastPage', (total + per_page - 1) // per_page)
            output[0] += f" (Page {current_page} of {total_pages})"
        
        output.append("")  # Empty line
        
        # Format each product
        for i, product in enumerate(products[:20], 1):  # Limit to first 20 for readability
            product_info = []
            
            # Product number and name
            product_number = product.get('number', 'N/A')
            product_name = product.get('name', 'N/A')
            product_id = product.get('id', 'N/A')
            product_info.append(f"**Product #{product_number}** - {product_name} (ID: {product_id})")
            
            # Description
            description = product.get('description')
            if description:
                # Truncate long descriptions
                if len(description) > 100:
                    description = description[:97] + "..."
                product_info.append(f"📝 Description: {description}")
            
            # Category and merchandise group
            category = product.get('category')
            merchandise_group = product.get('merchandiseGroup')
            if category:
                product_info.append(f"🏷️  Category: {category}")
            if merchandise_group:
                product_info.append(f"📊 Merchandise Group: {merchandise_group}")
            
            # Prices
            purchase_price_net = product.get('purchasePriceNet')
            purchase_price_gross = product.get('purchasePriceGross')
            sales_price_net = product.get('salesPriceNet')
            sales_price_gross = product.get('salesPriceGross')
            
            if purchase_price_net is not None:
                product_info.append(f"💰 Purchase Price (Net): {purchase_price_net} EUR")
            if sales_price_net is not None:
                product_info.append(f"💸 Sales Price (Net): {sales_price_net} EUR")
            
            # Stock information
            available_count = product.get('availableCount')
            purchased_count = product.get('purchasedCount')
            in_production_count = product.get('inProductionCount')
            
            if available_count is not None:
                product_info.append(f"📦 Available: {available_count}")
            if in_production_count is not None and in_production_count > 0:
                product_info.append(f"🏭 In Production: {in_production_count}")
            
            # EAN and manufacturer
            ean = product.get('ean')
            manufacturer_name = product.get('manufacturerName')
            manufacturer_number = product.get('manufacturerNumber')
            
            if ean:
                product_info.append(f"🔢 EAN: {ean}")
            if manufacturer_name:
                product_info.append(f"🏭 Manufacturer: {manufacturer_name}")
            if manufacturer_number:
                product_info.append(f"🔢 Manufacturer Number: {manufacturer_number}")
            
            # Product flags
            flags = []
            if product.get('isStockItem'):
                flags.append("Stock Item")
            if product.get('isVariant'):
                flags.append("Variant")
            if product.get('isDiscountProduct'):
                flags.append("Discount Product")
            if product.get('isShippingCostsProduct'):
                flags.append("Shipping Costs Product")
            
            if flags:
                product_info.append(f"🏷️  Flags: {', '.join(flags)}")
            
            # Project information
            project = product.get('project')
            project_name = product.get('projectName')
            if project or project_name:
                project_display = project_name if project_name else f"Project {project}"
                product_info.append(f"🎯 Project: {project_display}")
            
            # Format product block
            output.append(f"{i}. {product_info[0]}")
            for info_line in product_info[1:]:
                output.append(f"   {info_line}")
            output.append("")  # Empty line between products
        
        # Add pagination info if there are more results
        if len(products) > 20:
            output.append(f"... and {len(products) - 20} more products on this page")
            output.append("")
        
        if total > len(products):
            remaining = total - len(products)
            output.append(f"💡 **{remaining} more products available.** Use pagination parameters to see more results:")
            output.append(f"   • `page`: {current_page + 1} (next page)")
            output.append(f"   • `per_page`: Number of results per page (max: 100)")
        
        # Add filter suggestions
        output.append("")
        output.append("💡 **Available filters:**")
        output.append("   • Text search: `name`, `description`, `number`")
        output.append("   • Categories: `category`, `merchandise_group`, `category_id`")
        output.append("   • Prices: `sales_price_net_min/max`, `purchase_price_net_min/max`")
        output.append("   • Stock: `available_count_min`, `only_in_stock`, `is_stock_item`")
        output.append("   • Flags: `only_active`, `is_variant`, `only_stock_items`")
        
        return "\n".join(output)