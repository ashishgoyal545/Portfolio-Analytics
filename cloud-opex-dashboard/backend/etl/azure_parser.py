import pandas as pd
from datetime import datetime
from typing import Dict, Any

def parse_azure_cost_management(file_path: str) -> pd.DataFrame:
    """
    Parses an Azure Cost Management export CSV file into a standardized DataFrame.
    Expected columns:
    SubscriptionId,UsageDate,ProductName,MeterCategory,ResourceGroup,ResourceId,
    Quantity,UnitOfMeasure,CostInBillingCurrency,Location,Tag_app
    """
    df = pd.read_csv(file_path)

    # Rename columns to a standardized format
    df = df.rename(columns={
        'SubscriptionId': 'subscription_id',
        'UsageDate': 'usage_date',
        'ProductName': 'product_name',
        'MeterCategory': 'meter_category',
        'ResourceGroup': 'resource_group',
        'ResourceId': 'resource_id',
        'Quantity': 'quantity',
        'UnitOfMeasure': 'unit',
        'CostInBillingCurrency': 'cost',
        'Location': 'region',
        'Tag_app': 'app_tag'
    })

    # Convert date columns to datetime objects
    df['usage_date'] = pd.to_datetime(df['usage_date'])
    df['date'] = df['usage_date'].dt.normalize() # Use normalized date for daily aggregation

    # Add provider information
    df['provider_name'] = 'azure'

    # Extract tags from 'app_tag'
    df['tags'] = df['app_tag'].apply(lambda x: {'app': x} if pd.notna(x) else {})

    # Select and reorder relevant columns for normalization
    df['account_external_id'] = df['subscription_id']
    df['service_name'] = df['product_name'] # Using product_name as service name for now
    df['resource_external_id'] = df['resource_id']
    df['currency'] = 'USD' # Assuming USD for Azure

    # Filter for columns relevant to the CostLine model
    standardized_df = df[[
        'date', 'provider_name', 'account_external_id', 'service_name',
        'resource_external_id', 'meter_category', 'quantity', 'unit', 'cost',
        'currency', 'tags'
    ]].rename(columns={'meter_category': 'usage_type'})


    return standardized_df

if __name__ == "__main__":
    # Create a dummy CSV for testing
    dummy_data = {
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
    dummy_df = pd.DataFrame(dummy_data)
    dummy_df.to_csv("azure_sample.csv", index=False)

    # Parse the dummy CSV
    parsed_df = parse_azure_cost_management("azure_sample.csv")
    print(parsed_df.head())
