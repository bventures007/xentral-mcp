"""
Xentral API implementation for search_customers tool.

This module implements the search_customers MCP tool which searches for customers
in Xentral using the /api/v2/customers endpoint with flexible filtering options.
"""

from typing import Dict, Any
from .base import XentralAPIBase, XentralAPIError


class SearchCustomers(XentralAPIBase):
    """Handle search_customers with Xentral API v2/customers endpoint."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute search_customers API call.
        
        Args:
            arguments: MCP tool arguments containing search parameters
            
        Returns:
            Formatted string with customer search results
        """
        try:
            # Build API URL
            url = self.build_api_url('api/v2/customers')
            
            # Build request parameters
            params = {}
            
            # Add filters
            filter_params = self._build_customer_filters(arguments)
            params.update(filter_params)
            
            # Add pagination - DISABLED: Xentral APIs don't handle pagination consistently
            # pagination_params = self.build_pagination(arguments)
            # params.update(pagination_params)
            
            # Add sorting (with default: newest customers first if no sorting specified)
            sorting_params = self.build_sorting(arguments)
            if sorting_params:
                params.update(sorting_params)
            else:
                # Default sorting: newest customers first when no sorting is specified
                # Use v2 API array format: order[0][field]=id&order[0][dir]=desc
                params['order[0][field]'] = 'id'
                params['order[0][dir]'] = 'desc'
            
            # Make API request
            response_data = self.make_request('GET', url, params=params)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response_data)
            
            # Format and return response
            return self._format_customer_response(response_data)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_customer_filters(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build customer-specific filters from MCP arguments.
        
        Maps MCP parameter names to Xentral API customer filter keys.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with filter parameters for Xentral API
        """
        # Mapping from MCP parameter names to Xentral API filter keys
        param_mapping = {
            'customer_id': 'id',
            'customer_number': 'number',
            'name': 'name',
            'firstname': 'firstname',
            'lastname': 'lastname',
            'email': 'email',
            'phone': 'phone',
            'city': 'city',
            'zip': 'zip',
            'street': 'street',
            'customer_type': 'customerType',
            'account_manager': 'accountManager',
            'is_lead': 'isLead',
            'state': 'state',
            'website': 'website',
            'fax': 'fax',
            'title': 'title',
            'salutation': 'salutation',
            'department': 'department',
            'project_id': 'projectId'
        }
        
        params = {}
        filter_index = 0
        
        for mcp_param, xentral_key in param_mapping.items():
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                # Determine operation based on parameter and value
                op = self._determine_filter_operation(mcp_param, value)
                
                params[f'filter[{filter_index}][key]'] = xentral_key
                params[f'filter[{filter_index}][op]'] = op
                params[f'filter[{filter_index}][value]'] = str(value)
                filter_index += 1
        
        
        return params

    def _determine_filter_operation(self, param_name: str, value: Any) -> str:
        """
        Determine the appropriate filter operation based on parameter name and value.
        
        Args:
            param_name: MCP parameter name
            value: Parameter value
            
        Returns:
            Xentral API filter operation ('equals', 'like', 'in', etc.)
        """
        # Convert value to string for analysis
        str_value = str(value)
        
        # If value contains wildcards, use 'like' operation
        if '*' in str_value or '%' in str_value:
            return 'like'
        
        # If value is a comma-separated list, use 'in' operation
        if ',' in str_value and param_name not in ['name', 'street']:  # Exclude fields that might legitimately contain commas
            return 'in'
        
        # For boolean-like values
        if param_name == 'is_lead' or str_value.lower() in ['true', 'false', '1', '0']:
            return 'equals'
        
        # For ID fields, use exact match
        if param_name.endswith('_id') or param_name.endswith('_number'):
            return 'equals'
        
        # For text fields that might benefit from partial matching
        if param_name in ['name', 'firstname', 'lastname', 'email']:
            # If no wildcards are explicitly provided, still use equals for exact matching
            return 'equals'
        
        # Default to equals
        return 'equals'

    def _format_customer_response(self, response_data: Dict[str, Any]) -> str:
        """
        Format customer API response data for user-friendly display.
        
        Args:
            response_data: Raw API response data
            
        Returns:
            Formatted string with customer information
        """
        if not response_data.get('data'):
            return "🔍 No customers found matching the search criteria."
        
        customers = response_data['data']
        meta = response_data.get('meta', {})
        total = meta.get('total', len(customers))
        current_page = meta.get('current_page', 1)
        per_page = meta.get('per_page', len(customers))
        
        # Build response header
        output = [f"🔍 Found {total} customers"]
        
        if total > per_page:
            total_pages = (total + per_page - 1) // per_page  # Ceiling division
            output[0] += f" (Page {current_page} of {total_pages})"
        
        output.append("")  # Empty line
        
        # Format each customer
        for i, customer in enumerate(customers[:20], 1):  # Limit to first 20 for readability
            customer_info = []
            
            # Customer name and number
            name = customer.get('name', 'N/A')
            number = customer.get('number', 'N/A')
            customer_info.append(f"**{name}** (#{number})")
            
            # Contact information
            email = customer.get('email')
            phone = customer.get('phone')
            if email:
                customer_info.append(f"📧 {email}")
            if phone:
                customer_info.append(f"📞 {phone}")
            
            # Address information
            address_parts = []
            if customer.get('street'):
                address_parts.append(customer['street'])
            if customer.get('zip') or customer.get('city'):
                city_part = f"{customer.get('zip', '')} {customer.get('city', '')}".strip()
                if city_part:
                    address_parts.append(city_part)
            
            if address_parts:
                customer_info.append(f"🏢 {', '.join(address_parts)}")
            
            # Customer type and status
            customer_type = customer.get('customerType')
            if customer_type:
                customer_info.append(f"👤 Type: {customer_type}")
            
            # Sales manager
            sales_manager = customer.get('salesManager')
            if sales_manager:
                customer_info.append(f"👨‍💼 Sales Manager: {sales_manager}")
            
            # Format customer block
            output.append(f"{i}. {customer_info[0]}")
            for info_line in customer_info[1:]:
                output.append(f"   {info_line}")
            output.append("")  # Empty line between customers
        
        # Add pagination info if there are more results
        if len(customers) > 20:
            output.append(f"... and {len(customers) - 20} more customers on this page")
            output.append("")
        
        if total > len(customers):
            remaining = total - len(customers)
            output.append(f"💡 **{remaining} more customers available.** Use pagination parameters to see more results:")
            output.append(f"   • `page`: {current_page + 1} (next page)")
            output.append(f"   • `limit`: Number of results per page (default: {per_page})")
        
        return "\n".join(output)