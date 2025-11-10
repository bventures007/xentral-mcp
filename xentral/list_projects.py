"""
List Projects Tool - Retrieve all available projects in Xentral system
"""

from .base import XentralAPIBase


class ListProjects(XentralAPIBase):
    """List all available projects with their configuration details"""
    
    def execute(self, arguments):
        """
        Execute the list_projects tool
        
        Args:
            arguments (dict): MCP tool arguments (page, limit are optional)
            
        Returns:
            str: Formatted response string with project list or error
        """
        try:
            # Build request parameters - only add if provided
            params = {}
            
            # NOTE: Xentral /api/v1/projects endpoint doesn't support pagination parameters
            # It returns all projects in one response. We ignore pagination parameters
            # to avoid 400 errors, but we can simulate pagination in the response formatting.
            
            # Store pagination info for response formatting (but don't send to API)
            requested_page = arguments.get('page', 1)
            requested_limit = arguments.get('limit', None)
                
            # Make API request to Xentral projects endpoint
            url = self.build_api_url('/api/v1/projects')
            response = self.make_request('GET', url, params=params)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response)
            
            if not response or 'data' not in response:
                return "❌ No projects found or invalid response"
            
            projects = response['data']
            total_count = response.get('extra', {}).get('totalCount', len(projects))
            
            if not projects:
                return "📋 No projects found in the system"
            
            # Simulate pagination if requested
            if requested_limit and requested_page:
                # Calculate start and end indices for pagination simulation
                start_idx = (requested_page - 1) * requested_limit
                end_idx = start_idx + requested_limit
                paginated_projects = projects[start_idx:end_idx]
                
                # Format the response with pagination info
                result_text = f"📋 Found {total_count} project{'s' if total_count != 1 else ''}"
                if len(paginated_projects) < total_count:
                    result_text += f" (showing {len(paginated_projects)} on page {requested_page})"
                result_text += "\n\n"
                
                projects_to_show = paginated_projects
                start_number = start_idx + 1
            else:
                # Show all projects
                result_text = f"📋 Found {total_count} project{'s' if total_count != 1 else ''}\n\n"
                projects_to_show = projects
                start_number = 1
            
            for i, project in enumerate(projects_to_show, start_number):
                project_id = project.get('id', 'N/A')
                name = project.get('name', 'N/A')
                key_name = project.get('keyName', 'N/A')
                description = project.get('description', 'No description')
                currency = project.get('currency', 'N/A')
                normal_tax = project.get('normalTaxRate', 'N/A')
                reduced_tax = project.get('reducedTaxRate', 'N/A')
                
                # Get default payment method info (handle null values)
                default_customer_payment = project.get('defaultCustomerPaymentMethod') or {}
                customer_payment_name = default_customer_payment.get('designation', 'N/A')
                
                # Get default shipping method info (handle null values)
                default_shipping = project.get('defaultShippingMethod') or {}
                shipping_name = default_shipping.get('designation', 'N/A')
                
                result_text += f"{i}. **{name}** (#{project_id})\n"
                result_text += f"   🔑 Key: {key_name}\n"
                result_text += f"   📝 {description}\n"
                result_text += f"   💰 Currency: {currency}\n"
                result_text += f"   📊 Tax: {normal_tax}% / {reduced_tax}%\n"
                result_text += f"   💳 Payment: {customer_payment_name}\n"
                result_text += f"   🚚 Shipping: {shipping_name}\n"
                
                # Show storage and picking processes if available
                storage_process = project.get('storageProcess', 'N/A')
                picking_process = project.get('pickingProcess', 'N/A')
                if storage_process != 'N/A' or picking_process != 'N/A':
                    result_text += f"   📦 Storage: {storage_process} | Picking: {picking_process}\n"
                
                result_text += "\n"
            
            # Add pagination info if we simulated pagination
            if requested_limit and requested_page and len(projects_to_show) < total_count:
                total_pages = (total_count + requested_limit - 1) // requested_limit
                result_text += f"📄 Page {requested_page} of {total_pages}, showing {len(projects_to_show)} of {total_count} projects"
            
            return result_text
            
        except Exception as e:
            return self.format_error_response(e)