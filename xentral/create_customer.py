"""
Xentral API implementation for create_customer tool.

This module implements the create_customer MCP tool which creates new customers
in Xentral using the /api/v2/customers endpoint with POST method.
"""

from typing import Dict, Any
from .base import XentralAPIBase, XentralAPIError


class CreateCustomer(XentralAPIBase):
    """Handle create_customer with Xentral API v2/customers endpoint."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute create_customer API call.
        
        Args:
            arguments: MCP tool arguments containing customer data
            
        Returns:
            Formatted string with customer creation result
        """
        try:
            # Build API URL
            url = self.build_api_url('api/v2/customers')
            
            # Build customer data from arguments
            customer_data = self._build_customer_data(arguments)
            
            # Validate required fields
            self._validate_required_fields(customer_data, arguments)
            
            # Make API request
            response_data = self.make_request('POST', url, data=customer_data)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response_data)
            
            # Format and return response
            return self._format_customer_creation_response(response_data, customer_data)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_customer_data(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build customer data payload from MCP arguments.
        
        Maps MCP parameter names to Xentral API customer data keys.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with customer data for Xentral API
        """
        # Mapping from MCP parameter names to Xentral API data keys
        param_mapping = {
            'name': 'name',
            'firstname': 'firstname', 
            'lastname': 'lastname',
            'email': 'email',
            'phone': 'phone',
            'street': 'street',
            'city': 'city',
            'zip': 'zip',
            'country': 'country',
            'customer_type': 'customerType',
            'salutation': 'salutation',
            'title': 'title',
            'department': 'department',
            'website': 'website',
            'fax': 'fax',
            'customer_number': 'number',
            'account_manager': 'accountManager',
            'project_id': 'projectId',
            'is_lead': 'isLead',
            'state': 'state'
        }
        
        data = {}
        
        for mcp_param, xentral_key in param_mapping.items():
            if mcp_param in arguments and arguments[mcp_param] is not None:
                value = arguments[mcp_param]
                # Convert boolean values properly
                if mcp_param == 'is_lead':
                    data[xentral_key] = bool(value) if isinstance(value, bool) else str(value).lower() in ['true', '1', 'yes']
                else:
                    data[xentral_key] = str(value).strip() if value else None
        
        return data

    def _validate_required_fields(self, customer_data: Dict[str, Any], arguments: Dict[str, Any]) -> None:
        """
        Validate that required fields are provided.
        
        Args:
            customer_data: Built customer data
            arguments: Original MCP arguments
            
        Raises:
            XentralAPIError: If required fields are missing
        """
        # customerType is required and must be "person" or "company"
        if not customer_data.get('customerType'):
            # Set default to "person" if not specified
            customer_data['customerType'] = 'person'
        
        customer_type = customer_data.get('customerType')
        if customer_type not in ['person', 'company']:
            raise XentralAPIError(
                "customerType must be either 'person' or 'company'"
            )
        
        # name is required
        if not customer_data.get('name'):
            raise XentralAPIError(
                "name is required to create a customer"
            )
        
        # For person: lastname is required
        if customer_type == 'person' and not customer_data.get('lastname'):
            raise XentralAPIError(
                "lastname is required when customerType is 'person'"
            )

    def _format_customer_creation_response(self, response_data: Dict[str, Any], sent_data: Dict[str, Any]) -> str:
        """
        Format customer creation API response data for user-friendly display.
        
        Args:
            response_data: Raw API response data
            sent_data: Data that was sent to API
            
        Returns:
            Formatted string with customer creation confirmation
        """
        if not response_data:
            return "❌ Customer creation failed - no response data received."
        
        # Handle different response formats
        if response_data.get('status') == 'created':
            # New format from base.py for 201 responses
            customer = response_data.get('data', {})
            customer_id = customer.get('id')
            location = response_data.get('location', '')
        else:
            # Standard format
            customer = response_data.get('data', response_data)
            customer_id = customer.get('id')
            location = ''
        
        customer_number = customer.get('number') or customer.get('customerNumber')
        
        if not customer_id and not location:
            return "❌ Customer creation failed - no customer ID in response."
        
        # Build success response
        output = []
        output.append("✅ **Customer successfully created!**")
        output.append("")
        
        # Customer basic info
        name = customer.get('name') or sent_data.get('name', 'N/A')
        output.append(f"**{name}**")
        
        if customer_number:
            output.append(f"Customer Number: #{customer_number}")
        
        output.append(f"Customer ID: {customer_id}")
        output.append("")
        
        # Contact information
        email = customer.get('email') or sent_data.get('email')
        phone = customer.get('phone') or sent_data.get('phone')
        
        if email:
            output.append(f"📧 Email: {email}")
        if phone:
            output.append(f"📞 Phone: {phone}")
        
        # Address information
        address_parts = []
        street = customer.get('street') or sent_data.get('street')
        city = customer.get('city') or sent_data.get('city')
        zip_code = customer.get('zip') or sent_data.get('zip')
        country = customer.get('country') or sent_data.get('country')
        
        if street:
            address_parts.append(street)
        if zip_code or city:
            city_part = f"{zip_code or ''} {city or ''}".strip()
            if city_part:
                address_parts.append(city_part)
        if country:
            address_parts.append(country)
        
        if address_parts:
            output.append(f"🏢 Address: {', '.join(address_parts)}")
        
        # Customer type and other info
        customer_type = customer.get('customerType') or sent_data.get('customerType')
        if customer_type:
            output.append(f"👤 Type: {customer_type}")
        
        # API links if available
        if hasattr(response_data, 'links') and response_data.get('links'):
            links = response_data['links']
            if links.get('self'):
                output.append("")
                output.append(f"🔗 API Link: {links['self']}")
        
        output.append("")
        output.append("💡 **Next steps:**")
        output.append("   • Use `search_customers` with customer_id or name to view full details")
        output.append("   • Use customer ID for creating orders, invoices, etc.")
        
        return "\n".join(output)