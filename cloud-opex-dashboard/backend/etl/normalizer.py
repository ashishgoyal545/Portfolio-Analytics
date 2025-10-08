import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from .. import models, schemas
from .aws_parser import parse_aws_cur
from .azure_parser import parse_azure_cost_management
from .gcp_parser import parse_gcp_billing
from typing import Dict, Any, Callable

def get_parser(provider_name: str) -> Callable[[str], pd.DataFrame]:
    """Returns the appropriate parser function based on provider name."""
    if provider_name == 'aws':
        return parse_aws_cur
    elif provider_name == 'azure':
        return parse_azure_cost_management
    elif provider_name == 'gcp':
        return parse_gcp_billing
    else:
        raise ValueError(f"Unsupported provider: {provider_name}")

def normalize_and_store_data(file_path: str, provider_name: str, db: Session):
    """
    Normalizes data from a given CSV file and stores it in the database.
    Handles creation of new providers, accounts, services, and resources.
    """
    parser = get_parser(provider_name)
    df = parser(file_path)

    # Deduplication (simple example, can be enhanced)
    # For now, we'll assume that a combination of date, provider, account, service, resource, usage_type, cost
    # can identify a unique cost line for deduplication purposes.
    # A more robust solution might involve a hash of the original line item ID if available and unique.
    df['dedup_hash'] = df.apply(lambda row: hash(f"{row['date']}-{row['provider_name']}-{row['account_external_id']}-{row['service_name']}-{row['resource_external_id']}-{row['usage_type']}-{row['cost']}"), axis=1)
    df.drop_duplicates(subset=['dedup_hash'], inplace=True)

    # Process data in chunks for large files
    chunk_size = 5000
    for start in range(0, len(df), chunk_size):
        chunk_df = df.iloc[start:start + chunk_size]
        process_chunk(chunk_df, db)
        db.commit() # Commit after each chunk

def process_chunk(chunk_df: pd.DataFrame, db: Session):
    """Processes a chunk of the standardized DataFrame and stores it in the DB."""
    # Cache for existing entities to reduce DB queries
    provider_cache = {p.name: p for p in db.query(models.Provider).all()}
    account_cache = {(a.provider_id, a.external_id): a for a in db.query(models.Account).all()}
    service_cache = {(s.provider_id, s.name): s for s in db.query(models.Service).all()}
    resource_cache = {(r.account_id, r.service_id, r.resource_id): r for r in db.query(models.Resource).all()}

    cost_lines_to_create = []

    for _, row in chunk_df.iterrows():
        # 1. Get or create Provider
        provider = provider_cache.get(row['provider_name'])
        if not provider:
            provider = models.Provider(name=row['provider_name'])
            db.add(provider)
            db.flush() # Flush to get the ID
            provider_cache[provider.name] = provider

        # 2. Get or create Account
        account_key = (provider.id, row['account_external_id'])
        account = account_cache.get(account_key)
        if not account:
            account = models.Account(
                provider_id=provider.id,
                external_id=row['account_external_id'],
                name=row['account_external_id'] # Use external_id as name if no better name is available
            )
            db.add(account)
            db.flush()
            account_cache[account_key] = account

        # 3. Get or create Service
        service_key = (provider.id, row['service_name'])
        service = service_cache.get(service_key)
        if not service:
            service = models.Service(
                provider_id=provider.id,
                name=row['service_name']
            )
            db.add(service)
            db.flush()
            service_cache[service_key] = service

        # 4. Get or create Resource (if resource_external_id is present)
        resource = None
        if pd.notna(row['resource_external_id']):
            resource_key = (account.id, service.id, row['resource_external_id'])
            resource = resource_cache.get(resource_key)
            if not resource:
                resource = models.Resource(
                    account_id=account.id,
                    service_id=service.id,
                    resource_id=row['resource_external_id'],
                    tags=row['tags']
                )
                db.add(resource)
                db.flush()
                resource_cache[resource_key] = resource

        # 5. Create CostLine
        cost_line = models.CostLine(
            date=row['date'],
            provider_id=provider.id,
            account_id=account.id,
            service_id=service.id,
            resource_id=resource.id if resource else None,
            usage_type=row['usage_type'],
            quantity=row['quantity'],
            unit=row['unit'],
            cost=row['cost'],
            currency=row['currency'],
            tags=row['tags']
        )
        cost_lines_to_create.append(cost_line)

    db.bulk_save_objects(cost_lines_to_create)

if __name__ == "__main__":
    from ..database import SessionLocal, engine, Base
    import os

    # Ensure tables are created for local testing
    Base.metadata.create_all(bind=engine)

    # Create dummy CSVs for testing
    aws_dummy_data = {
        'bill/BillingPeriodStart': ['2024-01-01', '2024-01-01'],
        'bill/BillingPeriodEnd': ['2024-01-31', '2024-01-31'],
        'lineItem/UsageStartDate': ['2024-01-05 00:00:00', '2024-01-06 12:30:00'],
        'lineItem/ProductCode': ['AmazonEC2', 'AmazonS3'],
        'lineItem/UsageType': ['USW2-BoxUsage:m5.2xlarge', 'USW2-Storage:Standard'],
        'lineItem/ResourceId': ['i-123', 's3-bucket-xyz'],
        'identity/LineItemId': ['li-abc', 'li-def'],
        'lineItem/BlendedCost': [12.34, 0.50],
        'product/region': ['us-west-2', 'us-west-2'],
        'resourceTags/user:app': ['checkout', 'data-lake']
    }
    aws_df = pd.DataFrame(aws_dummy_data)
    aws_df.to_csv("aws_sample.csv", index=False)

    azure_dummy_data = {
        'SubscriptionId': ['sub-123', 'sub-123'],
        'UsageDate': ['2024-01-05', '2024-01-06'],
        'ProductName': ['Virtual Machines', 'Storage'],
        'MeterCategory': ['Compute', 'Storage'],
        'ResourceGroup': ['rg-core', 'rg-data'],
        'ResourceId': ['/subs/.../vm123', '/subs/.../storage456'],
        'Quantity': [10, 50],
        'UnitOfMeasure': ['Hours', 'GB-Month'],
        'CostInBillingCurrency': [8.90, 1.20],
        'Location': ['westus2', 'eastus'],
        'Tag_app': ['checkout', 'data-lake']
    }
    azure_df = pd.DataFrame(azure_dummy_data)
    azure_df.to_csv("azure_sample.csv", index=False)

    gcp_dummy_data = {
        'project.id': ['proj-abc', 'proj-abc'],
        'service.description': ['Compute Engine', 'Cloud Storage'],
        'sku.description': ['N2 Standard', 'Standard Storage'],
        'usage_start_time': ['2024-01-05T00:00:00Z', '2024-01-06T12:00:00Z'],
        'usage.amount': [5, 100],
        'usage.unit': ['hours', 'GB-month'],
        'resource.name': ['vm-1', 'bucket-1'],
        'cost': [7.80, 2.50],
        'location.region': ['us-west2', 'us-central1'],
        'labels.app': ['checkout', 'data-lake']
    }
    gcp_df = pd.DataFrame(gcp_dummy_data)
    gcp_df.to_csv("gcp_sample.csv", index=False)

    db = SessionLocal()
    try:
        print("Processing AWS sample data...")
        normalize_and_store_data("aws_sample.csv", "aws", db)
        print("Processing Azure sample data...")
        normalize_and_store_data("azure_sample.csv", "azure", db)
        print("Processing GCP sample data...")
        normalize_and_store_data("gcp_sample.csv", "gcp", db)
        print("Data normalization and storage complete.")

        # Verify data
        print("\nVerifying data:")
        print(f"Providers: {db.query(models.Provider).count()}")
        print(f"Accounts: {db.query(models.Account).count()}")
        print(f"Services: {db.query(models.Service).count()}")
        print(f"Resources: {db.query(models.Resource).count()}")
        print(f"CostLines: {db.query(models.CostLine).count()}")

    except Exception as e:
        db.rollback()
        print(f"An error occurred: {e}")
    finally:
        db.close()
        # Clean up dummy CSVs
        os.remove("aws_sample.csv")
        os.remove("azure_sample.csv")
        os.remove("gcp_sample.csv")
        # Clean up local SQLite DB for testing
        if os.path.exists("./sql_app.db"):
            os.remove("./sql_app.db")
