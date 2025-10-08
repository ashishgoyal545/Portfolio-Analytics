import pandas as pd
from datetime import datetime
from typing import Dict, Any

def parse_aws_cur(file_path: str) -> pd.DataFrame:
    """
    Parses a simplified AWS CUR CSV file into a standardized DataFrame.
    Expected columns:
    bill/BillingPeriodStart,bill/BillingPeriodEnd,lineItem/UsageStartDate,
    lineItem/ProductCode,lineItem/UsageType,lineItem/ResourceId,
    identity/LineItemId,lineItem/BlendedCost,product/region,resourceTags/user:app
    """
    df = pd.read_csv(file_path)

    # Rename columns to a standardized format
    df = df.rename(columns={
        'bill/BillingPeriodStart': 'billing_period_start',
        'bill/BillingPeriodEnd': 'billing_period_end',
        'lineItem/UsageStartDate': 'usage_start_date',
        'lineItem/ProductCode': 'product_code',
        'lineItem/UsageType': 'usage_type',
        'lineItem/ResourceId': 'resource_id',
        'identity/LineItemId': 'line_item_id',
        'lineItem/BlendedCost': 'cost',
        'product/region': 'region',
        'resourceTags/user:app': 'app_tag'
    })

    # Convert date columns to datetime objects
    df['usage_start_date'] = pd.to_datetime(df['usage_start_date'])
    df['date'] = df['usage_start_date'].dt.normalize() # Use normalized date for daily aggregation

    # Add provider information
    df['provider_name'] = 'aws'

    # Extract tags from 'app_tag'
    df['tags'] = df['app_tag'].apply(lambda x: {'app': x} if pd.notna(x) else {})

    # Select and reorder relevant columns for normalization
    # Placeholder for account_id, service_id, resource_id (will be mapped later)
    df['account_external_id'] = None # AWS doesn't have a direct account ID in this simplified schema, will need to infer or add
    df['service_name'] = df['product_code'] # Using product_code as service name for now
    df['resource_external_id'] = df['resource_id']
    df['quantity'] = 1.0 # Simplified, actual quantity might need to be derived
    df['unit'] = 'N/A' # Simplified
    df['currency'] = 'USD' # Assuming USD for AWS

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
    dummy_df = pd.DataFrame(dummy_data)
    dummy_df.to_csv("aws_sample.csv", index=False)

    # Parse the dummy CSV
    parsed_df = parse_aws_cur("aws_sample.csv")
    print(parsed_df.head())
