.PHONY: up down build seed test fmt clean

# Variables
BACKEND_DIR = backend
FRONTEND_DIR = frontend
DATA_DIR = data
INBOX_DIR = $(DATA_DIR)/inbox
SAMPLES_DIR = $(DATA_DIR)/samples
DB_DIR = db
MIGRATIONS_DIR = $(DB_DIR)/migrations
ARCHITECTURE_DOC = docs/ARCHITECTURE.md

# Docker Compose commands
up:
	docker-compose -f docker-compose.yml up --build -d

down:
	docker-compose -f docker-compose.yml down

build:
	docker-compose -f docker-compose.yml build

# Seed command
seed: $(SAMPLES_DIR)/aws_sample.csv $(SAMPLES_DIR)/azure_sample.csv $(SAMPLES_DIR)/gcp_sample.csv
	@echo "Seeding database with sample data..."
	docker-compose exec backend python -c "from etl.normalizer import normalize_and_store_data; from database import SessionLocal; db = SessionLocal(); normalize_and_store_data('/app/data/samples/aws_sample.csv', 'aws', db); normalize_and_store_data('/app/data/samples/azure_sample.csv', 'azure', db); normalize_and_store_data('/app/data/samples/gcp_sample.csv', 'gcp', db); db.close()"
	@echo "Database seeding complete."

# Create sample data for seeding
$(SAMPLES_DIR)/aws_sample.csv:
	@mkdir -p $(SAMPLES_DIR)
	@echo "bill/BillingPeriodStart,bill/BillingPeriodEnd,lineItem/UsageStartDate,lineItem/ProductCode,lineItem/UsageType,lineItem/ResourceId,identity/LineItemId,lineItem/BlendedCost,product/region,resourceTags/user:app" > $@
	@echo "2024-01-01,2024-01-31,2024-01-05 00:00:00,AmazonEC2,USW2-BoxUsage:m5.2xlarge,i-123,li-abc,12.34,us-west-2,checkout" >> $@
	@echo "2024-01-01,2024-01-31,2024-01-06 12:30:00,AmazonS3,USW2-Storage:Standard,s3-bucket-xyz,li-def,0.50,us-west-2,data-lake" >> $@

$(SAMPLES_DIR)/azure_sample.csv:
	@mkdir -p $(SAMPLES_DIR)
	@echo "SubscriptionId,UsageDate,ProductName,MeterCategory,ResourceGroup,ResourceId,Quantity,UnitOfMeasure,CostInBillingCurrency,Location,Tag_app" > $@
	@echo "sub-123,2024-01-05,Virtual Machines,Compute,rg-core,/subs/.../vm123,10,Hours,8.90,westus2,checkout" >> $@
	@echo "sub-123,2024-01-06,Storage,Storage,rg-data,/subs/.../storage456,50,GB-Month,1.20,eastus,data-lake" >> $@

$(SAMPLES_DIR)/gcp_sample.csv:
	@mkdir -p $(SAMPLES_DIR)
	@echo "project.id,service.description,sku.description,usage_start_time,usage.amount,usage.unit,resource.name,cost,location.region,labels.app" > $@
	@echo "proj-abc,Compute Engine,N2 Standard,2024-01-05T00:00:00Z,5,hours,vm-1,7.80,us-west2,checkout" >> $@
	@echo "proj-abc,Cloud Storage,Standard Storage,2024-01-06T12:00:00Z,100,GB-month,bucket-1,2.50,us-central1,data-lake" >> $@

# Test commands
test:
	@echo "Running backend tests..."
	docker-compose exec backend pytest $(BACKEND_DIR)/tests/
	@echo "Running frontend tests..."
	docker-compose exec frontend npm test

# Format and lint commands
fmt:
	@echo "Formatting backend code with ruff and black..."
	docker-compose exec backend ruff $(BACKEND_DIR) --fix
	docker-compose exec backend black $(BACKEND_DIR)
	@echo "Formatting frontend code with eslint and prettier..."
	docker-compose exec frontend npm run lint -- --fix
	docker-compose exec frontend prettier --write $(FRONTEND_DIR)

# Clean command
clean:
	@echo "Cleaning up..."
	docker-compose -f docker-compose.yml down --volumes --remove-orphans
	rm -rf $(BACKEND_DIR)/venv
	rm -rf $(FRONTEND_DIR)/node_modules $(FRONTEND_DIR)/dist
	rm -rf $(DATA_DIR)
	rm -f $(BACKEND_DIR)/sql_app.db
	@echo "Cleanup complete."
