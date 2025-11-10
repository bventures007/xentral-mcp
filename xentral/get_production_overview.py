"""
Xentral API implementation for get_production_overview tool.

This module implements the get_production_overview MCP tool which retrieves a single
production with complete details using the /api/v3/productions endpoint.
"""

import json
from typing import Dict, Any
from .base import XentralAPIBase, XentralAPIError


class GetProductionOverview(XentralAPIBase):
    """Handle get_production_overview with Xentral API v3/productions endpoint."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute get_production_overview API call.
        
        Args:
            arguments: MCP tool arguments containing production identification
            
        Returns:
            Formatted string with detailed production information
        """
        try:
            # Build API URL - v3 API needs /api/ prefix
            url = self.build_api_url('api/v3/productions')
            
            # Build request parameters
            params = {}
            
            # Build filter for production identification
            production_filter = self._build_production_filter(arguments)
            if not production_filter:
                return "❌ Error: Please provide at least one production identifier (production_id, production_number, external_production_number, or customer_production_number)"
            
            params['filter'] = production_filter
            
            # Add all available includes for complete overview
            params['include'] = 'activity,address,materials,materials.product,project,tags'
            
            # Set page size to 1 since we expect only one production
            # (Note: We don't use pagination helper to avoid sending unnecessary params)
            params['perPage'] = 1
            params['page'] = 1
            
            # Make API request
            response_data = self.make_request('GET', url, params=params)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response_data)
            
            # Format and return response
            return self._format_production_overview(response_data)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_production_filter(self, arguments: Dict[str, Any]) -> str:
        """
        Build production filter for single production lookup.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            JSON filter string for V3 API
        """
        # Priority order for production identification
        filter_options = [
            ('production_id', 'id'),
            ('production_number', 'documentNumber'),
            ('external_production_number', 'externalProductionNumber'),
            ('customer_production_number', 'customerProductionNumber')
        ]
        
        for mcp_param, xentral_key in filter_options:
            if mcp_param in arguments and arguments[mcp_param]:
                filter_obj = {
                    "key": xentral_key,
                    "op": "equals",
                    "value": str(arguments[mcp_param])
                }
                return json.dumps(filter_obj)
        
        return ""

    def _get_product_details(self, product_id: str) -> Dict[str, Any]:
        """
        Get detailed product information by product ID using V1 API.
        
        Args:
            product_id: The product ID to lookup
            
        Returns:
            Product details dictionary with name and number fields
        """
        try:
            # Use V1 API direct access like get_product_overview does
            url = self.build_api_url(f'api/v1/products/{product_id}')
            response_data = self.make_request('GET', url)
            
            if response_data.get('data'):
                product = response_data['data']
                return {
                    'name': product.get('name'),
                    'number': product.get('number'),  # This is the SKU/article number
                    'id': product.get('id')
                }
            return {}
            
        except Exception:
            # If product lookup fails, return empty dict
            return {}

    def _format_production_overview(self, response_data: Dict[str, Any]) -> str:
        """
        Format production API response data for detailed overview display.
        
        Args:
            response_data: Raw API response data
            
        Returns:
            Formatted string with complete production information
        """
        if not response_data.get('data'):
            return "🔍 No production found matching the provided criteria."
        
        productions = response_data['data']
        if not productions:
            return "🔍 No production found matching the provided criteria."
        
        # Get the first (and should be only) production
        production = productions[0]
        
        output = []
        
        # Production Header
        production_number = production.get('documentNumber', 'N/A')
        production_id = production.get('id', 'N/A')
        output.append(f"🏭 **Production Overview: #{production_number}** (ID: {production_id})")
        output.append("=" * 60)
        output.append("")
        
        # Basic Production Information
        output.append("## 📊 Production Details")
        
        document_date = production.get('documentDate', 'N/A')
        status = production.get('status', 'N/A')
        write_protection = production.get('writeProtection', False)
        language = production.get('language', 'N/A')
        
        output.append(f"**Date:** {document_date}")
        output.append(f"**Status:** {status}")
        output.append(f"**Write Protection:** {write_protection}")
        output.append(f"**Language:** {language}")
        
        # External References
        external_production = production.get('externalProductionNumber', '')
        customer_production = production.get('customerProductionNumber', '')
        transaction_number = production.get('transactionNumber', '')
        external_production_id = production.get('externalProductionId', '')
        master_ref = production.get('masterReferenceNumber', '')
        
        if external_production:
            output.append(f"**External Production:** {external_production}")
        if customer_production:
            output.append(f"**Customer Production:** {customer_production}")
        if transaction_number:
            output.append(f"**Transaction:** {transaction_number}")
        if external_production_id:
            output.append(f"**External Production ID:** {external_production_id}")
        if master_ref:
            output.append(f"**Master Reference:** {master_ref}")
        
        # Internal fields
        internal_designation = production.get('internalDesignation', '')
        internal_comment = production.get('internalComment', '')
        if internal_designation:
            output.append(f"**Internal Designation:** {internal_designation}")
        if internal_comment:
            output.append(f"**Internal Comment:** {internal_comment}")
        
        output.append("")
        
        # Production Target - what is being produced
        produce_product = production.get('produceProduct', {})
        produce_quantity = production.get('produceQuantity', 'N/A')
        
        if produce_product or produce_quantity != 'N/A':
            output.append("## 🎯 Production Target")
            
            if produce_product:
                target_product_id = produce_product.get('id', 'N/A')
                output.append(f"**Target Product ID:** {target_product_id}")
                
                # Get detailed product information
                if target_product_id != 'N/A':
                    try:
                        product_details = self._get_product_details(target_product_id)
                        if product_details:
                            product_name = product_details.get('name', 'N/A')
                            product_number = product_details.get('number', 'N/A')
                            output.append(f"**Target Product Name:** {product_name}")
                            output.append(f"**Target Product Number:** {product_number}")
                        else:
                            output.append(f"**Target Product Name:** N/A (Product details not found)")
                            output.append(f"**Target Product Number:** N/A (Product details not found)")
                    except Exception as e:
                        output.append(f"**Target Product Name:** N/A (Error: {str(e)})")
                        output.append(f"**Target Product Number:** N/A (Error: {str(e)})")
            
            if produce_quantity != 'N/A':
                output.append(f"**Quantity to Produce:** {produce_quantity}")
            
            output.append("")
        
        # Customer Information
        output.append("## 👤 Customer Information")
        document_address = production.get('documentAddress', {})
        
        if document_address:
            customer_name = document_address.get('name', 'N/A')
            customer_type = document_address.get('type', 'N/A')
            title = document_address.get('title', '')
            contact_person = document_address.get('contactPerson', '')
            department = document_address.get('department', '')
            salutation = document_address.get('salutation', '')
            
            output.append(f"**Name:** {customer_name}")
            if customer_type != 'N/A':
                output.append(f"**Type:** {customer_type}")
            if title:
                output.append(f"**Title:** {title}")
            if contact_person:
                output.append(f"**Contact Person:** {contact_person}")
            if department:
                output.append(f"**Department:** {department}")
            if salutation:
                output.append(f"**Salutation:** {salutation}")
            
            # Address details
            street = document_address.get('street', '')
            zip_code = document_address.get('zipCode', '')
            city = document_address.get('city', '')
            state = document_address.get('state', '')
            country = document_address.get('country', '')
            address_supplement = document_address.get('addressSupplement', '')
            gln = document_address.get('gln', '')
            
            if street or city:
                output.append("**Address:**")
                if street:
                    output.append(f"  {street}")
                if address_supplement:
                    output.append(f"  {address_supplement}")
                
                city_line = ""
                if zip_code:
                    city_line += zip_code + " "
                if city:
                    city_line += city
                if city_line.strip():
                    output.append(f"  {city_line.strip()}")
                
                if state:
                    output.append(f"  {state}")
                if country:
                    output.append(f"  {country}")
                if gln:
                    output.append(f"  GLN: {gln}")
            
            # Contact information
            email = document_address.get('email', '')
            phone = document_address.get('phone', '')
            fax = document_address.get('fax', '')
            
            if email:
                output.append(f"**Email:** {email}")
            if phone:
                output.append(f"**Phone:** {phone}")
            if fax:
                output.append(f"**Fax:** {fax}")
        
        output.append("")
        
        # Shipping Information
        effective_addresses = production.get('effectiveAddresses', {})
        ship_to = effective_addresses.get('shipTo', {})
        sold_to = effective_addresses.get('soldTo', {})
        
        if ship_to and ship_to != document_address:
            output.append("## 🚚 Shipping Address")
            ship_name = ship_to.get('name', 'N/A')
            ship_street = ship_to.get('street', '')
            ship_zip = ship_to.get('zipCode', '')
            ship_city = ship_to.get('city', '')
            ship_country = ship_to.get('country', '')
            
            output.append(f"**Ship To:** {ship_name}")
            if ship_street:
                output.append(f"  {ship_street}")
            city_line = ""
            if ship_zip:
                city_line += ship_zip + " "
            if ship_city:
                city_line += ship_city
            if city_line.strip():
                output.append(f"  {city_line.strip()}")
            if ship_country:
                output.append(f"  {ship_country}")
            output.append("")
        
        # Financial Information
        output.append("## 💰 Financial Details")
        
        # Extract totals from the correct location
        totals = production.get('totals', {})
        net_total = totals.get('net', {})
        gross_total = totals.get('gross', {})
        
        net_amount = net_total.get('amount', 'N/A')
        gross_amount = gross_total.get('amount', 'N/A')
        currency = net_total.get('currency') or gross_total.get('currency', 'EUR')
        
        if gross_amount != 'N/A':
            output.append(f"**Total Amount (Gross):** {gross_amount} {currency}")
        if net_amount != 'N/A':
            output.append(f"**Net Amount:** {net_amount} {currency}")
        
        # Financial details
        financials = production.get('financials', {})
        if financials:
            pricing_model = financials.get('pricingModel', 'N/A')
            payment_method = financials.get('paymentMethod', {})
            tax_info = financials.get('tax', {})
            payment_terms = financials.get('paymentTerms', {})
            
            output.append(f"**Pricing Model:** {pricing_model}")
            
            if payment_method:
                pm_name = payment_method.get('name', 'N/A')
                output.append(f"**Payment Method:** {pm_name}")
            
            if tax_info:
                taxation = tax_info.get('taxation', 'N/A')
                tax_rates = tax_info.get('taxRates', {})
                output.append(f"**Taxation:** {taxation}")
                if tax_rates:
                    standard_rate = tax_rates.get('standard', 'N/A')
                    reduced_rate = tax_rates.get('reduced', 'N/A')
                    output.append(f"**Tax Rates:** Standard {standard_rate}%, Reduced {reduced_rate}%")
            
            if payment_terms:
                target_days = payment_terms.get('paymentTargetDays', 'N/A')
                discount = payment_terms.get('paymentTargetDiscount', 'N/A')
                discount_days = payment_terms.get('paymentTargetDiscountDays', 'N/A')
                output.append(f"**Payment Terms:** {target_days} days (Discount: {discount}% within {discount_days} days)")
        
        # VAT and cost center
        vat_id = production.get('vatId', '')
        cost_center = production.get('costCenter', '')
        if vat_id:
            output.append(f"**VAT ID:** {vat_id}")
        if cost_center:
            output.append(f"**Cost Center:** {cost_center}")
        
        output.append("")
        
        # Sales & Editor Information
        sales = production.get('sales', {})
        editor = production.get('editor', {})
        
        if sales or editor:
            output.append("## 👨‍💼 Personnel")
            if sales:
                sales_name = sales.get('name', 'N/A')
                sales_id = sales.get('id', 'N/A')
                output.append(f"**Sales Person:** {sales_name} (ID: {sales_id})")
            if editor:
                editor_name = editor.get('name', 'N/A')
                editor_id = editor.get('id', 'N/A')
                output.append(f"**Editor:** {editor_name} (ID: {editor_id})")
            output.append("")
        
        # Production Information
        desired_delivery = production.get('desiredDeliveryDate')
        earliest_fulfillment = production.get('earliestFulfillmentDate')
        shipping_method = production.get('shippingMethod')
        delivery_terms = production.get('deliveryTerms', '')
        
        if desired_delivery or earliest_fulfillment or shipping_method or delivery_terms:
            output.append("## 🏭 Production Information")
            if desired_delivery:
                output.append(f"**Desired Delivery Date:** {desired_delivery}")
            if earliest_fulfillment:
                output.append(f"**Earliest Fulfillment:** {earliest_fulfillment}")
            if shipping_method:
                output.append(f"**Shipping Method:** {shipping_method}")
            if delivery_terms:
                output.append(f"**Delivery Terms:** {delivery_terms}")
            output.append("")
        
        # Project Information
        project = production.get('project')
        if project:
            output.append("## 🎯 Project Information")
            project_name = project.get('name', 'N/A')
            project_id = project.get('id', 'N/A')
            project_abbr = project.get('abbreviation', '')
            output.append(f"**Project:** {project_name} (ID: {project_id})")
            if project_abbr:
                output.append(f"**Abbreviation:** {project_abbr}")
            output.append("")
        
        # Settings & Flags
        flags = []
        if production.get('autoDispatch'): flags.append("Auto Dispatch")
        if production.get('exportCheck'): flags.append("Export Check")
        if production.get('fastLane'): flags.append("Fast Lane")
        if production.get('manualPaymentApproval'): flags.append("Manual Payment Approval")
        if production.get('manualShippingCostApproval'): flags.append("Manual Shipping Cost Approval")
        if production.get('manualDeliveryBlockApproval'): flags.append("Manual Delivery Block Approval")
        if production.get('disableCancellationEmail'): flags.append("Disable Cancellation Email")
        if production.get('disableTrackingEmail'): flags.append("Disable Tracking Email")
        if production.get('disablePaymentEmail'): flags.append("Disable Payment Email")
        
        if flags:
            output.append("## ⚙️ Settings & Flags")
            for flag in flags:
                output.append(f"• {flag}")
            output.append("")
        
        # Tags
        tags = production.get('tags', [])
        if tags:
            output.append("## 🏷️ Tags")
            tag_names = []
            for tag in tags:
                if isinstance(tag, dict):
                    tag_names.append(tag.get('name', str(tag)))
                else:
                    tag_names.append(str(tag))
            output.append(f"**Tags:** {', '.join(tag_names)}")
            output.append("")
        
        # Materials
        materials = production.get('materials', [])
        if materials:
            output.append("## 📦 Production Materials")
            output.append("")
            
            for i, material in enumerate(materials, 1):
                product = material.get('product', {})
                product_name = product.get('name', material.get('name', 'N/A'))
                product_number = product.get('number', material.get('number', 'N/A'))
                
                quantity = material.get('quantity', 'N/A')
                material_type = material.get('type', 'N/A')
                unit = material.get('unit', '')
                description = material.get('description', '')
                
                # Extract price information correctly
                price_info = material.get('price', {})
                net_price = price_info.get('net', {})
                gross_price = price_info.get('gross', {})
                
                unit_price_net = net_price.get('amount', 'N/A')
                unit_price_gross = gross_price.get('amount', 'N/A')
                price_currency = net_price.get('currency') or gross_price.get('currency', currency)
                
                # Material revenue
                material_revenue = material.get('materialRevenue', material.get('lineItemRevenue', {}))
                material_net = material_revenue.get('net', {})
                material_gross = material_revenue.get('gross', {})
                
                material_total_net = material_net.get('amount', 'N/A')
                material_total_gross = material_gross.get('amount', 'N/A')
                
                tax_rate = material.get('effectiveTaxRate', material.get('taxRate', 'N/A'))
                discount = material.get('discount', 0)
                
                output.append(f"**{i}. {product_name}** (#{product_number})")
                output.append(f"   Type: {material_type}")
                if description:
                    output.append(f"   Description: {description}")
                output.append(f"   Quantity: {quantity} {unit}".strip())
                
                if unit_price_net != 'N/A':
                    output.append(f"   Unit Price (Net): {unit_price_net} {price_currency}")
                if unit_price_gross != 'N/A':
                    output.append(f"   Unit Price (Gross): {unit_price_gross} {price_currency}")
                
                if material_total_net != 'N/A':
                    output.append(f"   Material Total (Net): {material_total_net} {price_currency}")
                if material_total_gross != 'N/A':
                    output.append(f"   Material Total (Gross): {material_total_gross} {price_currency}")
                
                if tax_rate != 'N/A':
                    output.append(f"   Tax Rate: {tax_rate}%")
                if discount > 0:
                    output.append(f"   Discount: {discount}%")
                
                # Custom fields for this material
                custom_fields = material.get('customFields', [])
                if custom_fields:
                    output.append("   Custom Fields:")
                    for field in custom_fields:
                        if isinstance(field, dict):
                            for key, value in field.items():
                                output.append(f"     {key}: {value}")
                        else:
                            output.append(f"     {field}")
                
                delivery_date = material.get('deliveryDate')
                if delivery_date:
                    output.append(f"   Delivery Date: {delivery_date}")
                
                output.append("")
        
        # Activity/Status History
        activities = production.get('activity', [])
        if activities:
            output.append("## 📝 Activity History")
            output.append("")
            
            # Show all activities (reversed to show newest first)
            for activity in reversed(activities):
                activity_time = activity.get('time', 'N/A')
                activity_message = activity.get('message', 'N/A')
                activity_causer = activity.get('causer', 'N/A')
                
                output.append(f"**{activity_time}** - {activity_causer}")
                output.append(f"   {activity_message}")
                output.append("")
        
        # Timestamps
        created_at = production.get('createdAt', 'N/A')
        updated_at = production.get('updatedAt', 'N/A')
        
        output.append("## 🕒 Timestamps")
        output.append(f"**Created:** {created_at}")
        output.append(f"**Updated:** {updated_at}")
        
        return "\n".join(output)