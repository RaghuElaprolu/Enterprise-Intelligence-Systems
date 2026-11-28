from sap_agent.retrieval import SchemaRetriever
count=SchemaRetriever().index_documents()
print(f"Indexed {count} SAP-style schema documents")
