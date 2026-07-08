"""
Author: L. Saetta
Date last modified: 2026-07-08
License: MIT
Description: Hard-coded fake order-management schema and rows for the MCP demo.
"""

from typing import Any

DATABASE_NAME = "sample_order_management"
SCHEMA_VERSION = "1.0"
DATABASE_DESCRIPTION = (
    "Fake order-management schema used by the OCI MCP Blueprint sample server."
)
SAMPLE_DATA_NOTE = (
    "This schema and all returned rows are fake, hard-coded sample data. "
    "They are provided only to demonstrate MCP tool implementation patterns."
)

COLUMNS: dict[str, list[dict[str, Any]]] = {
    "customers": [
        {
            "name": "customer_id",
            "type": "string",
            "nullable": False,
            "description": "Stable customer identifier.",
        },
        {
            "name": "customer_name",
            "type": "string",
            "nullable": False,
            "description": "Display name of the customer.",
        },
        {
            "name": "segment",
            "type": "string",
            "nullable": False,
            "description": "Commercial segment used for reporting.",
        },
        {
            "name": "country",
            "type": "string",
            "nullable": False,
            "description": "Customer billing country.",
        },
    ],
    "products": [
        {
            "name": "product_id",
            "type": "string",
            "nullable": False,
            "description": "Stable product identifier.",
        },
        {
            "name": "product_name",
            "type": "string",
            "nullable": False,
            "description": "Display name of the product.",
        },
        {
            "name": "category",
            "type": "string",
            "nullable": False,
            "description": "Product category.",
        },
        {
            "name": "unit_price",
            "type": "number",
            "nullable": False,
            "description": "Simulated list price in EUR.",
        },
    ],
    "orders": [
        {
            "name": "order_id",
            "type": "string",
            "nullable": False,
            "description": "Stable order identifier.",
        },
        {
            "name": "customer_id",
            "type": "string",
            "nullable": False,
            "description": "Customer that placed the order.",
        },
        {
            "name": "customer_name",
            "type": "string",
            "nullable": False,
            "description": "Denormalized customer name for easy demos.",
        },
        {
            "name": "status",
            "type": "string",
            "nullable": False,
            "description": "Simulated order lifecycle status.",
        },
        {
            "name": "total_amount",
            "type": "number",
            "nullable": False,
            "description": "Simulated order total in EUR.",
        },
    ],
    "order_items": [
        {
            "name": "order_item_id",
            "type": "string",
            "nullable": False,
            "description": "Stable order line identifier.",
        },
        {
            "name": "order_id",
            "type": "string",
            "nullable": False,
            "description": "Parent order identifier.",
        },
        {
            "name": "product_id",
            "type": "string",
            "nullable": False,
            "description": "Product sold on the order line.",
        },
        {
            "name": "quantity",
            "type": "integer",
            "nullable": False,
            "description": "Simulated quantity ordered.",
        },
        {
            "name": "line_amount",
            "type": "number",
            "nullable": False,
            "description": "Simulated line amount in EUR.",
        },
    ],
}

SAMPLE_ROWS: dict[str, list[dict[str, Any]]] = {
    "customers": [
        {
            "customer_id": "CUST-001",
            "customer_name": "Acme Manufacturing",
            "segment": "enterprise",
            "country": "Italy",
        },
        {
            "customer_id": "CUST-002",
            "customer_name": "Northwind Retail",
            "segment": "mid-market",
            "country": "Germany",
        },
        {
            "customer_id": "CUST-003",
            "customer_name": "Helios Logistics",
            "segment": "enterprise",
            "country": "Spain",
        },
    ],
    "products": [
        {
            "product_id": "PROD-001",
            "product_name": "Cloud Integration Package",
            "category": "software",
            "unit_price": 1200.0,
        },
        {
            "product_id": "PROD-002",
            "product_name": "Support Subscription",
            "category": "service",
            "unit_price": 450.0,
        },
        {
            "product_id": "PROD-003",
            "product_name": "Analytics Connector",
            "category": "software",
            "unit_price": 800.0,
        },
    ],
    "orders": [
        {
            "order_id": "ORD-1001",
            "customer_id": "CUST-001",
            "customer_name": "Acme Manufacturing",
            "status": "shipped",
            "total_amount": 1650.0,
        },
        {
            "order_id": "ORD-1002",
            "customer_id": "CUST-002",
            "customer_name": "Northwind Retail",
            "status": "processing",
            "total_amount": 800.0,
        },
        {
            "order_id": "ORD-1003",
            "customer_id": "CUST-003",
            "customer_name": "Helios Logistics",
            "status": "cancelled",
            "total_amount": 0.0,
        },
        {
            "order_id": "ORD-1004",
            "customer_id": "CUST-001",
            "customer_name": "Acme Manufacturing",
            "status": "shipped",
            "total_amount": 2450.0,
        },
    ],
    "order_items": [
        {
            "order_item_id": "ITEM-001",
            "order_id": "ORD-1001",
            "product_id": "PROD-001",
            "quantity": 1,
            "line_amount": 1200.0,
        },
        {
            "order_item_id": "ITEM-002",
            "order_id": "ORD-1001",
            "product_id": "PROD-002",
            "quantity": 1,
            "line_amount": 450.0,
        },
        {
            "order_item_id": "ITEM-003",
            "order_id": "ORD-1002",
            "product_id": "PROD-003",
            "quantity": 1,
            "line_amount": 800.0,
        },
    ],
}

RELATIONSHIPS: list[dict[str, str]] = [
    {
        "from_table": "orders",
        "from_column": "customer_id",
        "to_table": "customers",
        "to_column": "customer_id",
    },
    {
        "from_table": "order_items",
        "from_column": "order_id",
        "to_table": "orders",
        "to_column": "order_id",
    },
    {
        "from_table": "order_items",
        "from_column": "product_id",
        "to_table": "products",
        "to_column": "product_id",
    },
]

TABLES: dict[str, dict[str, Any]] = {
    "customers": {
        "name": "customers",
        "description": "Fake customer master data.",
        "columns": COLUMNS["customers"],
        "primary_key": ["customer_id"],
        "foreign_keys": [],
    },
    "products": {
        "name": "products",
        "description": "Fake product catalog data.",
        "columns": COLUMNS["products"],
        "primary_key": ["product_id"],
        "foreign_keys": [],
    },
    "orders": {
        "name": "orders",
        "description": "Fake customer order header data.",
        "columns": COLUMNS["orders"],
        "primary_key": ["order_id"],
        "foreign_keys": [
            {
                "column": "customer_id",
                "references_table": "customers",
                "references_column": "customer_id",
            }
        ],
    },
    "order_items": {
        "name": "order_items",
        "description": "Fake order line data.",
        "columns": COLUMNS["order_items"],
        "primary_key": ["order_item_id"],
        "foreign_keys": [
            {
                "column": "order_id",
                "references_table": "orders",
                "references_column": "order_id",
            },
            {
                "column": "product_id",
                "references_table": "products",
                "references_column": "product_id",
            },
        ],
    },
}
