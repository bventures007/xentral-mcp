"""
Xentral API implementation for search_invoices tool.

This module implements the search_invoices MCP tool which searches for invoices
in Xentral using the /v3/invoices endpoint with comprehensive filtering options.
"""

from typing import Dict, Any, List, Union
from .base import XentralAPIBase, XentralAPIError


class SearchInvoices(XentralAPIBase):
    """Handle search_invoices with Xentral API v3/invoices endpoint."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute search_invoices API call.
        
        Args:
            arguments: MCP tool arguments containing search parameters
            
        Returns:
            Formatted string with invoice search results
        """
        try:
            # Build API URL - v3 API needs /api/ prefix
            url = self.build_api_url('api/v3/invoices')
            
            # Build request parameters
            params = {}
            
            # Add filters
            filter_params = self._build_invoice_filters(arguments)
            params.update(filter_params)
            
            # Add sorting
            sort_params = self._build_invoice_sorting(arguments)
            params.update(sort_params)
            
            # Add includes
            include_params = self._build_invoice_includes(arguments)
            params.update(include_params)
            
            # Add pagination
            pagination_params = self._build_invoice_pagination(arguments)
            params.update(pagination_params)
            
            # Make API request
            response_data = self.make_request('GET', url, params=params)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response_data)
            
            # Format and return response
            return self._format_invoice_response(response_data)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_invoice_filters(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build invoice-specific filters from MCP arguments for Xentral API v3.
        
        The v3 API uses URL-encoded JSON filter parameters.
        Maps MCP parameter names to Xentral API invoice filter keys with appropriate operators.
        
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
        
        # Due date filters
        due_date_filters = [
            ('due_date', 'dueDate'),
            ('due_date_from', 'dueDate'),
            ('due_date_to', 'dueDate'),
            ('due_date_equals', 'dueDate'),
            ('due_date_not_equals', 'dueDate')
        ]
        
        for mcp_param, xentral_key in due_date_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                if mcp_param == 'due_date_from':
                    op = 'greaterThanOrEquals'
                elif mcp_param == 'due_date_to':
                    op = 'lessThanOrEquals'
                elif mcp_param == 'due_date_not_equals':
                    op = 'notEquals'
                elif mcp_param == 'due_date_equals':
                    op = 'equals'
                else:  # due_date
                    op = 'equals'
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Invoice number filters (documentNumber)
        invoice_number_filters = [
            ('invoice_number', 'documentNumber'),
            ('invoice_number_contains', 'documentNumber'),
            ('invoice_number_starts_with', 'documentNumber'),
            ('invoice_number_ends_with', 'documentNumber'),
            ('invoice_number_in', 'documentNumber'),
            ('invoice_number_not_in', 'documentNumber')
        ]
        
        for mcp_param, xentral_key in invoice_number_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                if mcp_param == 'invoice_number_contains':
                    op = 'contains'
                elif mcp_param == 'invoice_number_starts_with':
                    op = 'startsWith'
                elif mcp_param == 'invoice_number_ends_with':
                    op = 'endsWith'
                elif mcp_param == 'invoice_number_in':
                    op = 'in'
                elif mcp_param == 'invoice_number_not_in':
                    op = 'notIn'
                else:  # invoice_number
                    op = 'equals'
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Invoice ID filters
        invoice_id_filters = [
            ('invoice_id', 'id'),
            ('invoice_id_in', 'id'),
            ('invoice_id_not_in', 'id')
        ]
        
        for mcp_param, xentral_key in invoice_id_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                if mcp_param == 'invoice_id_in':
                    op = 'in'
                elif mcp_param == 'invoice_id_not_in':
                    op = 'notIn'
                else:  # invoice_id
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
        
        # Invoice status filters
        status_filters = [
            ('status', 'status'),
            ('payment_status', 'paymentStatus'),
            ('dunning_status', 'dunningStatus')
        ]
        
        for mcp_param, xentral_key in status_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                op = 'equals'  # Default operation for status fields
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Other invoice reference filters
        other_filters = [
            ('external_invoice_number', 'externalInvoiceNumber'),
            ('order_reference', 'orderReference'),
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
                params['filter'] = filter_json
            else:
                # For multiple filters, they need to be combined
                filter_json = json.dumps(filters[0])
                params['filter'] = filter_json
        
        return params

    def _build_invoice_sorting(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build sorting parameters for invoices.
        
        Available sort options: id, -id, documentNumber, -documentNumber,
        documentDate, -documentDate, dueDate, -dueDate, status, -status,
        paymentStatus, -paymentStatus, createdAt, -createdAt, updatedAt, -updatedAt
        
        Default: Sort by newest invoices first (-id) when no sorting is specified.
        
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
                'documentDate', '-documentDate', 'dueDate', '-dueDate',
                'status', '-status', 'paymentStatus', '-paymentStatus',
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
        
        # Default sorting: Show newest invoices first when no sorting is specified
        else:
            params['sort'] = '-id'  # Sort by ID descending (newest first)
        
        return params

    def _build_invoice_includes(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build include parameters for additional data.
        
        Available includes: lineItems, project, address, lineItems.product, 
        tags, activity, lineItems.customFields, trafficLights, payments
        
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
                'tags', 'activity', 'lineItems.customFields', 'trafficLights', 'payments'
            ]
            
            valid_include_values = [i for i in include_values if i in valid_includes]
            
            if valid_include_values:
                # Convert to comma-separated string for API
                params['include'] = ','.join(valid_include_values)
        
        return params

    def _build_invoice_pagination(self, arguments: Dict[str, Any]) -> Dict[str, Union[str, int]]:
        """
        Build pagination parameters for invoices.
        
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

    def _format_invoice_response(self, response_data: Dict[str, Any]) -> str:
        """
        Format invoice API response data for user-friendly display.
        
        Args:
            response_data: Raw API response data
            
        Returns:
            Formatted string with invoice information
        """
        if not response_data.get('data'):
            return "🔍 No invoices found matching the search criteria."
        
        invoices = response_data['data']
        meta = response_data.get('meta', {})
        total = meta.get('total', len(invoices))
        current_page = meta.get('current_page', 1)
        per_page = meta.get('per_page', len(invoices))
        
        # Build response header
        output = [f"📋 Found {total} invoices"]
        
        if total > per_page:
            total_pages = (total + per_page - 1) // per_page  # Ceiling division
            output[0] += f" (Page {current_page} of {total_pages})"
        
        output.append("")  # Empty line
        
        # Format each invoice
        for i, invoice in enumerate(invoices[:20], 1):  # Limit to first 20 for readability
            invoice_info = []
            
            # Invoice number and ID
            invoice_number = invoice.get('documentNumber', 'N/A')
            invoice_id = invoice.get('id', 'N/A')
            invoice_info.append(f"**Invoice #{invoice_number}** (ID: {invoice_id})")
            
            # Invoice date and status
            document_date = invoice.get('documentDate')
            due_date = invoice.get('dueDate')
            status = invoice.get('status')
            payment_status = invoice.get('paymentStatus')
            
            if document_date:
                invoice_info.append(f"📅 Date: {document_date}")
            if due_date:
                invoice_info.append(f"⏰ Due: {due_date}")
            if status:
                invoice_info.append(f"📊 Status: {status}")
            if payment_status:
                invoice_info.append(f"💳 Payment: {payment_status}")
            
            # Customer information
            document_address = invoice.get('documentAddress', {})
            if document_address:
                customer_name = document_address.get('name')
                if customer_name:
                    invoice_info.append(f"👤 Customer: {customer_name}")
            
            # External references
            external_invoice_number = invoice.get('externalInvoiceNumber')
            order_reference = invoice.get('orderReference')
            if external_invoice_number:
                invoice_info.append(f"🔗 External Invoice: {external_invoice_number}")
            if order_reference:
                invoice_info.append(f"📄 Order Reference: {order_reference}")
            
            # Invoice totals (if available)
            net_amount = invoice.get('netAmount')
            gross_amount = invoice.get('grossAmount')
            outstanding_amount = invoice.get('outstandingAmount')
            currency = invoice.get('currency', 'EUR')
            
            if gross_amount is not None:
                invoice_info.append(f"💰 Total: {gross_amount} {currency}")
            elif net_amount is not None:
                invoice_info.append(f"💰 Net: {net_amount} {currency}")
            
            if outstanding_amount is not None and outstanding_amount > 0:
                invoice_info.append(f"⚠️  Outstanding: {outstanding_amount} {currency}")
            
            # Line items summary (if included)
            line_items = invoice.get('lineItems', [])
            if line_items:
                item_count = len(line_items)
                invoice_info.append(f"📦 Items: {item_count}")
            
            # Payment information (if included)
            payments = invoice.get('payments', [])
            if payments:
                payment_count = len(payments)
                invoice_info.append(f"💸 Payments: {payment_count}")
            
            # Tags (if available)
            tags = invoice.get('tags', [])
            if tags:
                tag_names = [tag.get('name', str(tag)) for tag in tags] if isinstance(tags[0], dict) else tags
                invoice_info.append(f"🏷️  Tags: {', '.join(tag_names[:3])}{'...' if len(tag_names) > 3 else ''}")
            
            # Project (if included)
            project = invoice.get('project')
            if project:
                project_name = project.get('name', project.get('number', str(project)))
                invoice_info.append(f"🎯 Project: {project_name}")
            
            # Transaction number
            transaction_number = invoice.get('transactionNumber')
            if transaction_number:
                invoice_info.append(f"🧾 Transaction: {transaction_number}")
            
            # Format invoice block
            output.append(f"{i}. {invoice_info[0]}")
            for info_line in invoice_info[1:]:
                output.append(f"   {info_line}")
            output.append("")  # Empty line between invoices
        
        # Add pagination info if there are more results
        if len(invoices) > 20:
            output.append(f"... and {len(invoices) - 20} more invoices on this page")
            output.append("")
        
        if total > len(invoices):
            remaining = total - len(invoices)
            output.append(f"💡 **{remaining} more invoices available.** Use pagination parameters to see more results:")
            output.append(f"   • `page`: {current_page + 1} (next page)")
            output.append(f"   • `per_page`: Number of results per page (max: 100, default: 15)")
        
        # Add include suggestions if basic data only
        if not any(key in response_data.get('data', [{}])[0] for key in ['lineItems', 'project', 'tags', 'payments'] if response_data.get('data')):
            output.append("")
            output.append("💡 **Include additional data** with the `include` parameter:")
            output.append("   • `lineItems` - Invoice line items")
            output.append("   • `project` - Associated project")
            output.append("   • `address` - Full address details")
            output.append("   • `tags` - Invoice tags")
            output.append("   • `payments` - Payment information")
            output.append("   • `activity` - Invoice activities")
        
        return "\n".join(output)