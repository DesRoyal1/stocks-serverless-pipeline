AWS Serverless Stock Movers Pipeline

A serverless data pipeline built on AWS that identifies the largest daily stock mover from a watchlist and displays the result on a web dashboard.

This project demonstrates event-driven architecture, infrastructure as code, and serverless computing using AWS.

Architecture

EventBridge (Scheduled Trigger)
↓
Lambda (Stock Data Ingestion)
↓
Polygon Stock Market API
↓
DynamoDB (Store Results)
↓
Lambda (Retrieval API)
↓
API Gateway
↓
Static Web Dashboard (Amazon S3)

AWS Services Used
Service	Purpose
AWS Lambda	Serverless compute for ingestion and retrieval
DynamoDB	NoSQL database for storing daily stock movers
API Gateway	REST API endpoint for frontend access
EventBridge	Scheduled daily pipeline trigger
Amazon S3	Static website hosting for dashboard
AWS CDK	Infrastructure as Code deployment
How the Pipeline Works

EventBridge triggers a Lambda function every 24 hours

The ingestion Lambda retrieves stock data from the Polygon API

The largest percentage mover from a watchlist is calculated

The result is written into DynamoDB

API Gateway exposes a REST endpoint

The frontend dashboard fetches and displays the data

Example Output

Symbol: GOOGL
Date: 2026-03-09
Percent Change: +4.08%
Closing Price: $306.36

Project Structure
stocks-serverless-pipeline
│
├── Frontend
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── lambdas
│   ├── ingestion
│   │   └── handler.py
│   └── retrieval
│       └── handler.py
│
├── stocks_serverless_pipeline
│   └── stocks_serverless_pipeline_stack.py
│
├── app.py
├── cdk.json
├── requirements.txt
└── README.md
Deployment

Install dependencies

pip install -r requirements.txt

Deploy infrastructure

cdk deploy

This will create:

Lambda functions

DynamoDB table

API Gateway

EventBridge trigger

Environment Variables

Create a .env file:

POLYGON_API_KEY=your_api_key_here

The .env file is excluded from Git using .gitignore to protect secrets.

Frontend

The dashboard is hosted with:

Amazon S3 Static Website Hosting

The frontend fetches data from the API Gateway endpoint and displays:

Latest top mover

Percent change

Closing price

Date

Reliability Features

The ingestion Lambda includes:

API retry logic

structured logging

error handling

graceful failure if a ticker fails

This prevents the entire pipeline from breaking due to API rate limits or network failures.

Security

Sensitive API keys are protected by:

.env environment variables

.gitignore exclusion from GitHub

This prevents secrets from being exposed in the repository.

Possible Improvements

Future improvements could include:

CloudWatch monitoring dashboards

CI/CD pipeline with GitHub Actions

Redis or DynamoDB caching layer

Expanded watchlist

historical trend visualization

authentication for API access

Author

Desmond Royal


