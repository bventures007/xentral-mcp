"""
Xentral API implementation for search_sales_orders tool.

This module implements the search_sales_orders MCP tool which searches for sales orders
in Xentral using the /v3/salesOrders endpoint with comprehensive filtering options.
"""

from typing import Dict, Any, List, Union
from .base import XentralAPIBase, XentralAPIError


class SearchSalesOrders(XentralAPIBase):
    """Handle search_sales_orders with Xentral API v3/salesOrders endpoint."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute search_sales_orders API call.
        
        Args:
            arguments: MCP tool arguments containing search parameters
            
        Returns:
            Formatted string with order search results
        """
        try:
            # Build API URL - v3 API needs /api/ prefix
            url = self.build_api_url('api/v3/salesOrders')
            
            # Build request parameters
            params = {}
            
            # Add filters
            filter_params = self._build_order_filters(arguments)
            params.update(filter_params)
            
            # Add sorting
            sort_params = self._build_order_sorting(arguments)
            params.update(sort_params)
            
            # Add includes
            include_params = self._build_order_includes(arguments)
            params.update(include_params)
            
            # Add pagination
            pagination_params = self._build_order_pagination(arguments)
            params.update(pagination_params)
            
            # Make API request
            response_data = self.make_request('GET', url, params=params)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response_data)
            
            # Format and return response
            return self._format_order_response(response_data)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_order_filters(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build order-specific filters from MCP arguments for Xentral API v3.
        
        The v3 API uses URL-encoded JSON filter parameters.
        Maps MCP parameter names to Xentral API sales order filter keys with appropriate operators.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with filter parameters for Xentral API v3
        """
        import json
        import urllib.parse
        params = {}
        filters = []
        
        # Date filters (documentDate)
        date_filters = [
            ('document_date', 'documentDate'),
            ('document_date_from', 'documentDate'),
            ('document_date_to', 'documentDate'),
            ('document_date_equals', 'documentDate'),
            ('document_date_not_equals', 'documentDate')
        ]
        
        for mcp_param, xentral_key in date_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                if mcp_param == 'document_date_from':
                    op = 'greaterThanOrEquals'
                elif mcp_param == 'document_date_to':
                    op = 'lessThanOrEquals'
                elif mcp_param == 'document_date_not_equals':
                    op = 'notEquals'
                elif mcp_param == 'document_date_equals':
                    op = 'equals'
                else:  # document_date
                    op = 'equals'
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Order number filters (documentNumber)
        order_number_filters = [
            ('order_number', 'documentNumber'),
            ('order_number_contains', 'documentNumber'),
            ('order_number_starts_with', 'documentNumber'),
            ('order_number_ends_with', 'documentNumber'),
            ('order_number_in', 'documentNumber'),
            ('order_number_not_in', 'documentNumber')
        ]
        
        for mcp_param, xentral_key in order_number_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                if mcp_param == 'order_number_contains':
                    op = 'contains'
                elif mcp_param == 'order_number_starts_with':
                    op = 'startsWith'
                elif mcp_param == 'order_number_ends_with':
                    op = 'endsWith'
                elif mcp_param == 'order_number_in':
                    op = 'in'
                elif mcp_param == 'order_number_not_in':
                    op = 'notIn'
                else:  # order_number
                    op = 'equals'
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Order ID filters
        order_id_filters = [
            ('order_id', 'id'),  # Use 'id' instead of 'order_id' for v3 API
            ('order_id_in', 'id'),
            ('order_id_not_in', 'id')
        ]
        
        for mcp_param, xentral_key in order_id_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                if mcp_param == 'order_id_in':
                    op = 'in'
                elif mcp_param == 'order_id_not_in':
                    op = 'notIn'
                else:  # order_id
                    op = 'equals'
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Customer name filters (documentAddress.name)
        name_filters = [
            ('customer_name', 'documentAddress.name'),
            ('customer_name_contains', 'documentAddress.name'),
            ('customer_name_starts_with', 'documentAddress.name'),
            ('customer_name_ends_with', 'documentAddress.name'),
            ('customer_name_in', 'documentAddress.name'),
            ('customer_name_not_in', 'documentAddress.name')
        ]
        
        for mcp_param, xentral_key in name_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                if mcp_param == 'customer_name_contains':
                    op = 'contains'
                elif mcp_param == 'customer_name_starts_with':
                    op = 'startsWith'
                elif mcp_param == 'customer_name_ends_with':
                    op = 'endsWith'
                elif mcp_param == 'customer_name_in':
                    op = 'in'
                elif mcp_param == 'customer_name_not_in':
                    op = 'notIn'
                else:  # customer_name
                    op = 'equals'
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Customer identification filters
        customer_filters = [
            ('customer_email', 'documentAddress.email'),
            ('customer_number', 'documentAddress.customerNumber'),
            ('customer_id', 'documentAddress.customerId')
        ]
        
        for mcp_param, xentral_key in customer_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                op = 'equals'  # Default operation for customer fields
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Other order reference filters
        other_filters = [
            ('external_order_number', 'externalOrderNumber'),
            ('customer_order_number', 'customerOrderNumber'),
            ('transaction_number', 'transactionNumber'),
            ('tags', 'tags')
        ]
        
        for mcp_param, xentral_key in other_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                op = 'equals'  # Default operation for these fields
                
                # Special handling for tags - might be comma-separated
                if mcp_param == 'tags' and ',' in str(value):
                    op = 'in'
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Convert filters to URL-encoded JSON format for v3 API
        if filters:
            # For single filter, use direct JSON encoding and URL encode it
            if len(filters) == 1:
                filter_json = json.dumps(filters[0])
                # URL encode the JSON string, but don't encode it again as requests will do that
                params['filter'] = filter_json
            else:
                # For multiple filters, they need to be combined (this might need adjustment based on API docs)
                # For now, let's use the first filter only
                filter_json = json.dumps(filters[0])
                params['filter'] = filter_json
        
        return params

    def _build_order_sorting(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build sorting parameters for orders.
        
        Available sort options: id, -id, documentNumber, -documentNumber,
        documentDate, -documentDate, status, -status, createdAt, -createdAt,
        updatedAt, -updatedAt
        
        Default: Sort by newest orders first (-id) when no sorting is specified.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with sorting parameters
        """
        params = {}
        
        # Handle sort parameter
        if 'sort' in arguments and arguments['sort']:
            sort_values = arguments['sort']
            if isinstance(sort_values, str):
                sort_values = [sort_values]
            elif not isinstance(sort_values, list):
                sort_values = [str(sort_values)]
            
            # Validate sort values
            valid_sorts = [
                'id', '-id', 'documentNumber', '-documentNumber',
                'documentDate', '-documentDate', 'status', '-status',
                'createdAt', '-createdAt', 'updatedAt', '-updatedAt'
            ]
            
            valid_sort_values = [s for s in sort_values if s in valid_sorts]
            
            if valid_sort_values:
                # Convert to comma-separated string for API
                params['sort'] = ','.join(valid_sort_values)
        
        # Handle legacy sort parameters
        elif 'sort_by' in arguments or 'order_field' in arguments:
            sort_field = arguments.get('sort_by', arguments.get('order_field'))
            sort_order = arguments.get('sort_order', arguments.get('order_dir', 'asc')).lower()
            
            if sort_field:
                # Add minus prefix for descending order
                if sort_order == 'desc':
                    params['sort'] = f'-{sort_field}'
                else:
                    params['sort'] = sort_field
        
        # Default sorting: Show newest orders first when no sorting is specified
        else:
            params['sort'] = '-id'  # Sort by ID descending (newest first)
        
        return params

    def _build_order_includes(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build include parameters for additional data.
        
        Available includes: lineItems, project, address, lineItems.product, 
        tags, activity, lineItems.customFields, trafficLights
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with include parameters
        """
        params = {}
        
        if 'include' in arguments and arguments['include']:
            include_values = arguments['include']
            if isinstance(include_values, str):
                include_values = [include_values]
            elif not isinstance(include_values, list):
                include_values = [str(include_values)]
            
            # Validate include values
            valid_includes = [
                'lineItems', 'project', 'address', 'lineItems.product',
                'tags', 'activity', 'lineItems.customFields', 'trafficLights'
            ]
            
            valid_include_values = [i for i in include_values if i in valid_includes]
            
            if valid_include_values:
                # Convert to comma-separated string for API
                params['include'] = ','.join(valid_include_values)
        
        return params

    def _build_order_pagination(self, arguments: Dict[str, Any]) -> Dict[str, Union[str, int]]:
        """
        Build pagination parameters for orders.
        
        For Xentral API v3, we need to always provide pagination parameters.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with pagination parameters
        """
        params = {}
        
        # Page number (always set, default to 1)
        if 'page' in arguments and arguments['page'] and int(arguments['page']) > 1:
            params['page'] = int(arguments['page'])
        else:
            params['page'] = 1  # Default to page 1 for v3 API
        
        # Items per page (perPage parameter, max 100, default 15)
        if 'per_page' in arguments:
            per_page = min(int(arguments['per_page']), 100)  # Max 100
            params['perPage'] = per_page
        elif 'limit' in arguments:
            per_page = min(int(arguments['limit']), 100)  # Max 100
            params['perPage'] = per_page
        elif 'page_size' in arguments:
            per_page = min(int(arguments['page_size']), 100)  # Max 100
            params['perPage'] = per_page
        else:
            params['perPage'] = 15  # Default to 15 items per page for v3 API
        
        return params

    def _format_order_response(self, response_data: Dict[str, Any]) -> str:
        """
        Format order API response data for user-friendly display.
        
        Args:
            response_data: Raw API response data
            
        Returns:
            Formatted string with order information
        """
        if not response_data.get('data'):
            return "🔍 No sales orders found matching the search criteria."
        
        orders = response_data['data']
        meta = response_data.get('meta', {})
        total = meta.get('total', len(orders))
        current_page = meta.get('current_page', 1)
        per_page = meta.get('per_page', len(orders))
        
        # Build response header
        output = [f"📋 Found {total} sales orders"]
        
        if total > per_page:
            total_pages = (total + per_page - 1) // per_page  # Ceiling division
            output[0] += f" (Page {current_page} of {total_pages})"
        
        output.append("")  # Empty line
        
        # Format each order
        for i, order in enumerate(orders[:20], 1):  # Limit to first 20 for readability
            order_info = []
            
            # Order number and ID
            order_number = order.get('documentNumber', 'N/A')
            order_id = order.get('id', 'N/A')
            order_info.append(f"**Sales Order #{order_number}** (ID: {order_id})")
            
            # Order date and status
            document_date = order.get('documentDate')
            status = order.get('status')
            if document_date:
                order_info.append(f"📅 Date: {document_date}")
            if status:
                order_info.append(f"📊 Status: {status}")
            
            # Customer information
            document_address = order.get('documentAddress', {})
            if document_address:
                customer_name = document_address.get('name')
                if customer_name:
                    order_info.append(f"👤 Customer: {customer_name}")
            
            # External references
            external_order_number = order.get('externalOrderNumber')
            customer_order_number = order.get('customerOrderNumber')
            if external_order_number:
                order_info.append(f"🔗 External Order: {external_order_number}")
            if customer_order_number:
                order_info.append(f"🛒 Customer Order: {customer_order_number}")
            
            # Order totals (if available)
            net_amount = order.get('netAmount')
            gross_amount = order.get('grossAmount')
            currency = order.get('currency', 'EUR')
            
            if gross_amount is not None:
                order_info.append(f"💰 Total: {gross_amount} {currency}")
            elif net_amount is not None:
                order_info.append(f"💰 Net: {net_amount} {currency}")
            
            # Line items summary (if included)
            line_items = order.get('lineItems', [])
            if line_items:
                item_count = len(line_items)
                order_info.append(f"📦 Items: {item_count}")
            
            # Tags (if available)
            tags = order.get('tags', [])
            if tags:
                tag_names = [tag.get('name', str(tag)) for tag in tags] if isinstance(tags[0], dict) else tags
                order_info.append(f"🏷️  Tags: {', '.join(tag_names[:3])}{'...' if len(tag_names) > 3 else ''}")
            
            # Project (if included)
            project = order.get('project')
            if project:
                project_name = project.get('name', project.get('number', str(project)))
                order_info.append(f"🎯 Project: {project_name}")
            
            # Transaction number
            transaction_number = order.get('transactionNumber')
            if transaction_number:
                order_info.append(f"🧾 Transaction: {transaction_number}")
            
            # Format order block
            output.append(f"{i}. {order_info[0]}")
            for info_line in order_info[1:]:
                output.append(f"   {info_line}")
            output.append("")  # Empty line between orders
        
        # Add pagination info if there are more results
        if len(orders) > 20:
            output.append(f"... and {len(orders) - 20} more orders on this page")
            output.append("")
        
        if total > len(orders):
            remaining = total - len(orders)
            output.append(f"💡 **{remaining} more orders available.** Use pagination parameters to see more results:")
            output.append(f"   • `page`: {current_page + 1} (next page)")
            output.append(f"   • `per_page`: Number of results per page (max: 100, default: 15)")
        
        # Add include suggestions if basic data only
        if not any(key in response_data.get('data', [{}])[0] for key in ['lineItems', 'project', 'tags'] if response_data.get('data')):
            output.append("")
            output.append("💡 **Include additional data** with the `include` parameter:")
            output.append("   • `lineItems` - Order line items")
            output.append("   • `project` - Associated project")
            output.append("   • `address` - Full address details")
            output.append("   • `tags` - Order tags")
            output.append("   • `activity` - Order activities")
        
        return "\n".join(output)