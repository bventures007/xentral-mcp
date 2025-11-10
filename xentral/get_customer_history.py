"""
Xentral API implementation for get_customer_history tool.

This module implements the get_customer_history MCP tool which retrieves complete
customer history with all orders and detailed purchase information using the
/api/v3/salesOrders endpoint.
"""

import json
from typing import Dict, Any, List
from .base import XentralAPIBase, XentralAPIError


class GetCustomerHistory(XentralAPIBase):
    """Handle get_customer_history with Xentral API v3/salesOrders endpoint."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute get_customer_history API call.
        
        Args:
            arguments: MCP tool arguments containing customer identification and filters
            
        Returns:
            Formatted string with complete customer order history
        """
        try:
            # Build API URL - v3 API needs /api/ prefix
            url = self.build_api_url('api/v3/salesOrders')
            
            # Build request parameters
            params = {}
            
            # Build filter for customer identification
            customer_filter = self._build_customer_filter(arguments)
            if not customer_filter:
                customer_id = arguments.get('customer_id', 'N/A')
                customer_number = arguments.get('customer_number', 'N/A')
                if not arguments.get('customer_id') and not arguments.get('customer_number'):
                    return "❌ Error: Please provide either customer_id or customer_number"
                else:
                    return f"❌ Error: Customer not found with ID: {customer_id}, Number: {customer_number}. Please verify the customer exists."
            
            params['filter'] = customer_filter
            
            # Add all available includes for complete history overview
            params['include'] = 'lineItems,project,address,lineItems.product,tags,activity,lineItems.customFields'
            
            # Add date range filter if provided
            date_filter = self._build_date_filter(arguments)
            if date_filter:
                # Combine customer filter with date filter
                combined_filter = self._combine_filters(customer_filter, date_filter)
                params['filter'] = combined_filter
            
            # Add limit if provided
            if 'limit' in arguments and arguments['limit']:
                params['perPage'] = min(int(arguments['limit']), 100)  # Cap at 100
            else:
                params['perPage'] = 50  # Default reasonable limit
            
            # Default sorting: newest orders first (use same format as search_orders)
            params['sort'] = '-documentDate'  # Sort by documentDate descending (newest first)
            
            # Make API request
            response_data = self.make_request('GET', url, params=params)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response_data)
            
            # Format and return response
            return self._format_customer_history(response_data, arguments)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_customer_filter(self, arguments: Dict[str, Any]) -> str:
        """
        Build customer filter for order lookup.
        
        Note: documentAddress.customerNumber and documentAddress.customerId are not allowed
        as filters in the v3/salesOrders API. We need to get the customer name first.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            JSON filter string for V3 API based on customer name
        """
        # Get customer name via customer lookup first
        customer_name = self._get_customer_name(arguments)
        if customer_name:
            filter_obj = {
                "key": "documentAddress.name",
                "op": "equals",
                "value": customer_name
            }
            return json.dumps(filter_obj)
        
        return ""
    
    def _get_customer_name(self, arguments: Dict[str, Any]) -> str:
        """
        Get customer name by looking up customer via v2 customers API.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Customer name if found, empty string otherwise
        """
        try:
            # Build customer lookup URL
            url = self.build_api_url('api/v2/customers')
            params = {}
            
            # Build customer filter
            if 'customer_id' in arguments and arguments['customer_id']:
                params['filter[0][key]'] = 'id'
                params['filter[0][op]'] = 'equals'
                params['filter[0][value]'] = str(arguments['customer_id'])
            elif 'customer_number' in arguments and arguments['customer_number']:
                params['filter[0][key]'] = 'number'
                params['filter[0][op]'] = 'equals'
                params['filter[0][value]'] = str(arguments['customer_number'])
            else:
                return ""
            
            # Make API request to get customer
            response_data = self.make_request('GET', url, params=params)
            
            if response_data.get('data') and len(response_data['data']) > 0:
                customer = response_data['data'][0]
                return customer.get('name', '')
            
        except Exception as e:
            # If customer lookup fails, we can't proceed
            pass
        
        return ""

    def _build_date_filter(self, arguments: Dict[str, Any]) -> str:
        """
        Build date range filter if provided.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            JSON filter string for date range or empty string
        """
        if 'date_range' in arguments and arguments['date_range']:
            date_range = arguments['date_range']
            
            # Handle different date range formats
            if isinstance(date_range, str):
                if ',' in date_range:
                    # Format: "2023-01-01,2023-12-31"
                    start_date, end_date = date_range.split(',', 1)
                    start_date = start_date.strip()
                    end_date = end_date.strip()
                    
                    # Create combined filter for date range
                    return json.dumps({
                        "key": "documentDate",
                        "op": "between",
                        "value": f"{start_date},{end_date}"
                    })
                else:
                    # Single date - orders from this date onwards
                    return json.dumps({
                        "key": "documentDate",
                        "op": "greaterThanOrEquals",
                        "value": date_range.strip()
                    })
        
        return ""

    def _combine_filters(self, customer_filter: str, date_filter: str) -> str:
        """
        Combine customer and date filters using AND logic.
        
        Args:
            customer_filter: JSON string for customer filter
            date_filter: JSON string for date filter
            
        Returns:
            Combined JSON filter string
        """
        import json
        
        customer_obj = json.loads(customer_filter)
        date_obj = json.loads(date_filter)
        
        # Create combined AND filter
        combined_filter = {
            "logicalOperator": "and",
            "filters": [customer_obj, date_obj]
        }
        
        return json.dumps(combined_filter)

    def _format_customer_history(self, response_data: Dict[str, Any], arguments: Dict[str, Any]) -> str:
        """
        Format customer history API response data for detailed display.
        
        Args:
            response_data: Raw API response data
            arguments: Original arguments for context
            
        Returns:
            Formatted string with complete customer history
        """
        if not response_data.get('data'):
            customer_id = arguments.get('customer_id', 'N/A')
            customer_number = arguments.get('customer_number', 'N/A')
            return f"🔍 No order history found for customer ID: {customer_id}, Number: {customer_number}"
        
        orders = response_data['data']
        if not orders:
            return "🔍 No orders found for this customer."
        
        output = []
        
        # Customer History Header
        first_order = orders[0]
        customer_info = first_order.get('documentAddress', {})
        customer_name = customer_info.get('name', 'Unknown Customer')
        customer_id = arguments.get('customer_id', customer_info.get('customerId', 'N/A'))
        customer_number = arguments.get('customer_number', customer_info.get('customerNumber', 'N/A'))
        
        total_orders = len(orders)
        
        # Calculate totals
        total_revenue = 0
        currency = "EUR"
        for order in orders:
            totals = order.get('totals', {})
            gross_total = totals.get('gross', {})
            if gross_total.get('amount'):
                try:
                    total_revenue += float(gross_total['amount'])
                    if not currency and gross_total.get('currency'):
                        currency = gross_total['currency']
                except (ValueError, TypeError):
                    pass
        
        output.append(f"👤 **Customer History: {customer_name}**")
        output.append("=" * 60)
        output.append("")
        output.append(f"**Customer ID:** {customer_id}")
        output.append(f"**Customer Number:** {customer_number}")
        output.append(f"**Total Orders:** {total_orders}")
        if total_revenue > 0:
            output.append(f"**Total Revenue:** {total_revenue:.2f} {currency}")
        output.append("")
        
        # Contact Information from first order
        if customer_info:
            email = customer_info.get('email', '')
            phone = customer_info.get('phone', '')
            city = customer_info.get('city', '')
            country = customer_info.get('country', '')
            
            contact_info = []
            if email:
                contact_info.append(f"📧 {email}")
            if phone:
                contact_info.append(f"📞 {phone}")
            if city:
                contact_info.append(f"🏙️ {city}")
            if country:
                contact_info.append(f"🌍 {country}")
            
            if contact_info:
                output.append("**Contact:** " + " | ".join(contact_info))
                output.append("")
        
        # Filter information
        history_type = arguments.get('history_type', 'all')
        date_range = arguments.get('date_range', '')
        limit = arguments.get('limit', '')
        
        filter_info = []
        if history_type and history_type != 'all':
            filter_info.append(f"Type: {history_type}")
        if date_range:
            filter_info.append(f"Period: {date_range}")
        if limit:
            filter_info.append(f"Limit: {limit}")
        
        if filter_info:
            output.append("**Filters:** " + " | ".join(filter_info))
            output.append("")
        
        # Order History
        output.append("## 📋 Order History")
        output.append("")
        
        for i, order in enumerate(orders, 1):
            order_number = order.get('documentNumber', 'N/A')
            order_id = order.get('id', 'N/A')
            order_date = order.get('documentDate', 'N/A')
            status = order.get('status', 'N/A')
            
            # Order totals
            totals = order.get('totals', {})
            gross_total = totals.get('gross', {})
            gross_amount = gross_total.get('amount', 'N/A')
            order_currency = gross_total.get('currency', currency)
            
            output.append(f"### {i}. Order #{order_number} (ID: {order_id})")
            output.append(f"**Date:** {order_date} | **Status:** {status}")
            if gross_amount != 'N/A':
                output.append(f"**Total:** {gross_amount} {order_currency}")
            
            # Project information
            project = order.get('project')
            if project:
                project_name = project.get('name', 'N/A')
                output.append(f"**Project:** {project_name}")
            
            # External references
            external_order = order.get('externalOrderNumber', '')
            customer_order = order.get('customerOrderNumber', '')
            if external_order:
                output.append(f"**External Order:** {external_order}")
            if customer_order:
                output.append(f"**Customer Order:** {customer_order}")
            
            # Line Items (Products purchased)
            line_items = order.get('lineItems', [])
            if line_items:
                output.append(f"**Items ({len(line_items)}):**")
                
                # Group similar items
                item_summary = {}
                for item in line_items:
                    product = item.get('product', {})
                    product_name = product.get('name', item.get('name', 'N/A'))
                    product_number = product.get('number', item.get('number', ''))
                    quantity = item.get('quantity', 0)
                    
                    key = f"{product_name}|{product_number}"
                    if key in item_summary:
                        item_summary[key]['quantity'] += quantity
                    else:
                        item_summary[key] = {
                            'name': product_name,
                            'number': product_number,
                            'quantity': quantity
                        }
                
                # Display items (limit to first 5 per order)
                for j, (key, item_info) in enumerate(item_summary.items()):
                    if j >= 5:  # Limit items shown per order
                        remaining = len(item_summary) - 5
                        output.append(f"   ... and {remaining} more items")
                        break
                    
                    name = item_info['name']
                    number = item_info['number']
                    qty = item_info['quantity']
                    
                    item_line = f"   • {name}"
                    if number:
                        item_line += f" (#{number})"
                    if qty > 0:
                        item_line += f" - Qty: {qty}"
                    output.append(item_line)
            
            # Tags
            tags = order.get('tags', [])
            if tags:
                tag_names = []
                for tag in tags[:3]:  # Show first 3 tags
                    if isinstance(tag, dict):
                        tag_names.append(tag.get('name', str(tag)))
                    else:
                        tag_names.append(str(tag))
                if tag_names:
                    output.append(f"**Tags:** {', '.join(tag_names)}")
            
            output.append("")
        
        # Summary Statistics
        if len(orders) > 1:
            output.append("## 📊 Summary Statistics")
            
            # Order status breakdown
            status_count = {}
            for order in orders:
                status = order.get('status', 'Unknown')
                status_count[status] = status_count.get(status, 0) + 1
            
            output.append("**Order Status Breakdown:**")
            for status, count in status_count.items():
                output.append(f"• {status}: {count} orders")
            
            # Date range
            dates = [order.get('documentDate', '') for order in orders if order.get('documentDate')]
            if dates and len(dates) > 1:
                dates.sort()
                output.append(f"**Order Period:** {dates[0]} to {dates[-1]}")
            
            # Average order value
            if total_revenue > 0:
                avg_order_value = total_revenue / len(orders)
                output.append(f"**Average Order Value:** {avg_order_value:.2f} {currency}")
            
            output.append("")
        
        # Additional Information
        output.append("## 💡 Additional Information")
        output.append("• Use `get_order_overview` for detailed single order analysis")
        output.append("• Use `track_order_progress` for delivery tracking")
        output.append("• Add `--raw` flag to see raw API response for debugging")
        
        return "\n".join(output)