"""
Xentral API implementation for create_sales_order tool.

This module implements the create_sales_order MCP tool which creates new sales orders
in Xentral using the /api/v3/salesOrders endpoint with POST method.
"""

from typing import Dict, Any
from datetime import datetime
from .base import XentralAPIBase, XentralAPIError


class CreateSalesOrder(XentralAPIBase):
    """Handle create_sales_order with Xentral API v3/salesOrders endpoint."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute create_sales_order API call.
        
        Args:
            arguments: MCP tool arguments containing sales order data
            
        Returns:
            Formatted string with sales order creation result
        """
        try:
            # Build API URL
            url = self.build_api_url('api/v3/salesOrders')
            
            # Build sales order data from arguments
            order_data = self._build_sales_order_data(arguments)
            
            # Validate required fields
            self._validate_required_fields(order_data, arguments)
            
            # Make API request
            response_data = self.make_request('POST', url, data=order_data)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response_data)
            
            # Format and return response
            return self._format_sales_order_creation_response(response_data, order_data)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_sales_order_data(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build sales order data payload from MCP arguments.
        
        Maps MCP parameter names to Xentral API sales order data keys.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with sales order data for Xentral API
        """
        data = {}
        
        # Required fields
        # Address (customer)
        if 'customer_id' in arguments and arguments['customer_id']:
            data['address'] = {'id': int(arguments['customer_id'])}
        
        # Project
        if 'project_id' in arguments and arguments['project_id']:
            data['project'] = {'id': int(arguments['project_id'])}
        
        # Document date
        if 'document_date' in arguments and arguments['document_date']:
            data['documentDate'] = str(arguments['document_date'])
        else:
            # Default to today
            data['documentDate'] = datetime.now().strftime('%Y-%m-%d')
        
        # Optional fields
        if 'language' in arguments and arguments['language']:
            data['language'] = str(arguments['language'])
        
        if 'currency' in arguments and arguments['currency']:
            data['currency'] = str(arguments['currency'])
        
        if 'internal_designation' in arguments and arguments['internal_designation']:
            data['internalDesignation'] = str(arguments['internal_designation'])
        
        if 'customer_order_number' in arguments and arguments['customer_order_number']:
            data['customerOrderNumber'] = str(arguments['customer_order_number'])
        
        if 'external_order_number' in arguments and arguments['external_order_number']:
            data['externalOrderNumber'] = str(arguments['external_order_number'])
        
        # Tags
        if 'tags' in arguments and arguments['tags']:
            tags = arguments['tags']
            if isinstance(tags, str):
                tags = [tag.strip() for tag in tags.split(',')]
            data['tags'] = tags
        
        # Line items
        line_items = []
        if 'line_items' in arguments and arguments['line_items']:
            for item in arguments['line_items']:
                line_item = {}
                if 'product_id' in item and item['product_id']:
                    line_item['product'] = {'id': int(item['product_id'])}
                if 'quantity' in item and item['quantity']:
                    line_item['quantity'] = int(item['quantity'])
                if 'name' in item and item['name']:
                    line_item['name'] = str(item['name'])
                if 'number' in item and item['number']:
                    line_item['number'] = str(item['number'])
                if 'description' in item and item['description']:
                    line_item['description'] = str(item['description'])
                if 'delivery_date' in item and item['delivery_date']:
                    line_item['deliveryDate'] = str(item['delivery_date'])
                
                if line_item:  # Only add if we have at least some data
                    line_items.append(line_item)
        
        # Add at least one line item if none provided but we have basic product info
        if not line_items and 'product_id' in arguments and arguments['product_id']:
            line_item = {
                'product': {'id': int(arguments['product_id'])},
                'quantity': int(arguments.get('quantity', 1))
            }
            if 'product_name' in arguments and arguments['product_name']:
                line_item['name'] = str(arguments['product_name'])
            if 'product_number' in arguments and arguments['product_number']:
                line_item['number'] = str(arguments['product_number'])
            line_items.append(line_item)
        
        if line_items:
            data['lineItems'] = line_items
        
        # Document address (optional override)
        if 'document_address_name' in arguments and arguments['document_address_name']:
            doc_address = {'name': str(arguments['document_address_name'])}
            if 'document_address_email' in arguments and arguments['document_address_email']:
                doc_address['email'] = str(arguments['document_address_email'])
            if 'document_address_street' in arguments and arguments['document_address_street']:
                doc_address['street'] = str(arguments['document_address_street'])
            if 'document_address_city' in arguments and arguments['document_address_city']:
                doc_address['city'] = str(arguments['document_address_city'])
            if 'document_address_zip' in arguments and arguments['document_address_zip']:
                doc_address['zipCode'] = str(arguments['document_address_zip'])
            if 'document_address_country' in arguments and arguments['document_address_country']:
                doc_address['country'] = str(arguments['document_address_country'])
            
            data['documentAddress'] = doc_address
        
        # Tax settings
        if 'tax_taxation' in arguments and arguments['tax_taxation']:
            data['tax'] = {'taxation': str(arguments['tax_taxation'])}
        
        return data

    def _validate_required_fields(self, order_data: Dict[str, Any], arguments: Dict[str, Any]) -> None:
        """
        Validate that required fields are provided.
        
        Args:
            order_data: Built sales order data
            arguments: Original MCP arguments
            
        Raises:
            XentralAPIError: If required fields are missing
        """
        # Address (customer) is required
        if not order_data.get('address') or not order_data.get('address', {}).get('id'):
            raise XentralAPIError(
                "customer_id is required to create a sales order"
            )
        
        # Project is required
        if not order_data.get('project') or not order_data.get('project', {}).get('id'):
            # Set default project to 1 if not specified
            order_data['project'] = {'id': 1}
        
        # Document date is required (but we set a default)
        if not order_data.get('documentDate'):
            order_data['documentDate'] = datetime.now().strftime('%Y-%m-%d')
        
        # Line items are required
        if not order_data.get('lineItems') or len(order_data['lineItems']) == 0:
            raise XentralAPIError(
                "At least one line item is required (product_id and quantity, or line_items array)"
            )

    def _format_sales_order_creation_response(self, response_data: Dict[str, Any], sent_data: Dict[str, Any]) -> str:
        """
        Format sales order creation API response data for user-friendly display.
        
        Args:
            response_data: Raw API response data
            sent_data: Data that was sent to API
            
        Returns:
            Formatted string with sales order creation confirmation
        """
        if not response_data:
            return "❌ Sales order creation failed - no response data received."
        
        # Handle different response formats
        if response_data.get('status') == 'created':
            # New format from base.py for 201 responses
            order = response_data.get('data', {})
            order_id = order.get('id')
            location = response_data.get('location', '')
        else:
            # Standard format
            order = response_data.get('data', response_data)
            order_id = order.get('id')
            location = ''
        
        order_number = order.get('documentNumber') or order.get('number')
        
        if not order_id and not location:
            return "❌ Sales order creation failed - no order ID in response."
        
        # Extract order ID from location if available
        if not order_id and location:
            try:
                order_id = location.split('/')[-1]
            except:
                pass
        
        # Build success response
        output = []
        output.append("✅ **Sales Order successfully created!**")
        output.append("")
        
        # Order basic info
        if order_number:
            output.append(f"**Sales Order #{order_number}**")
        else:
            output.append(f"**Sales Order Created**")
        
        if order_id:
            output.append(f"Order ID: {order_id}")
        
        # Document date
        document_date = order.get('documentDate') or sent_data.get('documentDate')
        if document_date:
            output.append(f"📅 Date: {document_date}")
        
        output.append("")
        
        # Customer info
        address = sent_data.get('address', {})
        if address.get('id'):
            output.append(f"👤 Customer ID: {address['id']}")
        
        # Document address if provided
        doc_address = sent_data.get('documentAddress')
        if doc_address and doc_address.get('name'):
            output.append(f"📧 Billing: {doc_address['name']}")
            if doc_address.get('email'):
                output.append(f"   Email: {doc_address['email']}")
        
        # Project info
        project = sent_data.get('project', {})
        if project.get('id'):
            output.append(f"🎯 Project ID: {project['id']}")
        
        # Line items summary
        line_items = sent_data.get('lineItems', [])
        if line_items:
            output.append(f"📦 Line Items: {len(line_items)}")
            for i, item in enumerate(line_items[:3], 1):  # Show first 3 items
                product = item.get('product', {})
                quantity = item.get('quantity', 1)
                name = item.get('name', f"Product {product.get('id', 'N/A')}")
                output.append(f"   {i}. {name} (Qty: {quantity})")
            
            if len(line_items) > 3:
                output.append(f"   ... and {len(line_items) - 3} more items")
        
        # Order references
        customer_order_number = sent_data.get('customerOrderNumber')
        external_order_number = sent_data.get('externalOrderNumber')
        internal_designation = sent_data.get('internalDesignation')
        
        if customer_order_number:
            output.append(f"🛒 Customer Order: {customer_order_number}")
        if external_order_number:
            output.append(f"🔗 External Order: {external_order_number}")
        if internal_designation:
            output.append(f"📋 Internal: {internal_designation}")
        
        # Tags
        tags = sent_data.get('tags', [])
        if tags:
            output.append(f"🏷️  Tags: {', '.join(tags)}")
        
        # Currency and tax
        currency = sent_data.get('currency', 'EUR')
        tax = sent_data.get('tax', {})
        output.append(f"💰 Currency: {currency}")
        if tax.get('taxation'):
            output.append(f"🧾 Tax: {tax['taxation']}")
        
        # API links if available
        if location:
            output.append("")
            output.append(f"🔗 API Link: {location}")
        
        output.append("")
        output.append("💡 **Next steps:**")
        output.append("   • Use `search_sales_orders` with order_id to view full details")
        output.append("   • Order can now be processed, invoiced, and shipped")
        
        return "\n".join(output)