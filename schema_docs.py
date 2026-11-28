"""Curated schema notes for a small SAP-inspired demo schema."""
SCHEMA_DOCUMENTS = [
    {
        "id": "vbak",
        "text": "Table VBAK is the sales document header. VBELN is the sales document number. KUNNR is the customer number. AUART is the sales document type. VKORG is the sales organization. ERDAT is the creation date.",
        "metadata": {"table": "VBAK", "domain": "sales", "kind": "table"}
    },
    {
        "id": "vbap",
        "text": "Table VBAP is the sales document item. VBELN is the sales document number and joins to VBAK.VBELN. POSNR is the item number. MATNR is the material number. KWMENG is the order quantity. NETWR is the net item value.",
        "metadata": {"table": "VBAP", "domain": "sales", "kind": "table"}
    },
    {
        "id": "kna1",
        "text": "Table KNA1 is the customer master. KUNNR is the customer number. NAME1 is the customer name. LAND1 is the country key.",
        "metadata": {"table": "KNA1", "domain": "master-data", "kind": "table"}
    },
    {
        "id": "mara",
        "text": "Table MARA is the general material master. MATNR is the material number. MTART is the material type. MATKL is the material group.",
        "metadata": {"table": "MARA", "domain": "master-data", "kind": "table"}
    },
    {
        "id": "join_sales",
        "text": "Sales header and item relationship: VBAK.VBELN = VBAP.VBELN. Customer relationship: VBAK.KUNNR = KNA1.KUNNR. Material relationship: VBAP.MATNR = MARA.MATNR.",
        "metadata": {"table": "VBAK", "domain": "joins", "kind": "relationship"}
    },
    {
        "id": "business_semantics",
        "text": "For total sales value by customer, sum VBAP.NETWR and group by KNA1.KUNNR and KNA1.NAME1. Join VBAK to VBAP by VBELN and KNA1 by KUNNR. For order count, count distinct VBAK.VBELN.",
        "metadata": {"table": "VBAK", "domain": "business-semantics", "kind": "metric"}
    }
]
