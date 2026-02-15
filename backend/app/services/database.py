"""
Azure Cosmos DB Client for Demand Prototype Application

This module provides a singleton CosmosDBClient class that manages all
database operations for the application using Azure Cosmos DB.
"""

import os
import time
from typing import Optional, List, Dict, Any
from azure.cosmos import CosmosClient, exceptions

class CosmosDBClient:
    """
    Singleton client for Azure Cosmos DB operations.

    Provides CRUD methods for all containers: orgs, portfolios, records,
    reports, analysis, sources, reporttypes.

    Uses lazy initialization to avoid cold start penalties in Azure Functions.
    Implements caching for reference data (sources, report types).
    """

    _instance = None
    _initialized = False

    def __new__(cls):
        """Singleton pattern - only one instance exists."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """Lazy initialization - connection established on first use."""
        if self._initialized:
            return

        # Connection details from .env
        endpoint = os.environ.get("AZURE_COSMOS_ENDPOINT")
        key = os.environ.get("AZURE_COSMOS_KEY")
        # Note: typo in .env variable name (COMOS instead of COSMOS)
        database_name = os.environ.get("AZURE_COMOS_DATABASE_NAME")

        if not all([endpoint, key, database_name]):
            raise ValueError("Missing required Cosmos DB environment variables")

        # Initialize client and database
        self._client = CosmosClient(endpoint, credential=key)
        self._database = self._client.get_database_client(database_name)

        # Cache for reference data (sources, report types)
        self._sources_cache = None
        self._sources_cache_time = None
        self._report_types_cache = None
        self._report_types_cache_time = None
        self._cache_ttl = 300  # 5 minutes

        self._initialized = True

    def _get_container(self, container_name: str):
        """Get container client for specified container."""
        return self._database.get_container_client(container_name)

    # ============== ORG OPERATIONS ==============

    def create_org(self, org_id: str) -> bool:
        """
        Create a new organization document.

        Args:
            org_id: UUID string for the organization

        Returns:
            True if created successfully

        Raises:
            Exception: If creation fails due to system error
        """
        try:
            container = self._get_container("orgs")
            container.upsert_item({
                "id": org_id,
                "type": "organization"
            })
            return True
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to create org: {e.message}")

    def org_exists(self, org_id: str) -> bool:
        """
        Check if an organization exists.

        Args:
            org_id: UUID string for the organization

        Returns:
            True if exists, False otherwise

        Raises:
            Exception: If check fails due to system error
        """
        try:
            container = self._get_container("orgs")
            container.read_item(item=org_id, partition_key=org_id)
            return True
        except exceptions.CosmosResourceNotFoundError:
            return False
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to check org existence: {e.message}")

    # ============== PORTFOLIO OPERATIONS ==============

    def create_portfolio(self, portfolio_id: str, org_id: str, records: List[str] = None) -> bool:
        """
        Create a new portfolio document.

        Args:
            portfolio_id: UUID string for the portfolio
            org_id: UUID string for the organization
            records: Optional list of record UUIDs

        Returns:
            True if created successfully

        Raises:
            Exception: If creation fails due to system error
        """
        try:
            container = self._get_container("portfolios")
            container.upsert_item({
                "id": portfolio_id,
                "org_uuid": org_id,
                "records": records or [],
                "doc_type": "portfolio"
            })
            return True
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to create portfolio: {e.message}")

    def get_portfolio(self, portfolio_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a portfolio by ID.

        Args:
            portfolio_id: UUID string for the portfolio

        Returns:
            Portfolio dict if found, None if not found

        Raises:
            Exception: If retrieval fails due to system error
        """
        try:
            container = self._get_container("portfolios")
            item = container.read_item(item=portfolio_id, partition_key=portfolio_id)
            return item
        except exceptions.CosmosResourceNotFoundError:
            return None
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to get portfolio: {e.message}")

    def update_portfolio(self, portfolio_id: str, updated_data: Dict[str, Any]) -> bool:
        """
        Update a portfolio document (typically to append records).

        Args:
            portfolio_id: UUID string for the portfolio
            updated_data: Complete document with modifications

        Returns:
            True if updated successfully

        Raises:
            Exception: If update fails due to system error
        """
        try:
            container = self._get_container("portfolios")
            # Ensure id is present
            updated_data["id"] = portfolio_id
            container.upsert_item(updated_data)
            return True
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to update portfolio: {e.message}")

    def portfolio_exists(self, portfolio_id: str) -> bool:
        """
        Check if a portfolio exists.

        Args:
            portfolio_id: UUID string for the portfolio

        Returns:
            True if exists, False otherwise

        Raises:
            Exception: If check fails due to system error
        """
        try:
            container = self._get_container("portfolios")
            container.read_item(item=portfolio_id, partition_key=portfolio_id)
            return True
        except exceptions.CosmosResourceNotFoundError:
            return False
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to check portfolio existence: {e.message}")

    # ============== RECORD OPERATIONS ==============

    def create_record(self, record_id: str, record_data: Dict[str, Any]) -> bool:
        """
        Create a new record document.

        Args:
            record_id: UUID string for the record
            record_data: Dict containing title, summary, metadata, uuid

        Returns:
            True if created successfully

        Raises:
            Exception: If creation fails due to system error
        """
        try:
            container = self._get_container("records")
            doc = record_data.copy()
            doc["id"] = record_id
            doc["doc_type"] = "record"
            container.upsert_item(doc)
            return True
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to create record: {e.message}")

    def get_record(self, record_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a single record by ID.

        Args:
            record_id: UUID string for the record

        Returns:
            Record dict if found, None if not found

        Raises:
            Exception: If retrieval fails due to system error
        """
        try:
            container = self._get_container("records")
            item = container.read_item(item=record_id, partition_key=record_id)
            return item
        except exceptions.CosmosResourceNotFoundError:
            return None
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to get record: {e.message}")

    def get_records_by_ids(self, record_ids: List[str]) -> List[Dict[str, Any]]:
        """
        Retrieve multiple records by their IDs.

        Args:
            record_ids: List of UUID strings for records

        Returns:
            List of record dicts (empty list if none found)
            Skips records that don't exist rather than raising error

        Raises:
            Exception: If retrieval fails due to system error
        """
        records = []
        container = self._get_container("records")

        for record_id in record_ids:
            try:
                item = container.read_item(item=record_id, partition_key=record_id)
                records.append(item)
            except exceptions.CosmosResourceNotFoundError:
                # Skip missing records
                continue
            except exceptions.CosmosHttpResponseError as e:
                raise Exception(f"Failed to get record {record_id}: {e.message}")

        return records

    # ============== ANALYSIS OPERATIONS ==============

    def create_analysis(self, analysis_id: str, analysis_data: Dict[str, Any]) -> bool:
        """
        Create a new analysis document.

        Args:
            analysis_id: UUID string for the analysis
            analysis_data: Dict containing status, org_uuid, portfolio_uuid, sources, analysis_results

        Returns:
            True if created successfully

        Raises:
            Exception: If creation fails due to system error
        """
        try:
            container = self._get_container("analysis")
            doc = analysis_data.copy()
            doc["id"] = analysis_id
            doc["doc_type"] = "analysis"
            container.upsert_item(doc)
            return True
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to create analysis: {e.message}")

    def get_analysis(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve an analysis by ID.

        Args:
            analysis_id: UUID string for the analysis

        Returns:
            Analysis dict if found, None if not found

        Raises:
            Exception: If retrieval fails due to system error
        """
        try:
            container = self._get_container("analysis")
            item = container.read_item(item=analysis_id, partition_key=analysis_id)
            return item
        except exceptions.CosmosResourceNotFoundError:
            return None
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to get analysis: {e.message}")

    def analysis_exists(self, analysis_id: str) -> bool:
        """
        Check if an analysis exists.

        Args:
            analysis_id: UUID string for the analysis

        Returns:
            True if exists, False otherwise

        Raises:
            Exception: If check fails due to system error
        """
        try:
            container = self._get_container("analysis")
            container.read_item(item=analysis_id, partition_key=analysis_id)
            return True
        except exceptions.CosmosResourceNotFoundError:
            return False
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to check analysis existence: {e.message}")

    def update_analysis(self, analysis_id: str, updated_data: Dict[str, Any]) -> bool:
        """
        Update an analysis document (typically to add results and update status).

        Args:
            analysis_id: UUID string for the analysis
            updated_data: Complete document with modifications

        Returns:
            True if updated successfully

        Raises:
            Exception: If update fails due to system error
        """
        try:
            container = self._get_container("analysis")
            # Ensure id is present
            updated_data["id"] = analysis_id
            container.upsert_item(updated_data)
            return True
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to update analysis: {e.message}")


    # ============== REPORT OPERATIONS ==============

    def create_report(self, report_id: str, report_data: Dict[str, Any]) -> bool:
        """
        Create a new report document.

        Args:
            report_id: UUID string for the report
            report_data: Dict containing status, org_uuid, analysis_uuid, report_type, report

        Returns:
            True if created successfully

        Raises:
            Exception: If creation fails due to system error
        """
        try:
            container = self._get_container("reports")
            doc = report_data.copy()
            doc["id"] = report_id
            doc["doc_type"] = "report"
            container.upsert_item(doc)
            return True
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to create report: {e.message}")

    def get_report(self, report_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a report by ID.

        Args:
            report_id: UUID string for the report

        Returns:
            Report dict if found, None if not found

        Raises:
            Exception: If retrieval fails due to system error
        """
        try:
            container = self._get_container("reports")
            item = container.read_item(item=report_id, partition_key=report_id)
            return item
        except exceptions.CosmosResourceNotFoundError:
            return None
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to get report: {e.message}")

    def report_exists(self, report_id: str) -> bool:
        """
        Check if a report exists.

        Args:
            report_id: UUID string for the report

        Returns:
            True if exists, False otherwise

        Raises:
            Exception: If check fails due to system error
        """
        try:
            container = self._get_container("reports")
            container.read_item(item=report_id, partition_key=report_id)
            return True
        except exceptions.CosmosResourceNotFoundError:
            return False
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to check report existence: {e.message}")

    # ============== SOURCES OPERATIONS ==============

    def get_all_sources(self) -> List[Dict[str, Any]]:
        """
        Retrieve all demand sources.

        Uses in-memory cache with 5-minute TTL for performance.

        Returns:
            List of source dicts with structure: {uuid, name, metadata}

        Raises:
            Exception: If retrieval fails due to system error
        """
        # Check cache
        if self._sources_cache and self._sources_cache_time:
            if time.time() - self._sources_cache_time < self._cache_ttl:
                return self._sources_cache

        # Fetch from DB
        try:
            container = self._get_container("sources")
            query = "SELECT * FROM c"
            items = list(container.query_items(query=query, enable_cross_partition_query=True))

            # Transform to expected format: list of {uuid, name, metadata}
            sources = []
            for item in items:
                sources.append({
                    "uuid": item["id"],
                    "name": item.get("name", ""),
                    "metadata": item.get("metadata", {})
                })

            # Update cache
            self._sources_cache = sources
            self._sources_cache_time = time.time()

            return sources
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to get sources: {e.message}")

    # ============== REPORT TYPES OPERATIONS ==============

    def get_all_report_types(self) -> List[str]:
        """
        Retrieve all report types.

        Uses in-memory cache with 5-minute TTL for performance.

        Returns:
            List of report type names: ["Executive", "Detailed"]

        Raises:
            Exception: If retrieval fails due to system error
        """
        # Check cache
        if self._report_types_cache and self._report_types_cache_time:
            if time.time() - self._report_types_cache_time < self._cache_ttl:
                return self._report_types_cache

        # Fetch from DB
        try:
            container = self._get_container("reporttypes")
            query = "SELECT * FROM c"
            items = list(container.query_items(query=query, enable_cross_partition_query=True))

            # Extract names only
            report_types = [item.get("name", "") for item in items]

            # Update cache
            self._report_types_cache = report_types
            self._report_types_cache_time = time.time()

            return report_types
        except exceptions.CosmosHttpResponseError as e:
            raise Exception(f"Failed to get report types: {e.message}")


# EOF
