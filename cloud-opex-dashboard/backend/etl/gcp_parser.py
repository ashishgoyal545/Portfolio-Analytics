import pandas as pd
from datetime import datetime
from typing import Dict, Any

def parse_gcp_billing(file_path: str) -> pd.DataFrame:
    """
    Parses a GCP Billing export CSV file into a standardized DataFrame.
    Expected columns:
    project.id,service.description,sku.description,usage_start_time,
    usage.amount,usage.unit,resource.name,cost,location.region,labels.app
    """
    df = pd.read_csv(file_path)

    # Rename columns to a standardized format
    df = df.rename(columns={
        'project.id': 'project_id',
        'service.description': 'service_description',
        'sku.description': 'sku_description',
        'usage_start_time': 'usage_start_time',
        'usage.amount': 'quantity',
        'usage.unit': 'unit',
        'resource.name': 'resource_name',
        'cost': 'cost',
        'location.region': 'region',
        'labels.app': 'app_tag'
    })

    # Convert date columns to datetime objects
    df['usage_start_time'] = pd.to_datetime(df['usage_start_time'])
    df['date'] = df['usage_start_time'].dt.normalize() # Use normalized date for daily aggregation

    # Add provider information
    df['provider_name'] = 'gcp'

    # Extract tags from 'app_tag'
    df['tags'] = df['app_tag'].apply(lambda x: {'app': x} if pd.notna(x) else {})

    # Select and reorder relevant columns for normalization
    df['account_external_id'] = df['project_id']
    df['service_name'] = df['service_description'] # Using service_description as service name for now
    df['resource_external_id'] = df['resource_name']
    df['usage_type'] = df['sku_description'] # Using sku_description as usage_type
    df['currency'] = 'USD' # Assuming USD for GCP

    # Filter for columns relevant to the CostLine model
    standardized_df = df[[
        'date', 'provider_name', 'account_external_id', 'service_name',
        'resource_external_id', 'usage_type', 'quantity', 'unit', 'cost',
        'currency', 'tags'
    ]]

    return standardized_df

if __name__ == "__main__":
    # Create a dummy CSV for testing
    dummy_data = {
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
    dummy_df = pd.DataFrame(dummy_data)
    dummy_df.to_csv("gcp_sample.csv", index=False)

    # Parse the dummy CSV
    parsed_df = parse_gcp_billing("gcp_sample.csv")
    print(parsed_df.head())
