"""
Xentral API implementation for search_productions tool.

This module implements the search_productions MCP tool which searches for production orders
in Xentral using the /v3/productions endpoint with comprehensive filtering options.
"""

from typing import Dict, Any, List, Union
from .base import XentralAPIBase, XentralAPIError


class SearchProductions(XentralAPIBase):
    """Handle search_productions with Xentral API v3/productions endpoint."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute search_productions API call.
        
        Args:
            arguments: MCP tool arguments containing search parameters
            
        Returns:
            Formatted string with production order search results
        """
        try:
            # Build API URL - v3 API needs /api/ prefix
            url = self.build_api_url('api/v3/productions')
            
            # Build request parameters
            params = {}
            
            # Add filters
            filter_params = self._build_production_filters(arguments)
            params.update(filter_params)
            
            # Add sorting
            sort_params = self._build_production_sorting(arguments)
            params.update(sort_params)
            
            # Add includes
            include_params = self._build_production_includes(arguments)
            params.update(include_params)
            
            # Add pagination
            pagination_params = self._build_production_pagination(arguments)
            params.update(pagination_params)
            
            # Make API request
            response_data = self.make_request('GET', url, params=params)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response_data)
            
            # Format and return response
            return self._format_production_response(response_data)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_production_filters(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build production-specific filters from MCP arguments for Xentral API v3.
        
        The v3 API uses URL-encoded JSON filter parameters.
        Maps MCP parameter names to Xentral API production filter keys with appropriate operators.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with filter parameters for Xentral API v3
        """
        import json
        import urllib.parse
        params = {}
        filters = []
        
        # Date filters (start date and end date for production orders)
        date_filters = [
            ('start_date', 'startDate'),
            ('start_date_from', 'startDate'),
            ('start_date_to', 'startDate'),
            ('start_date_equals', 'startDate'),
            ('start_date_not_equals', 'startDate'),
            ('end_date', 'endDate'),
            ('end_date_from', 'endDate'),
            ('end_date_to', 'endDate'),
            ('end_date_equals', 'endDate'),
            ('end_date_not_equals', 'endDate'),
            ('created_date', 'createdDate'),
            ('created_date_from', 'createdDate'),
            ('created_date_to', 'createdDate')
        ]
        
        for mcp_param, xentral_key in date_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                if mcp_param.endswith('_from') or mcp_param == 'created_date_from':
                    op = 'greaterThanOrEquals'
                elif mcp_param.endswith('_to') or mcp_param == 'created_date_to':
                    op = 'lessThanOrEquals'
                elif mcp_param.endswith('_not_equals'):
                    op = 'notEquals'
                elif mcp_param.endswith('_equals'):
                    op = 'equals'
                else:  # Default date filters
                    op = 'equals'
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Production number filters (productionNumber)
        production_number_filters = [
            ('production_number', 'productionNumber'),
            ('production_number_contains', 'productionNumber'),
            ('production_number_starts_with', 'productionNumber'),
            ('production_number_ends_with', 'productionNumber'),
            ('production_number_in', 'productionNumber'),
            ('production_number_not_in', 'productionNumber')
        ]
        
        for mcp_param, xentral_key in production_number_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                if mcp_param == 'production_number_contains':
                    op = 'contains'
                elif mcp_param == 'production_number_starts_with':
                    op = 'startsWith'
                elif mcp_param == 'production_number_ends_with':
                    op = 'endsWith'
                elif mcp_param == 'production_number_in':
                    op = 'in'
                elif mcp_param == 'production_number_not_in':
                    op = 'notIn'
                else:  # production_number
                    op = 'equals'
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Production ID filters
        production_id_filters = [
            ('production_id', 'id'),
            ('production_id_in', 'id'),
            ('production_id_not_in', 'id')
        ]
        
        for mcp_param, xentral_key in production_id_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                if mcp_param == 'production_id_in':
                    op = 'in'
                elif mcp_param == 'production_id_not_in':
                    op = 'notIn'
                else:  # production_id
                    op = 'equals'
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Product filters
        product_filters = [
            ('product_id', 'product.id'),
            ('product_number', 'product.number'),
            ('product_name', 'product.name'),
            ('product_name_contains', 'product.name'),
            ('product_name_starts_with', 'product.name'),
            ('product_name_ends_with', 'product.name')
        ]
        
        for mcp_param, xentral_key in product_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                if mcp_param == 'product_name_contains':
                    op = 'contains'
                elif mcp_param == 'product_name_starts_with':
                    op = 'startsWith'
                elif mcp_param == 'product_name_ends_with':
                    op = 'endsWith'
                else:  # Default operation for product fields
                    op = 'equals'
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Status filters
        status_filters = [
            ('status', 'status'),
            ('production_status', 'productionStatus'),
            ('progress_status', 'progressStatus')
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
        
        # Quantity filters
        quantity_filters = [
            ('quantity', 'quantity'),
            ('quantity_planned', 'quantityPlanned'),
            ('quantity_produced', 'quantityProduced'),
            ('quantity_remaining', 'quantityRemaining')
        ]
        
        for mcp_param, xentral_key in quantity_filters:
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                op = 'equals'  # Default operation for quantity fields
                
                filters.append({
                    "key": xentral_key,
                    "op": op,
                    "value": str(value)
                })
        
        # Other production reference filters
        other_filters = [
            ('external_reference', 'externalReference'),
            ('order_reference', 'orderReference'),
            ('project_id', 'project.id'),
            ('project_name', 'project.name'),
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

    def _build_production_sorting(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build sorting parameters for production orders.
        
        Available sort options: id, -id, productionNumber, -productionNumber,
        startDate, -startDate, endDate, -endDate, status, -status,
        createdAt, -createdAt, updatedAt, -updatedAt
        
        Default: Sort by newest production orders first (-id) when no sorting is specified.
        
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
                'id', '-id', 'productionNumber', '-productionNumber',
                'startDate', '-startDate', 'endDate', '-endDate',
                'status', '-status', 'createdAt', '-createdAt',
                'updatedAt', '-updatedAt'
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
        
        # Default sorting: Show newest production orders first when no sorting is specified
        else:
            params['sort'] = '-id'  # Sort by ID descending (newest first)
        
        return params

    def _build_production_includes(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build include parameters for additional data.
        
        Available includes: product, project, materialRequirements, workSteps, 
        tags, activity, trafficLights, customFields
        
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
                'product', 'project', 'materialRequirements', 'workSteps',
                'tags', 'activity', 'trafficLights', 'customFields'
            ]
            
            valid_include_values = [i for i in include_values if i in valid_includes]
            
            if valid_include_values:
                # Convert to comma-separated string for API
                params['include'] = ','.join(valid_include_values)
        
        return params

    def _build_production_pagination(self, arguments: Dict[str, Any]) -> Dict[str, Union[str, int]]:
        """
        Build pagination parameters for production orders.
        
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

    def _format_production_response(self, response_data: Dict[str, Any]) -> str:
        """
        Format production API response data for user-friendly display.
        
        Args:
            response_data: Raw API response data
            
        Returns:
            Formatted string with production order information
        """
        if not response_data.get('data'):
            return "🔍 No production orders found matching the search criteria."
        
        productions = response_data['data']
        meta = response_data.get('meta', {})
        total = meta.get('total', len(productions))
        current_page = meta.get('current_page', 1)
        per_page = meta.get('per_page', len(productions))
        
        # Build response header
        output = [f"📋 Found {total} production orders"]
        
        if total > per_page:
            total_pages = (total + per_page - 1) // per_page  # Ceiling division
            output[0] += f" (Page {current_page} of {total_pages})"
        
        output.append("")  # Empty line
        
        # Format each production order
        for i, production in enumerate(productions[:20], 1):  # Limit to first 20 for readability
            production_info = []
            
            # Production number and ID
            production_number = production.get('productionNumber', 'N/A')
            production_id = production.get('id', 'N/A')
            production_info.append(f"**Production #{production_number}** (ID: {production_id})")
            
            # Production dates and status
            start_date = production.get('startDate')
            end_date = production.get('endDate')
            status = production.get('status')
            production_status = production.get('productionStatus')
            
            if start_date:
                production_info.append(f"🚀 Start: {start_date}")
            if end_date:
                production_info.append(f"🏁 End: {end_date}")
            if status:
                production_info.append(f"📊 Status: {status}")
            if production_status:
                production_info.append(f"🏭 Production Status: {production_status}")
            
            # Product information
            product = production.get('product', {})
            if product:
                product_name = product.get('name')
                product_number = product.get('number')
                if product_name:
                    production_info.append(f"📦 Product: {product_name}")
                elif product_number:
                    production_info.append(f"📦 Product #: {product_number}")
            
            # Quantity information
            quantity = production.get('quantity')
            quantity_planned = production.get('quantityPlanned')
            quantity_produced = production.get('quantityProduced')
            quantity_remaining = production.get('quantityRemaining')
            
            if quantity is not None:
                production_info.append(f"📊 Quantity: {quantity}")
            if quantity_planned is not None and quantity_planned != quantity:
                production_info.append(f"📋 Planned: {quantity_planned}")
            if quantity_produced is not None:
                production_info.append(f"✅ Produced: {quantity_produced}")
            if quantity_remaining is not None and quantity_remaining > 0:
                production_info.append(f"⏳ Remaining: {quantity_remaining}")
            
            # External references
            external_reference = production.get('externalReference')
            order_reference = production.get('orderReference')
            if external_reference:
                production_info.append(f"🔗 External Ref: {external_reference}")
            if order_reference:
                production_info.append(f"📄 Order Ref: {order_reference}")
            
            # Project (if included)
            project = production.get('project')
            if project:
                project_name = project.get('name', project.get('number', str(project)))
                production_info.append(f"🎯 Project: {project_name}")
            
            # Material requirements (if included)
            material_requirements = production.get('materialRequirements', [])
            if material_requirements:
                material_count = len(material_requirements)
                production_info.append(f"🧱 Materials: {material_count}")
            
            # Work steps (if included)
            work_steps = production.get('workSteps', [])
            if work_steps:
                step_count = len(work_steps)
                production_info.append(f"⚙️  Work Steps: {step_count}")
            
            # Tags (if available)
            tags = production.get('tags', [])
            if tags:
                tag_names = [tag.get('name', str(tag)) for tag in tags] if isinstance(tags[0], dict) else tags
                production_info.append(f"🏷️  Tags: {', '.join(tag_names[:3])}{'...' if len(tag_names) > 3 else ''}")
            
            # Format production block
            output.append(f"{i}. {production_info[0]}")
            for info_line in production_info[1:]:
                output.append(f"   {info_line}")
            output.append("")  # Empty line between productions
        
        # Add pagination info if there are more results
        if len(productions) > 20:
            output.append(f"... and {len(productions) - 20} more production orders on this page")
            output.append("")
        
        if total > len(productions):
            remaining = total - len(productions)
            output.append(f"💡 **{remaining} more production orders available.** Use pagination parameters to see more results:")
            output.append(f"   • `page`: {current_page + 1} (next page)")
            output.append(f"   • `per_page`: Number of results per page (max: 100, default: 15)")
        
        # Add include suggestions if basic data only
        if not any(key in response_data.get('data', [{}])[0] for key in ['product', 'project', 'materialRequirements', 'workSteps', 'tags'] if response_data.get('data')):
            output.append("")
            output.append("💡 **Include additional data** with the `include` parameter:")
            output.append("   • `product` - Product details")
            output.append("   • `project` - Associated project")
            output.append("   • `materialRequirements` - Material requirements")
            output.append("   • `workSteps` - Work steps")
            output.append("   • `tags` - Production tags")
            output.append("   • `activity` - Production activities")
        
        return "\n".join(output)