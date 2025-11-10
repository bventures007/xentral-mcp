"""
Xentral API implementation for get_delivery_note_overview tool.

This module implements the get_delivery_note_overview MCP tool which retrieves a single
delivery note with complete details using the /api/v3/deliveryNotes endpoint.
"""

import json
from typing import Dict, Any
from .base import XentralAPIBase, XentralAPIError


class GetDeliveryNoteOverview(XentralAPIBase):
    """Handle get_delivery_note_overview with Xentral API v3/deliveryNotes endpoint."""

    def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute get_delivery_note_overview API call.
        
        Args:
            arguments: MCP tool arguments containing delivery note identification
            
        Returns:
            Formatted string with detailed delivery note information
        """
        try:
            # Build API URL - v3 API needs /api/ prefix
            url = self.build_api_url('api/v3/deliveryNotes')
            
            # Build request parameters
            params = {}
            
            # Build filter for delivery note identification
            delivery_note_filter = self._build_delivery_note_filter(arguments)
            if not delivery_note_filter:
                return "❌ Error: Please provide at least one delivery note identifier (delivery_note_id, delivery_note_number, external_delivery_note_number, or customer_delivery_note_number)"
            
            params['filter'] = delivery_note_filter
            
            # Add all available includes for complete overview
            params['include'] = 'lineItems,project,address,lineItems.product,tags,activity,lineItems.customFields'
            
            # Set page size to 1 since we expect only one delivery note
            # (Note: We don't use pagination helper to avoid sending unnecessary params)
            params['perPage'] = 1
            params['page'] = 1
            
            # Make API request
            response_data = self.make_request('GET', url, params=params)
            
            # Check if raw output is requested
            if self.should_return_raw(arguments):
                return self.format_raw_response(response_data)
            
            # Format and return response
            return self._format_delivery_note_overview(response_data)
            
        except XentralAPIError as e:
            return self.format_error_response(e)
        except Exception as e:
            return self.format_error_response(e)

    def _build_delivery_note_filter(self, arguments: Dict[str, Any]) -> str:
        """
        Build delivery note filter for single delivery note lookup.
        
        Args:
            arguments: MCP tool arguments
            
        Returns:
            JSON filter string for V3 API
        """
        # Priority order for delivery note identification
        filter_options = [
            ('delivery_note_id', 'id'),
            ('delivery_note_number', 'documentNumber'),
            ('external_delivery_note_number', 'externalDeliveryNoteNumber'),
            ('customer_delivery_note_number', 'customerDeliveryNoteNumber')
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

    def _format_delivery_note_overview(self, response_data: Dict[str, Any]) -> str:
        """
        Format delivery note API response data for detailed overview display.
        
        Args:
            response_data: Raw API response data
            
        Returns:
            Formatted string with complete delivery note information
        """
        if not response_data.get('data'):
            return "🔍 No delivery note found matching the provided criteria."
        
        delivery_notes = response_data['data']
        if not delivery_notes:
            return "🔍 No delivery note found matching the provided criteria."
        
        # Get the first (and should be only) delivery note
        delivery_note = delivery_notes[0]
        
        output = []
        
        # Delivery Note Header
        delivery_note_number = delivery_note.get('documentNumber', 'N/A')
        delivery_note_id = delivery_note.get('id', 'N/A')
        output.append(f"📋 **Delivery Note Overview: #{delivery_note_number}** (ID: {delivery_note_id})")
        output.append("=" * 60)
        output.append("")
        
        # Basic Delivery Note Information
        output.append("## 📊 Delivery Note Details")
        
        document_date = delivery_note.get('documentDate', 'N/A')
        status = delivery_note.get('status', 'N/A')
        write_protection = delivery_note.get('writeProtection', False)
        language = delivery_note.get('language', 'N/A')
        
        output.append(f"**Date:** {document_date}")
        output.append(f"**Status:** {status}")
        output.append(f"**Write Protection:** {write_protection}")
        output.append(f"**Language:** {language}")
        
        # External References
        external_delivery_note = delivery_note.get('externalDeliveryNoteNumber', '')
        customer_delivery_note = delivery_note.get('customerDeliveryNoteNumber', '')
        transaction_number = delivery_note.get('transactionNumber', '')
        external_delivery_note_id = delivery_note.get('externalDeliveryNoteId', '')
        master_ref = delivery_note.get('masterReferenceNumber', '')
        
        if external_delivery_note:
            output.append(f"**External Delivery Note:** {external_delivery_note}")
        if customer_delivery_note:
            output.append(f"**Customer Delivery Note:** {customer_delivery_note}")
        if transaction_number:
            output.append(f"**Transaction:** {transaction_number}")
        if external_delivery_note_id:
            output.append(f"**External Delivery Note ID:** {external_delivery_note_id}")
        if master_ref:
            output.append(f"**Master Reference:** {master_ref}")
        
        # Internal fields
        internal_designation = delivery_note.get('internalDesignation', '')
        internal_comment = delivery_note.get('internalComment', '')
        if internal_designation:
            output.append(f"**Internal Designation:** {internal_designation}")
        if internal_comment:
            output.append(f"**Internal Comment:** {internal_comment}")
        
        output.append("")
        
        # Customer Information
        output.append("## 👤 Customer Information")
        document_address = delivery_note.get('documentAddress', {})
        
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
        effective_addresses = delivery_note.get('effectiveAddresses', {})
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
        totals = delivery_note.get('totals', {})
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
        financials = delivery_note.get('financials', {})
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
        vat_id = delivery_note.get('vatId', '')
        cost_center = delivery_note.get('costCenter', '')
        if vat_id:
            output.append(f"**VAT ID:** {vat_id}")
        if cost_center:
            output.append(f"**Cost Center:** {cost_center}")
        
        output.append("")
        
        # Sales & Editor Information
        sales = delivery_note.get('sales', {})
        editor = delivery_note.get('editor', {})
        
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
        
        # Delivery Information
        desired_delivery = delivery_note.get('desiredDeliveryDate')
        earliest_fulfillment = delivery_note.get('earliestFulfillmentDate')
        shipping_method = delivery_note.get('shippingMethod')
        delivery_terms = delivery_note.get('deliveryTerms', '')
        
        if desired_delivery or earliest_fulfillment or shipping_method or delivery_terms:
            output.append("## 🚛 Delivery Information")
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
        project = delivery_note.get('project')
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
        if delivery_note.get('autoDispatch'): flags.append("Auto Dispatch")
        if delivery_note.get('exportCheck'): flags.append("Export Check")
        if delivery_note.get('fastLane'): flags.append("Fast Lane")
        if delivery_note.get('manualPaymentApproval'): flags.append("Manual Payment Approval")
        if delivery_note.get('manualShippingCostApproval'): flags.append("Manual Shipping Cost Approval")
        if delivery_note.get('manualDeliveryBlockApproval'): flags.append("Manual Delivery Block Approval")
        if delivery_note.get('disableCancellationEmail'): flags.append("Disable Cancellation Email")
        if delivery_note.get('disableTrackingEmail'): flags.append("Disable Tracking Email")
        if delivery_note.get('disablePaymentEmail'): flags.append("Disable Payment Email")
        
        if flags:
            output.append("## ⚙️ Settings & Flags")
            for flag in flags:
                output.append(f"• {flag}")
            output.append("")
        
        # Tags
        tags = delivery_note.get('tags', [])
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
        
        # Line Items
        line_items = delivery_note.get('lineItems', [])
        if line_items:
            output.append("## 📦 Delivery Note Items")
            output.append("")
            
            for i, item in enumerate(line_items, 1):
                product = item.get('product', {})
                product_name = product.get('name', item.get('name', 'N/A'))
                product_number = product.get('number', item.get('number', 'N/A'))
                
                quantity = item.get('quantity', 'N/A')
                item_type = item.get('type', 'N/A')
                unit = item.get('unit', '')
                description = item.get('description', '')
                
                # Extract price information correctly
                price_info = item.get('price', {})
                net_price = price_info.get('net', {})
                gross_price = price_info.get('gross', {})
                
                unit_price_net = net_price.get('amount', 'N/A')
                unit_price_gross = gross_price.get('amount', 'N/A')
                price_currency = net_price.get('currency') or gross_price.get('currency', currency)
                
                # Line item revenue
                line_revenue = item.get('lineItemRevenue', {})
                line_net = line_revenue.get('net', {})
                line_gross = line_revenue.get('gross', {})
                
                line_total_net = line_net.get('amount', 'N/A')
                line_total_gross = line_gross.get('amount', 'N/A')
                
                tax_rate = item.get('effectiveTaxRate', item.get('taxRate', 'N/A'))
                discount = item.get('discount', 0)
                
                output.append(f"**{i}. {product_name}** (#{product_number})")
                output.append(f"   Type: {item_type}")
                if description:
                    output.append(f"   Description: {description}")
                output.append(f"   Quantity: {quantity} {unit}".strip())
                
                if unit_price_net != 'N/A':
                    output.append(f"   Unit Price (Net): {unit_price_net} {price_currency}")
                if unit_price_gross != 'N/A':
                    output.append(f"   Unit Price (Gross): {unit_price_gross} {price_currency}")
                
                if line_total_net != 'N/A':
                    output.append(f"   Line Total (Net): {line_total_net} {price_currency}")
                if line_total_gross != 'N/A':
                    output.append(f"   Line Total (Gross): {line_total_gross} {price_currency}")
                
                if tax_rate != 'N/A':
                    output.append(f"   Tax Rate: {tax_rate}%")
                if discount > 0:
                    output.append(f"   Discount: {discount}%")
                
                # Custom fields for this item
                custom_fields = item.get('customFields', [])
                if custom_fields:
                    output.append("   Custom Fields:")
                    for field in custom_fields:
                        if isinstance(field, dict):
                            for key, value in field.items():
                                output.append(f"     {key}: {value}")
                        else:
                            output.append(f"     {field}")
                
                delivery_date = item.get('deliveryDate')
                if delivery_date:
                    output.append(f"   Delivery Date: {delivery_date}")
                
                output.append("")
        
        # Activity/Status History
        activities = delivery_note.get('activity', [])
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
        created_at = delivery_note.get('createdAt', 'N/A')
        updated_at = delivery_note.get('updatedAt', 'N/A')
        
        output.append("## 🕒 Timestamps")
        output.append(f"**Created:** {created_at}")
        output.append(f"**Updated:** {updated_at}")
        
        return "\n".join(output)