"""
Base class for all Xentral API tools.

This module provides the XentralAPIBase class that handles common functionality
like API requests, authentication, and error handling for all Xentral MCP tools.
"""

import requests
import logging
from typing import Dict, Any, Optional, Union
from config import config

# Import Flask g for request context (if available)
try:
    from flask import g, has_request_context
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    g = None
    has_request_context = lambda: False

logger = logging.getLogger(__name__)


class XentralAPIError(Exception):
    """Custom exception for Xentral API errors."""
    
    def __init__(self, message: str, status_code: Optional[int] = None, response_data: Optional[Dict] = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_data = response_data


class XentralAPIBase:
    """Base class for Xentral API integrations."""
    
    def __init__(self):
        """Initialize the API base with configuration."""
        self.config = config
        self.session = requests.Session()
        # Headers will be set dynamically per request
    
    def make_request(self, method: str, url: str, params: Optional[Dict] = None,
                    data: Optional[Dict] = None, timeout: int = 30) -> Dict[str, Any]:
        """
        Make HTTP request to Xentral API with proper error handling.
        Uses organization-specific configuration if available in Flask context.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            url: Full API URL
            params: Query parameters
            data: JSON data for POST/PUT requests
            timeout: Request timeout in seconds
            
        Returns:
            Dict containing the API response data
            
        Raises:
            XentralAPIError: If the API request fails
        """
        # Get API configuration (organization-specific or fallback)
        api_config = self._get_api_config()
        
        # Use timeout from configuration if available
        if 'timeout' in api_config:
            timeout = api_config['timeout']
            
        try:
            logger.debug(f"Making {method} request to {url}")
            logger.debug(f"Params: {params}")
            logger.debug(f"Data: {data}")
            logger.debug(f"Using API URL: {api_config['api_url']}")
            
            # Prepare headers with organization-specific auth
            headers = self._get_auth_headers(api_config)
            
            response = self.session.request(
                method=method.upper(),
                url=url,
                params=params,
                json=data,
                headers=headers,
                timeout=timeout
            )
            
            # Log response details
            logger.debug(f"Response Status: {response.status_code}")
            logger.debug(f"Response Headers: {dict(response.headers)}")
            
            # Handle HTTP errors
            if not response.ok:
                error_msg = f"Xentral API request failed with status {response.status_code}"
                error_data = None
                try:
                    error_data = response.json()
                    logger.debug(f"Error response JSON: {error_data}")
                    if 'message' in error_data:
                        error_msg += f": {error_data['message']}"
                    elif 'error' in error_data:
                        error_msg += f": {error_data['error']}"
                    elif 'errors' in error_data:
                        error_msg += f": {error_data['errors']}"
                    else:
                        error_msg += f": {error_data}"
                except ValueError:
                    error_text = response.text[:500]  # Show more text
                    logger.debug(f"Error response text: {error_text}")
                    error_msg += f": {error_text}"
                
                raise XentralAPIError(
                    error_msg,
                    status_code=response.status_code,
                    response_data=error_data
                )
            
            # Parse JSON response
            try:
                # For successful creation (201), response might be empty
                if response.status_code == 201 and not response.text.strip():
                    # Extract customer ID from Location header if available
                    location = response.headers.get('Location', '')
                    customer_id = None
                    if location:
                        # Extract ID from location like "/api/v2/customers/123"
                        try:
                            customer_id = location.split('/')[-1]
                        except:
                            pass
                    
                    return {
                        'status': 'created',
                        'data': {'id': customer_id} if customer_id else {},
                        'location': location
                    }
                
                response_data = response.json()
                logger.debug(f"Response Data: {response_data}")
                return response_data
            except ValueError as e:
                # If it's a successful status but invalid JSON, don't fail
                if response.ok:
                    return {'status': 'success', 'message': 'Operation completed successfully'}
                raise XentralAPIError(f"Invalid JSON response from Xentral API: {e}")
                
        except requests.exceptions.Timeout:
            raise XentralAPIError(f"Xentral API request timed out after {timeout} seconds")
        except requests.exceptions.ConnectionError:
            raise XentralAPIError("Unable to connect to Xentral API. Check your network connection and API URL.")
        except requests.exceptions.RequestException as e:
            raise XentralAPIError(f"Request to Xentral API failed: {str(e)}")
    
    def build_api_url(self, endpoint: str) -> str:
        """
        Build full API URL from endpoint using organization-specific or fallback configuration.
        
        Args:
            endpoint: API endpoint (e.g., '/api/v2/customers')
            
        Returns:
            Full API URL
        """
        api_config = self._get_api_config()
        base_url = api_config['api_url'].rstrip('/')
        endpoint = endpoint.lstrip('/')
        return f"{base_url}/{endpoint}"
    
    def build_filters(self, arguments: Dict[str, Any], param_mapping: Dict[str, str]) -> Dict[str, str]:
        """
        Build Xentral API filter parameters from MCP arguments.
        
        Args:
            arguments: MCP tool arguments
            param_mapping: Mapping from MCP parameter names to Xentral API filter keys
            
        Returns:
            Dict with filter parameters for Xentral API
        """
        params = {}
        filter_index = 0
        
        for mcp_param, xentral_key in param_mapping.items():
            if mcp_param in arguments and arguments[mcp_param]:
                value = arguments[mcp_param]
                
                # Determine operation based on parameter name and value
                if isinstance(value, str) and ('*' in value or '%' in value):
                    op = 'like'
                    value = value.replace('*', '%')  # Convert wildcard to SQL LIKE
                elif mcp_param.endswith('_range') or mcp_param.startswith('date_'):
                    op = 'greaterThan'  # For date ranges, this might need more complex handling
                else:
                    op = 'equals'
                
                params[f'filter[{filter_index}][key]'] = xentral_key
                params[f'filter[{filter_index}][op]'] = op
                params[f'filter[{filter_index}][value]'] = str(value)
                filter_index += 1
        
        return params
    
    # DISABLED: Xentral APIs don't handle pagination consistently
    # def build_pagination(self, arguments: Dict[str, Any]) -> Dict[str, Union[str, int]]:
    #     """
    #     Build pagination parameters from MCP arguments.
    #
    #     Args:
    #         arguments: MCP tool arguments
    #
    #     Returns:
    #         Dict with pagination parameters
    #     """
    #     params = {}
    #
    #     # Only add page number if explicitly requested (Xentral API doesn't like default page=1)
    #     if 'page' in arguments and arguments['page'] > 1:
    #         params['page'] = int(arguments['page'])
    #
    #     # Page size/limit
    #     if 'limit' in arguments:
    #         params['limit'] = int(arguments['limit'])
    #     elif 'page_size' in arguments:
    #         params['limit'] = int(arguments['page_size'])
    #
    #     return params
    
    def build_sorting(self, arguments: Dict[str, Any]) -> Dict[str, str]:
        """
        Build sorting parameters from MCP arguments.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Dict with sorting parameters
        """
        params = {}
        
        # Sort field
        if 'order_field' in arguments:
            params['order[field]'] = arguments['order_field']
            params['order[dir]'] = arguments.get('order_dir', 'asc').lower()
        elif 'sort_by' in arguments:
            params['order[field]'] = arguments['sort_by']
            params['order[dir]'] = arguments.get('sort_order', 'asc').lower()
        
        return params
    
    def format_error_response(self, error: Exception) -> str:
        """
        Format error message for user-friendly display.
        
        Args:
            error: Exception that occurred
            
        Returns:
            Formatted error message
        """
        if isinstance(error, XentralAPIError):
            return f"❌ Xentral API Error: {str(error)}"
        else:
            return f"❌ Unexpected Error: {str(error)}"
    
    def should_return_raw(self, arguments: Dict[str, Any]) -> bool:
        """
        Check if raw output is requested.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            True if raw output should be returned
        """
        return arguments.get('raw') or arguments.get('debug')
    
    def format_raw_response(self, response_data: Dict[str, Any]) -> str:
        """
        Format raw API response data for debugging.
        
        Args:
            response_data: Raw API response data
            
        Returns:
            JSON string of raw response
        """
        import json
        return f"🔍 **Raw API Response:**\n\n```json\n{json.dumps(response_data, indent=2, ensure_ascii=False)}\n```"
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute the tool with given arguments.
        
        This method must be implemented by subclasses.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            Formatted response string for the user
            
        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement the execute method")
    
    def _get_api_config(self) -> Dict[str, Any]:
        """
        Get API configuration from organization context or fallback to global config.
        
        Returns:
            Dict containing api_url, api_key, timeout, and max_retries
        """
        # Try to get organization-specific config from Flask context
        if FLASK_AVAILABLE and has_request_context() and hasattr(g, 'api_config'):
            return g.api_config
        
        # Fallback to global configuration
        return {
            'api_url': self.config.api_url,
            'api_key': self.config.api_key,
            'timeout': 120,
            'max_retries': 3
        }
    
    def _get_auth_headers(self, api_config: Dict[str, Any]) -> Dict[str, str]:
        """
        Get authentication headers for API requests.
        
        Args:
            api_config: API configuration containing api_key
            
        Returns:
            Dict with authentication headers
        """
        return {
            'Authorization': f'Bearer {api_config["api_key"]}',
            'Content-Type': 'application/json',
            'User-Agent': f'{self.config.server_name}/{self.config.server_version}'
        }