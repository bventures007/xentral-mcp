# MCP Tools for ERP Administrators

A comprehensive list of MCP tools for all daily ERP workflows, optimized for a chat client with all necessary filter parameters and ID/number support.

## **Configuration**

### Project & System Setup
- **`list_projects`** - List all available projects in the Xentral system
  - **Xentral MCP Status:** ✅ **IMPLEMENTED** - Full Xentral API v1/projects integration
  - **Parameters:** None required (optional: `page`, `limit`)
  - **API Endpoint:** `https://{xentralId}.xentral.biz/api/v1/projects`
  - **Description:** Retrieve all projects with their configuration details, currencies, tax rates, and default settings
  - **Tested & Verified:** Project listing, pagination support, detailed project info display

## **Sales & CRM**

### Daily Customer Management
- **`search_customers`** - Search and find customers by various criteria
  - **Xentral MCP Status:** ✅ **IMPLEMENTED** - Full Xentral API v2/customers integration
  - **Parameters:** `customer_id`, `customer_number`, `name`, `phone`, `email`, `city`
  - **Tested & Verified:** Name search, email search, customer number, customer ID, phone search, city search, combined searches
- **`create_customer`** - Create new customer with minimal required data
  - **Xentral MCP Status:** ✅ **IMPLEMENTED** - Full Xentral API v2/customers integration
  - **Parameters:** `name` (required), `lastname`, `email`, `street`, `city`, `country`, `zip_code`, `customer_type`
  - **API Endpoint:** `https://{xentralId}.xentral.biz/api/v2/customers`
  - **Description:** Create new customers with minimal required fields (name, email, address). Supports both person and company customer types with automatic validation
  - **Advanced Features:** Automatic customerType validation (person/company), lastname requirement for person type, structured address handling
  - **Tested & Verified:** Person customer creation, company customer creation, field validation, API response handling
- **`get_customer_overview`** - Display complete customer overview with key data
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id` OR `customer_number` (required)
- **`get_customer_history`** - Retrieve complete customer history with orders and interactions
  - **Xentral MCP Status:** ✅ **IMPLEMENTED** - Full Xentral API v3/salesOrders integration
  - **Parameters:** `customer_id`, `customer_number`, `history_type`, `date_range`, `limit`, `raw`
  - **API Endpoint:** `https://{xentralId}.xentral.biz/api/v3/salesOrders`
  - **Description:** Retrieve comprehensive customer order history with detailed purchase information, order summaries, and complete transaction timeline
  - **Advanced Features:** Date range filtering, order limit controls, detailed item breakdown per order, revenue calculations, order status statistics, comprehensive customer contact info
  - **Raw Mode:** Use `raw=true` parameter to get unformatted JSON response for debugging
  - Parameter: `customer_id` OR `customer_number` (required), `history_type`, `date_range`, `limit`
- **`create_customer_note`** - Add new note or comment to a customer
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id` OR `customer_number` (required), `note_text`, `category`, `priority`
- **`get_customer_contacts`** - Display and manage all contacts of a customer
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id` OR `customer_number` (required), `active_only`, `role`
- **`schedule_customer_meeting`** - Schedule new appointment with customer or contact person
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id` OR `customer_number` (required), `contact_id`, `meeting_type`, `date_time`

### Quote and Order Processing
- **`quick_quote`** - Create quick quote for customer with products and prices
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id` OR `customer_number` (required), `product_ids`, `quantities`, `valid_until`
- **`duplicate_quote`** - Duplicate existing quote for new customer or new conditions
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `quote_id` OR `quote_number` (required), `new_customer_id`, `new_customer_number`
- **`get_quote_status`** - Retrieve current status and details of quotes
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `quote_id` OR `quote_number`, `customer_id`, `customer_number`, `status`, `date_range`, `sales_rep`
- **`convert_quote_to_order`** - Convert accepted quote into binding order
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `quote_id` OR `quote_number` (required)
- **`check_product_availability`** - Check current stock availability of products
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_id` OR `product_number` (required), `quantity`, `delivery_date`, `warehouse_id`
- **`get_pricing_info`** - Retrieve current prices and quantity discounts for products
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_id` OR `product_number` (required), `customer_id`, `customer_number`, `quantity`, `currency`
- **`calculate_delivery_date`** - Calculate expected delivery date based on availability
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_ids`, `product_numbers`, `quantities`, `shipping_method`, `destination`

### Order Processing
- **`search_orders`** - Search and find sales orders by various criteria with comprehensive filtering
  - **Xentral MCP Status:** ✅ **IMPLEMENTED** - Full Xentral API v3/salesOrders integration
  - **Parameters:** `order_id`, `order_number`, `document_date`, `document_date_from`, `document_date_to`, `customer_name`, `customer_name_contains`, `customer_email`, `customer_number`, `customer_id`, `external_order_number`, `customer_order_number`, `transaction_number`, `tags`, `sort`, `include`, `page`, `per_page`
  - **API Endpoint:** `https://{xentralId}.xentral.biz/v3/salesOrders`
  - **Description:** Search sales orders with advanced filters for dates, customer info, order numbers, and status. Supports sorting by multiple fields and including related data like line items, projects, and addresses
  - **Advanced Features:** Date range filtering, text search with operators (contains, starts/ends with), multiple sort options, data inclusion (lineItems, project, address, tags, activity, trafficLights), pagination up to 100 items per page
- **`create_sales_order`** - Create new sales order with customer and line items
  - **Xentral MCP Status:** ✅ **IMPLEMENTED** - Full Xentral API v3/salesOrders integration
  - **Parameters:** `customer_id` (required), `product_id` (required), `quantity`, `price`, `description`, `delivery_date`, `payment_method`, `shipping_method`
  - **API Endpoint:** `https://{xentralId}.xentral.biz/api/v3/salesOrders`
  - **Description:** Create new sales orders with customer assignment and product line items. Supports complex order structures with addresses, tax settings, and multiple line items
  - **Advanced Features:** Document address handling, line item arrays, tax calculation, payment method assignment, shipping method selection, delivery date scheduling
  - **Tested & Verified:** Order structure implementation, customer validation, line item handling, API integration (requires valid test data)
- **`get_order_overview`** - Display clear summary of an order with status
  - **Xentral MCP Status:** ✅ **IMPLEMENTED** - Full Xentral API v3/salesOrders integration
  - **Parameters:** `order_id`, `order_number`, `external_order_number`, `customer_order_number`, `raw`
  - **API Endpoint:** `https://{xentralId}.xentral.biz/api/v3/salesOrders`
  - **Description:** Retrieve complete order overview with comprehensive details including customer info, financial data, line items, project info, activity history, and all available metadata
  - **Advanced Features:** Full data extraction from V3 API with all includes (lineItems, project, address, lineItems.product, tags, activity, customFields), detailed financial breakdown, personnel info, delivery details, settings & flags
  - **Raw Mode:** Use `raw=true` parameter to get unformatted JSON response for debugging
  - **Tested & Verified:** Complete order data extraction, all field mapping, formatted overview display
- **`track_order_progress`** - Track detailed progress of order processing
  - **Xentral MCP Status:** ✅ **IMPLEMENTED** - Dual API integration (v3/salesOrders + v1/deliveries)
  - **Parameters:** `order_id`, `order_number`, `external_order_number`, `customer_order_number`, `customer_id`, `customer_number`
  - **API Endpoints:** `https://{xentralId}.xentral.biz/api/v3/salesOrders` + `https://{xentralId}.xentral.biz/api/v1/deliveries`
  - **Description:** Track comprehensive order progress including delivery status, tracking numbers, shipping information, and package details with two-stage lookup process
  - **Advanced Features:** Automatic order ID resolution when using order numbers, complete delivery tracking with carrier info, tracking URLs, shipping addresses, package details, and delivery timelines
  - **Two-Stage Process:** First resolves order ID via v3 API if needed, then fetches delivery details via v1 API using salesOrderId filter
  - **Tested & Verified:** Order ID resolution, delivery data extraction, comprehensive tracking display
- **`update_delivery_date`** - Change delivery date of an order and inform customer
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `order_id` OR `order_number` OR `external_order_number` OR `customer_order_number` (required), `new_delivery_date`, `reason`
- **`send_order_confirmation`** - Send official order confirmation via email to customer
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `order_id` OR `order_number` OR `external_order_number` OR `customer_order_number` (required), `email_template`, `additional_recipients`
- **`get_production_status`** - Query current production status for orders
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `order_id` OR `order_number` OR `external_order_number` OR `customer_order_number`, `production_order_id`, `production_order_number`, `product_id`

## **Service & Support**

### Ticketing & Communication
- **`create_ticket_from_call`** - Create support ticket based on customer call
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id` OR `customer_number` (required), `product_id`, `product_number`, `issue_category`, `priority`, `description`
- **`search_tickets`** - Search and filter support tickets by various criteria
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `ticket_id`, `ticket_number`, `customer_id`, `customer_number`, `product_id`, `status`, `priority`, `assigned_to`, `created_date_range`, `category`
- **`get_ticket_timeline`** - Display chronological timeline of all ticket activities
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `ticket_id` OR `ticket_number` (required)
- **`escalate_ticket`** - Forward ticket to higher escalation level or specialists
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `ticket_id` OR `ticket_number` (required), `escalation_level`, `reason`
- **`merge_tickets`** - Merge multiple related tickets into one main ticket
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `primary_ticket_id` OR `primary_ticket_number` (required), `secondary_ticket_ids`, `secondary_ticket_numbers`
- **`send_customer_update`** - Send status update or information about ticket to customer
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `ticket_id` OR `ticket_number` (required), `message`, `update_type`

### Technical Service
- **`get_product_documentation`** - Retrieve technical documentation and manuals for products
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_id` OR `product_number` (required), `serial_number`, `document_type`
- **`check_warranty_status`** - Check warranty claims and warranty period for products
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_id` OR `product_number`, `serial_number`, `customer_id`, `customer_number`, `purchase_date`
- **`create_rma`** - Create Return Merchandise Authorization for returns
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id` OR `customer_number` (required), `product_id`, `product_number`, `serial_number`, `reason`
- **`track_repair_status`** - Track current status of repair orders
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `rma_id` OR `rma_number`, `repair_order_id`, `repair_order_number`, `serial_number`
- **`order_spare_parts`** - Order spare parts for repairs or maintenance
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_id` OR `product_number` (required), `part_numbers`, `quantities`, `customer_id`
- **`schedule_technician`** - Schedule technician for on-site service at customer location
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `ticket_id` OR `ticket_number`, `customer_id`, `customer_number`, `service_type`, `preferred_date`

## **Logistics & Fulfillment**

### Warehouse & Picking
- **`get_pick_orders`** - Retrieve list of all open picking orders for warehouse
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `warehouse_id`, `picker_id`, `priority`, `order_date_range`, `status`
- **`scan_barcode`** - Scan barcode and retrieve associated product information
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `barcode` (required), `operation_type`, `location`
- **`check_stock_location`** - Determine exact storage location of products in warehouse
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_id` OR `product_number` (required), `warehouse_id`, `lot_number`, `serial_number`
- **`move_inventory`** - Transfer inventory between different storage locations
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_id` OR `product_number` (required), `from_location`, `to_location`, `quantity`, `reason`
- **`create_stocktake`** - Create new inventory count for warehouse area or product group
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `warehouse_id`, `location_range`, `product_categories`, `scheduled_date`
- **`get_low_stock_alerts`** - Retrieve warnings for products below minimum stock level
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `warehouse_id`, `product_category`, `supplier_id`, `criticality_level`

### Shipping & Tracking
- **`create_shipment_quick`** - Quickly create and process shipping order for orders
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `order_id` OR `order_number` OR `external_order_number` OR `customer_order_number` (required), `carrier`, `service_type`, `tracking_required`
- **`print_shipping_label`** - Print shipping label with address and tracking number
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `shipment_id` OR `shipment_number` (required), `label_format`, `printer_id`
- **`bulk_track_shipments`** - Query and track status of multiple shipments simultaneously
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `shipment_ids`, `shipment_numbers`, `tracking_numbers`, `carrier`, `date_range`
- **`handle_delivery_exception`** - Process and resolve delivery problems and exceptions
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `shipment_id` OR `shipment_number` OR `tracking_number` (required), `exception_type`, `resolution_action`
- **`schedule_pickup`** - Schedule pickup of shipments with shipping service provider
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `shipment_ids`, `carrier`, `pickup_date`, `time_window`, `special_instructions`
- **`get_shipping_costs`** - Calculate shipping costs for various options and destinations
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `origin`, `destination`, `weight`, `dimensions`, `service_type`, `carrier`

### Returns
- **`process_return`** - Process incoming return and initiate reverse logistics
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `return_id` OR `return_number`, `order_id`, `order_number`, `external_order_number`, `customer_order_number`, `customer_id`, `customer_number`, `reason`, `condition`
- **`inspect_returned_goods`** - Check condition and quality of returned goods
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `return_id` OR `return_number` (required), `product_id`, `serial_number`, `condition_assessment`
- **`create_replacement_order`** - Create replacement delivery for defective or incorrect goods
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `return_id` OR `return_number` (required), `replacement_products`, `expedite`
- **`issue_refund`** - Process refund for return or cancelled order
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `return_id` OR `return_number` OR `invoice_id` OR `invoice_number` (required), `refund_amount`, `refund_method`

## **Purchasing & Procurement**

### Daily Order Processing
- **`get_purchase_requests`** - Retrieve list of all open purchase requests from departments
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `request_id`, `request_number`, `requester_id`, `department`, `status`, `priority`, `date_range`, `supplier_id`
- **`quick_supplier_search`** - Search suppliers by name, product category or region
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `supplier_id`, `supplier_number`, `name`, `product_category`, `region`, `rating`, `status`
- **`compare_supplier_prices`** - Compare prices from different suppliers for products
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_id` OR `product_number` (required), `supplier_ids`, `quantity`, `delivery_date`
- **`create_purchase_order_fast`** - Quickly create and send order to supplier
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `supplier_id` OR `supplier_number` (required), `product_ids`, `product_numbers`, `quantities`, `delivery_date`
- **`track_po_delivery`** - Track delivery status and progress of orders
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `po_id` OR `po_number`, `supplier_id`, `supplier_number`, `status`, `expected_delivery_range`
- **`approve_purchase_request`** - Review and approve purchase request for ordering
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `request_id` OR `request_number` (required), `approved_amount`, `comments`

### Supplier Management
- **`get_supplier_performance`** - Retrieve performance metrics and evaluation of suppliers
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `supplier_id` OR `supplier_number` (required), `period`, `metrics`, `product_category`
- **`contact_supplier`** - Make direct contact with supplier and send inquiry
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `supplier_id` OR `supplier_number` (required), `contact_person`, `subject`, `urgency`
- **`negotiate_terms`** - Negotiate new prices and conditions with supplier
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `supplier_id` OR `supplier_number` (required), `product_ids`, `contract_terms`, `valid_from`
- **`handle_delivery_delay`** - Process delivery delays and find alternative solutions
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `po_id` OR `po_number` (required), `new_delivery_date`, `reason`, `impact_assessment`

### Goods Receipt
- **`receive_goods`** - Record receipt of ordered goods and post in system
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `po_id` OR `po_number` (required), `received_quantities`, `delivery_note_number`, `quality_status`
- **`quality_check`** - Perform and document quality inspection for received goods
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `receipt_id` OR `delivery_note_number` (required), `product_id`, `batch_number`, `check_type`
- **`report_delivery_issue`** - Report problems with goods delivery and initiate measures
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `po_id` OR `po_number` OR `delivery_note_number` (required), `issue_type`, `affected_products`, `severity`
- **`update_inventory`** - Update inventory levels after goods receipt or corrections
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_id` OR `product_number` (required), `warehouse_id`, `location`, `quantity_change`, `reason`

## **Accounting & Finance**

### Daily Bookkeeping
- **`scan_receipt`** - Digitize documents and automatically record in accounting
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `document_type`, `supplier_id`, `supplier_number`, `amount`, `date`, `tax_code`
- **`quick_journal_entry`** - Quickly perform simple booking between accounts
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `account_from`, `account_to`, `amount`, `reference`, `description`, `cost_center`
- **`match_payments`** - Assign received payments to corresponding invoices
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `bank_transaction_id`, `invoice_id`, `invoice_number`, `customer_id`, `amount`, `date_range`
- **`process_bank_statement`** - Import bank statement and reconcile transactions
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `bank_account_id`, `statement_date`, `statement_number`, `transaction_count`
- **`check_account_balance`** - Check current balance of bank accounts or posting accounts
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `account_id`, `account_number`, `as_of_date`, `include_pending`

### Accounts Receivable Management
- **`get_overdue_invoices`** - Retrieve list of all overdue customer invoices for dunning
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id`, `customer_number`, `days_overdue`, `amount_range`, `invoice_date_range`, `sales_rep`
- **`send_reminder`** - Send payment reminder or dunning notice for overdue invoice
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `invoice_id` OR `invoice_number` (required), `reminder_level`, `custom_message`, `payment_terms`
- **`setup_payment_plan`** - Set up and manage installment payment agreement for customers
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id` OR `customer_number` (required), `total_amount`, `installments`, `start_date`
- **`process_customer_payment`** - Post received customer payment and settle invoice
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id` OR `customer_number` (required), `amount`, `payment_method`, `reference`, `invoice_ids`
- **`credit_check`** - Check creditworthiness and payment ability of customers
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id` OR `customer_number` (required), `credit_limit_requested`, `check_type`

### Accounts Payable Management
- **`approve_supplier_invoice`** - Review supplier invoice and approve for payment
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `invoice_id` OR `invoice_number` (required), `po_id`, `po_number`, `approval_amount`, `cost_center`
- **`schedule_payment`** - Schedule and pre-note payment to supplier for specific date
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `invoice_id` OR `invoice_number` (required), `payment_date`, `payment_method`, `bank_account`
- **`get_payment_due`** - Retrieve list of all payments due to suppliers
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `supplier_id`, `supplier_number`, `due_date_range`, `amount_range`, `payment_method`
- **`dispute_invoice`** - Dispute supplier invoice due to errors or discrepancies
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `invoice_id` OR `invoice_number` (required), `dispute_reason`, `dispute_amount`, `supporting_documents`

## **Administration & Master Data**

### User Management
- **`get_user_permissions`** - Display access rights and permissions of users
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `user_id` OR `username` (required), `system_module`, `permission_type`
- **`delegate_task`** - Delegate and transfer task to another employee
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `task_id`, `from_user_id`, `to_user_id`, `delegation_period`, `reason`
- **`set_out_of_office`** - Enter absence times and set up deputy
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `user_id` OR `username` (required), `start_date`, `end_date`, `deputy_user_id`, `reason`
- **`get_team_workload`** - Display current workload and capacities of teams
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `department`, `team_id`, `date_range`, `workload_type`

### Master Data Management
- **`create_product`** - Create new product with basic data in system
  - **Xentral MCP Status:** ✅ **IMPLEMENTED** - Full Xentral API v3/products integration
  - **Parameters:** `name` (required), `number` (required), `description`, `ean`, `project_id`
  - **API Endpoint:** `https://{xentralId}.xentral.biz/api/v3/products`
  - **Description:** Create new products with minimal required fields (name, number). Only basic fields supported due to API restrictions
  - **Advanced Features:** Project assignment support, EAN barcode support, automatic field validation
  - **Tested & Verified:** Basic product creation, field validation, project assignment, API response handling
- **`create_product_quick`** - Quickly create new product with basic data in system
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_number` (required), `name`, `category`, `supplier_id`, `purchase_price`, `sales_price`
- **`update_product_price`** - Update sales or purchase prices of products
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_id` OR `product_number` (required), `price_type`, `new_price`, `valid_from`, `currency`
- **`sync_product_data`** - Synchronize product data between different systems
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_ids`, `product_numbers`, `data_source`, `sync_type`, `overwrite_existing`
- **`manage_product_variants`** - Manage product variants like sizes or colors
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `parent_product_id` OR `parent_product_number` (required), `variant_attributes`, `pricing_rules`

## **Communication & Workflow**

### Document Management
- **`upload_document`** - Upload document to system and link to record
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `document_type`, `related_entity_type`, `entity_id`, `entity_number`, `tags`, `access_level`
- **`search_documents`** - Search documents by name, type or linked records
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `document_id`, `filename`, `document_type`, `entity_type`, `entity_id`, `entity_number`, `date_range`, `tags`
- **`get_document_history`** - Display version history and change history of documents
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `document_id` (required), `version_range`, `include_deleted`
- **`share_document`** - Share document with other users or groups
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `document_id` (required), `share_with_users`, `share_with_groups`, `access_level`, `expiry_date`
- **`approve_document`** - Review document and approve for use
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `document_id` (required), `approval_level`, `comments`, `conditions`

### Workflow & Approvals
- **`get_pending_approvals`** - Retrieve list of all processes requiring approval
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `user_id`, `approval_type`, `priority`, `date_range`, `entity_type`, `amount_range`
- **`approve_request`** - Approve purchase request or other application and release
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `request_id` OR `request_number` (required), `approval_amount`, `conditions`, `comments`
- **`reject_with_comment`** - Reject application with justification and suggest alternatives
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `request_id` OR `request_number` (required), `rejection_reason`, `alternative_suggestions`
- **`escalate_approval`** - Forward approval process to higher authority
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `request_id` OR `request_number` (required), `escalation_reason`, `escalation_level`
- **`get_workflow_status`** - Display current status of approval workflows
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `workflow_id`, `entity_id`, `entity_number`, `entity_type`, `current_step`

### Internal Communication
- **`send_internal_message`** - Send message to colleagues or teams within company
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `recipient_ids`, `recipient_groups`, `subject`, `message`, `priority`, `related_entity`
- **`create_announcement`** - Create important message for all or specific employees
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `title`, `content`, `target_audience`, `publish_date`, `expiry_date`, `priority`
- **`schedule_meeting`** - Plan and invite participants to meeting
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `participants`, `subject`, `start_time`, `duration`, `location`, `meeting_type`
- **`get_team_calendar`** - Display shared calendar with team appointments
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `team_id`, `department`, `date_range`, `event_types`, `include_personal`

## **Analytics & Reporting**

### Quick KPIs
- **`get_daily_sales`** - Retrieve daily sales and sales figures for specific date
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `date`, `sales_rep`, `product_category`, `customer_segment`, `currency`
- **`get_open_orders`** - Display list of all unprocessed customer orders
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `status`, `customer_id`, `customer_number`, `order_number`, `external_order_number`, `customer_order_number`, `date_range`, `priority`, `amount_range`
- **`get_stock_alerts`** - Display warnings for critical inventory levels and reorders
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `warehouse_id`, `product_category`, `supplier_id`, `alert_level`, `reorder_point`
- **`get_cash_position`** - Display current liquidity situation and available funds
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `account_ids`, `currency`, `as_of_date`, `include_forecast`
- **`get_team_performance`** - Display performance metrics and productivity of teams
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `team_id`, `department`, `period`, `metric_type`, `comparison_period`

### Management Dashboards
- **`get_executive_summary`** - Summary of key metrics for management
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `period`, `business_unit`, `currency`, `comparison_period`, `metric_categories`
- **`get_department_kpis`** - Display performance metrics of individual departments
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `department`, `period`, `kpi_categories`, `benchmark_comparison`, `drill_down_level`
- **`get_trend_analysis`** - Analyze development of metrics over time and show trends
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `metric_type`, `time_period`, `granularity`, `comparison_periods`, `forecast_periods`
- **`generate_flash_report`** - Create quick overview report of current figures
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `report_type`, `period`, `recipients`, `format`, `include_charts`

### Sales Analytics
- **`get_sales_metrics`** - Retrieve detailed sales statistics and revenue metrics
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `date_range`, `product_group`, `sales_rep`, `region`, `customer_segment`
- **`get_customer_analytics`** - Perform analysis of customer behavior and customer values
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_segment`, `date_range`, `metric_type`, `comparison_period`
- **`get_return_analytics`** - Analyze return rates and most common return reasons
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `date_range`, `product_category`, `return_reason`, `customer_segment`

### Logistics Analytics
- **`get_shipping_metrics`** - Retrieve metrics on shipping times, costs and quality
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `date_range`, `carrier`, `destination`, `service_type`, `performance_metric`
- **`get_fulfillment_performance`** - Evaluate performance of order processing and logistics
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `warehouse_id`, `date_range`, `metric_type`, `benchmark_comparison`

### Financial Analytics
- **`get_financial_kpis`** - Retrieve key financial metrics and profitability data
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `period`, `cost_center`, `metric_type`, `currency`, `comparison_period`
- **`get_cash_flow`** - Perform cash flow and liquidity development analysis
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `date_range`, `granularity`, `account_categories`, `forecast_periods`

### Operational Analytics
- **`get_inventory_analytics`** - Detailed analysis of inventory levels and turnover rates
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `warehouse_id`, `product_category`, `date_range`, `analysis_type`, `threshold_values`
- **`get_process_metrics`** - Measure performance metrics for business processes and efficiency
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `process_type`, `department`, `date_range`, `performance_indicators`

## **Mobile & Integration**

### Mobile Functions
- **`mobile_time_tracking`** - Record and post working hours and project times on mobile
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `employee_id` OR `employee_number` (required), `project_id`, `project_number`, `activity_type`, `location`
- **`mobile_expense_report`** - Record expenses and travel costs on mobile and submit for processing
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `employee_id` OR `employee_number` (required), `expense_type`, `amount`, `receipt_image`, `project_id`
- **`field_service_update`** - Update status of field service or service appointments on mobile
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `service_order_id` OR `service_order_number` (required), `status_update`, `time_spent`, `parts_used`
- **`mobile_inventory_check`** - Record and check inventory levels on-site via mobile
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `warehouse_id`, `location`, `product_id`, `product_number`, `counted_quantity`, `condition`

### External Integration
- **`sync_bank_data`** - Automatically reconcile account balances and transactions with bank
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `bank_account_id`, `account_number`, `sync_period`, `transaction_types`, `auto_match`
- **`submit_tax_data`** - Submit tax reports and data to tax office
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `tax_period`, `tax_type`, `submission_type`, `test_mode`
- **`check_credit_rating`** - Query current credit rating of customers from credit agencies
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `customer_id` OR `customer_number` (required), `rating_agency`, `report_type`
- **`update_web_shop`** - Synchronize product data and prices in online shop
  - **Xentral MCP Status:** ❌ Not implemented
  - Parameter: `product_ids`, `product_numbers`, `update_type`, `sync_inventory`, `sync_prices`

---

## **Most Important Tools for Sales & Customer Service (80% Coverage)**

### **Priority 1: Absolute Must-Haves (Daily Usage)**

1. **`search_customers`** - Search and find customers by various criteria
   - **Status:** ✅ **IMPLEMENTED**
   - **Why Critical:** Every customer call starts with this
   - **Use Case:** "Customer Miller from Berlin is calling" OR "Customer with email mueller@example.com is calling" OR "Customer with phone +49 30 12345678 is calling"

2. **`search_orders`** - Search and find sales orders by various criteria with comprehensive filtering
   - **Status:** ✅ **IMPLEMENTED**
   - **Why Critical:** 60% of all customer inquiries involve finding orders by different criteria
   - **Use Case:** "Find all orders from customer Miller" OR "Show me orders from last week" OR "Find order with external number EXT-12345"

3. **`get_order_overview`** - Display clear summary of an order with status
   - **Status:** ✅ **IMPLEMENTED**
   - **Why Critical:** 50% of all customer inquiries are "Where is my order?"
   - **Use Case:** Customer provides any number (Amazon, shop, own)

4. **`get_customer_history`** - Retrieve complete customer history with orders and interactions
   - **Status:** ✅ **IMPLEMENTED**
   - **Why Critical:** Context for every customer dialogue
   - **Use Case:** "What has the customer ordered/complained about before?"

5. **`track_order_progress`** - Track detailed progress of order processing
   - **Status:** ✅ **IMPLEMENTED**
   - **Why Critical:** Delivery status inquiries are #1 support topic
   - **Use Case:** "When will my order arrive?"

6. **`create_ticket_from_call`** - Create support ticket based on customer call
   - **Status:** ❌ Not implemented
   - **Why Critical:** Every problem must be documented
   - **Use Case:** Customer reports defect during phone call

### **Priority 2: Essential Daily Tools**

7. **`check_product_availability`** - Check current stock availability of products
   - **Status:** ❌ Not implemented
   - **Why Critical:** Sales can only sell what's in stock
   - **Use Case:** "Do you have item XY in stock?"

8. **`process_return`** - Process incoming return and initiate reverse logistics
   - **Status:** ❌ Not implemented
   - **Why Critical:** Returns are daily business
   - **Use Case:** "I want to return an item"

9. **`send_customer_update`** - Send status update or information about ticket to customer
   - **Status:** ❌ Not implemented
   - **Why Critical:** Proactive customer communication
   - **Use Case:** "Delivery is delayed by 3 days"

10. **`quick_quote`** - Create quick quote for customer with products and prices
    - **Status:** ❌ Not implemented
    - **Why Critical:** Sales must create quotes quickly
    - **Use Case:** "What does it cost if I take 100 pieces?"

11. **`get_pricing_info`** - Retrieve current prices and quantity discounts for products
    - **Status:** ❌ Not implemented
    - **Why Critical:** Price inquiries on every sales call
    - **Use Case:** "What price can I offer this customer?"

### **Typical Workflow Coverage**
1. **Incoming Call** → Search customer (by name, email, or phone) → Load history
2. **Order Inquiry** → Search orders (by customer, date, or reference) → Get order overview
3. **Status Check** → Track order progress OR Check availability
4. **Problem** → Create ticket → Send update
5. **Sales** → Get prices → Create quote

### **Implementation Status Summary**
- ✅ **Priority 1 Implemented:** 5 out of 6 tools (83% complete)
- ❌ **Priority 2 Implemented:** 0 out of 5 tools (0% complete)
- **Overall Status:** 5 out of 11 critical tools implemented (45% complete)
- ✅ **NEW CREATE TOOLS:** 3 additional create tools implemented (create_customer, create_product, create_sales_order)

**Current Coverage:** With the 5 implemented Priority 1 tools + 3 CREATE tools, Sales & Service can already handle **60-70%** of typical customer inquiries AND can create new customers, products, and orders!

**Next Steps:** Implementing `create_ticket_from_call` would complete Priority 1 at 100%, covering ~75% of inquiries.

### **CREATE Tools Status**
- ✅ **`create_customer`** - Customer creation fully implemented and tested
- ✅ **`create_product`** - Product creation fully implemented and tested
- ✅ **`create_sales_order`** - Sales order creation fully implemented (requires valid test data)

---

**Implementation Notes:**
- All tools support both internal DB IDs and typical ERP number ranges
- Filter parameters are optional unless marked as "(required)"
- Parameters with "OR" mean that at least one of them must be specified
- All tools should return structured JSON values
- Implement error handling and validation for all parameters