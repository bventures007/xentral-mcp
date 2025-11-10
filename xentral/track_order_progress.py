"""
Xentral API implementation for track_order_progress tool.

This module implements the track_order_progress MCP tool which tracks detailed
progress of order processing by fetching delivery information from Xentral.
"""

import json
from typing import Dict, Any, List, Optional
from .base import XentralAPIBase, XentralAPIError


class TrackOrderProgress(XentralAPIBase):
    """Handle track_order_progress with Xentral API v3/salesOrders and v1/deliveries endpoints."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute track_order_progress API call.
        
        Args:
            arguments: MCP tool arguments containing order identification and optional filters
            
        Returns:
            Formatted string with detailed order tracking information
        """
        try:
            # First, determine the order ID
            order_id = self._get_order_id(arguments)
            if not order_id:
                return "❌ Error: Could not find order with the provided criteria"
            
            # Get delivery/tracking information with raw response option
            deliveries_response = self._get_deliveries(order_id, return_raw=self.should_return_raw(arguments))
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(deliveries_response)
            
            # Get order details for context (only needed for formatted output)
            order_info = self._get_order_info(order_id)
            deliveries = deliveries_response.get('data', [])
            
            # Format and return response
            return self._format_tracking_response(order_info, deliveries)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _get_order_id(self, arguments: Dict[str, Any]) -> Optional[int]:
        """
        Get order ID either directly or by searching via v3 API.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Order ID if found, None otherwise
        """
        # If order_id is directly provided, use it
        if 'order_id' in arguments and arguments['order_id']:
            return int(arguments['order_id'])
        
        # Otherwise, search for the order using v3 API
        url = self.build_api_url('api/v3/salesOrders')
        params = {}
        
        # Build filter for order identification
        order_filter = self._build_order_filter(arguments)
        if not order_filter:
            return None
        
        params['filter'] = order_filter
        params['perPage'] = 1
        params['page'] = 1
        
        # Make API request
        response_data = self.make_request('GET', url, params=params)
        
        if response_data.get('data') and len(response_data['data']) > 0:
            return int(response_data['data'][0].get('id'))
        
        return None

    def _build_order_filter(self, arguments: Dict[str, Any]) -> str:
        """
        Build order filter for order lookup.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            JSON filter string for V3 API
        """
        # Priority order for order identification
        filter_options = [
            ('order_number', 'documentNumber'),
            ('external_order_number', 'externalOrderNumber'),
            ('customer_order_number', 'customerOrderNumber')
        ]
        
        for mcp_param, xentral_key in filter_options:
            if mcp_param in arguments and arguments[mcp_param]:
                filter_obj = {
                    "key": xentral_key,
                    "op": "equals",
                    "value": str(arguments[mcp_param])
                }
                return json.dumps(filter_obj)
        
        # If no direct order filter, try customer-based search
        customer_filters = [
            ('customer_id', 'documentAddress.customerId'),
            ('customer_number', 'documentAddress.customerNumber')
        ]
        
        for mcp_param, xentral_key in customer_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                filter_obj = {
                    "key": xentral_key,
                    "op": "equals",
                    "value": str(arguments[mcp_param])
                }
                return json.dumps(filter_obj)
        
        return ""

    def _get_order_info(self, order_id: int) -> Dict[str, Any]:
        """
        Get basic order information for context.
        
        Args:
            order_id: Order ID
            
        Returns:
            Order information dict
        """
        url = self.build_api_url('api/v3/salesOrders')
        params = {
            'filter': json.dumps({"key": "id", "op": "equals", "value": str(order_id)}),
            'include': 'project,address',
            'perPage': 1,
            'page': 1
        }
        
        response_data = self.make_request('GET', url, params=params)
        
        if response_data.get('data') and len(response_data['data']) > 0:
            return response_data['data'][0]
        
        return {}

    def _get_deliveries(self, order_id: int, return_raw: bool = False) -> Dict[str, Any]:
        """
        Get delivery information for the order.
        
        Args:
            order_id: Order ID (salesOrderId for deliveries API)
            return_raw: If True, return complete API response; if False, return only data list
            
        Returns:
            Complete API response dict or list of delivery records
        """
        url = self.build_api_url('api/v1/deliveries')
        params = {
            'filter[0][key]': 'salesOrderId',
            'filter[0][op]': 'equals',
            'filter[0][value]': str(order_id)
        }
        
        response_data = self.make_request('GET', url, params=params)
        
        if return_raw:
            return response_data
        else:
            return {"data": response_data.get('data', [])}

    def _format_tracking_response(self, order_info: Dict[str, Any], deliveries: List[Dict[str, Any]]) -> str:
        """
        Format tracking response with order and delivery information.
        
        Args:
            order_info: Order information from v3 API
            deliveries: Delivery information from v1 API
            
        Returns:
            Formatted tracking information string
        """
        output = []
        
        # Order Header
        if order_info:
            order_number = order_info.get('documentNumber', 'N/A')
            order_id = order_info.get('id', 'N/A')
            status = order_info.get('status', 'N/A')
            
            output.append(f"📦 **Order Tracking: #{order_number}** (ID: {order_id})")
            output.append("=" * 60)
            output.append("")
            
            # Basic Order Status
            output.append("## 📊 Order Status")
            output.append(f"**Current Status:** {status}")
            
            document_date = order_info.get('documentDate', 'N/A')
            if document_date != 'N/A':
                output.append(f"**Order Date:** {document_date}")
            
            # Customer Info
            document_address = order_info.get('documentAddress', {})
            if document_address:
                customer_name = document_address.get('name', 'N/A')
                output.append(f"**Customer:** {customer_name}")
            
            # Project Info
            project = order_info.get('project')
            if project:
                project_name = project.get('name', 'N/A')
                output.append(f"**Project:** {project_name}")
            
            output.append("")
        else:
            output.append("📦 **Order Tracking Information**")
            output.append("=" * 60)
            output.append("")
        
        # Delivery/Shipping Information
        if deliveries:
            output.append(f"## 🚚 Delivery Information ({len(deliveries)} deliveries)")
            output.append("")
            
            for i, delivery in enumerate(deliveries, 1):
                delivery_id = delivery.get('id', 'N/A')
                
                output.append(f"### {i}. Delivery {delivery_id}")
                
                # Tracking information (from nested tracking object)
                tracking = delivery.get('tracking', {})
                tracking_number = tracking.get('number', '')
                tracking_link = tracking.get('link', '')
                carrier = tracking.get('carrier', '')
                
                if tracking_number:
                    output.append(f"**📋 Tracking Number:** {tracking_number}")
                if carrier:
                    output.append(f"**🚛 Carrier:** {carrier}")
                if tracking_link:
                    output.append(f"**🔗 Tracking URL:** {tracking_link}")
                
                # Delivery Note information
                delivery_note = delivery.get('deliveryNote', {})
                if delivery_note and delivery_note.get('id'):
                    delivery_note_id = delivery_note.get('id')
                    output.append(f"**📋 Delivery Note:** {delivery_note_id}")
                
                # Sales Order reference
                sales_order = delivery.get('salesOrder', {})
                if sales_order and sales_order.get('id'):
                    sales_order_id = sales_order.get('id')
                    output.append(f"**📦 Sales Order:** {sales_order_id}")
                
                # Shipping Method
                shipping_method = delivery.get('shippingMethod', {})
                if shipping_method and shipping_method.get('id'):
                    shipping_method_id = shipping_method.get('id')
                    output.append(f"**🚚 Shipping Method:** {shipping_method_id}")
                
                # Dates
                sent_at = delivery.get('sentAt', '')
                sent_at_timestamp = delivery.get('sentAtTimestamp', '')
                
                if sent_at:
                    output.append(f"**📅 Sent Date:** {sent_at}")
                if sent_at_timestamp and sent_at_timestamp != sent_at:
                    output.append(f"**🕐 Sent Timestamp:** {sent_at_timestamp}")
                
                # Label information
                label = delivery.get('label', {})
                if label:
                    file_type = label.get('fileType', '')
                    file_content = label.get('fileContent', '')
                    
                    if file_type:
                        output.append(f"**🏷️ Label Type:** {file_type}")
                    if file_content:
                        # Show just a preview of the content (first 50 characters)
                        content_preview = file_content[:50] + "..." if len(file_content) > 50 else file_content
                        output.append(f"**📄 Label Content:** {content_preview}")
                
                # Additional fields that might be present
                status = delivery.get('status', '')
                if status:
                    output.append(f"**📊 Status:** {status}")
                
                created_at = delivery.get('createdAt', '')
                updated_at = delivery.get('updatedAt', '')
                if created_at:
                    output.append(f"**📅 Created:** {created_at}")
                if updated_at:
                    output.append(f"**📅 Updated:** {updated_at}")
                
                # Weight and dimensions if available
                weight = delivery.get('weight', '')
                dimensions = delivery.get('dimensions', '')
                if weight:
                    output.append(f"**⚖️ Weight:** {weight}")
                if dimensions:
                    output.append(f"**📏 Dimensions:** {dimensions}")
                
                # Any additional notes or comments
                notes = delivery.get('notes', delivery.get('comment', delivery.get('description', '')))
                if notes:
                    output.append(f"**📝 Notes:** {notes}")
                
                # Address information
                shipping_address = delivery.get('shippingAddress', {})
                if shipping_address:
                    name = shipping_address.get('name', '')
                    street = shipping_address.get('street', '')
                    city = shipping_address.get('city', '')
                    zip_code = shipping_address.get('zipCode', '')
                    country = shipping_address.get('country', '')
                    
                    if name or street or city:
                        output.append("**🏠 Shipping Address:**")
                        if name:
                            output.append(f"   {name}")
                        if street:
                            output.append(f"   {street}")
                        if zip_code or city:
                            city_line = f"   {zip_code} {city}".strip()
                            output.append(city_line)
                        if country:
                            output.append(f"   {country}")
                
                # Package information
                packages = delivery.get('packages', [])
                if packages:
                    output.append(f"**📦 Packages:** {len(packages)} package(s)")
                    for j, package in enumerate(packages[:3], 1):  # Show first 3 packages
                        weight = package.get('weight', 'N/A')
                        dimensions = package.get('dimensions', 'N/A')
                        package_tracking = package.get('trackingNumber', '')
                        
                        output.append(f"   Package {j}:")
                        if weight != 'N/A':
                            output.append(f"     Weight: {weight}")
                        if dimensions != 'N/A':
                            output.append(f"     Dimensions: {dimensions}")
                        if package_tracking:
                            output.append(f"     Tracking: {package_tracking}")
                    
                    if len(packages) > 3:
                        output.append(f"   ... and {len(packages) - 3} more packages")
                
                # Delivery items
                delivery_items = delivery.get('items', [])
                if delivery_items:
                    output.append(f"**📋 Items:** {len(delivery_items)} item(s)")
                    for item in delivery_items[:5]:  # Show first 5 items
                        product_name = item.get('productName', item.get('name', 'N/A'))
                        quantity = item.get('quantity', 'N/A')
                        product_number = item.get('productNumber', '')
                        
                        item_line = f"   • {product_name}"
                        if product_number:
                            item_line += f" (#{product_number})"
                        if quantity != 'N/A':
                            item_line += f" - Qty: {quantity}"
                        output.append(item_line)
                    
                    if len(delivery_items) > 5:
                        output.append(f"   ... and {len(delivery_items) - 5} more items")
                
                # Notes or comments
                notes = delivery.get('notes', delivery.get('comment', ''))
                if notes:
                    output.append(f"**📝 Notes:** {notes}")
                
                output.append("")
                
        else:
            output.append("## 🚚 Delivery Information")
            output.append("No delivery records found for this order.")
            output.append("")
            output.append("**Possible reasons:**")
            output.append("• Order has not been shipped yet")
            output.append("• Order is still in processing")
            output.append("• Delivery information is not available in the system")
            output.append("")
        
        # Additional tracking tips
        if deliveries:
            output.append("## 💡 Tracking Tips")
            tracking_numbers = [d.get('tracking', {}).get('number', '') for d in deliveries if d.get('tracking', {}).get('number')]
            
            if tracking_numbers:
                output.append("**Available Tracking Numbers:**")
                for tn in tracking_numbers:
                    output.append(f"• {tn}")
                output.append("")
                output.append("**You can track packages directly with:**")
                output.append("• Carrier's website using tracking numbers")
                output.append("• Tracking URLs provided above")
                output.append("• Customer service with order and tracking numbers")
            else:
                output.append("• Contact customer service with order number for detailed status")
                output.append("• Check back later as tracking information may be updated")
        
        return "\n".join(output)