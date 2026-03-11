from aws_cdk import (
    Stack,
    Duration,
    aws_lambda as _lambda,
    aws_apigateway as apigateway,
    aws_dynamodb as dynamodb,
    aws_events as events,
    aws_events_targets as targets,
)
from constructs import Construct


class StocksServerlessPipelineStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs):
        super().__init__(scope, construct_id, **kwargs)

        table = dynamodb.Table(
            self,
            "StockMoversTable",
            partition_key=dynamodb.Attribute(
                name="date",
                type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
        )

        ingestion_lambda = _lambda.Function(
            self,
            "IngestionLambda",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="handler.lambda_handler",
            code=_lambda.Code.from_asset("lambdas/ingestion"),
            timeout=Duration.seconds(30),
            environment={
                "TABLE_NAME": table.table_name,
                "POLYGON_API_KEY": "h2Q6ET8xjDrX5TcHcmh_EsTep1eR2bTr"
            },
        )

        retrieval_lambda = _lambda.Function(
            self,
            "RetrievalLambda",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="handler.lambda_handler",
            code=_lambda.Code.from_asset("lambdas/retrieval"),
            timeout=Duration.seconds(10),
            environment={"TABLE_NAME": table.table_name},
        )

        table.grant_write_data(ingestion_lambda)
        table.grant_read_data(retrieval_lambda)

        api = apigateway.RestApi(self, "StockMoversApi")

        movers = api.root.add_resource("movers")
        movers.add_method("GET", apigateway.LambdaIntegration(retrieval_lambda))

        rule = events.Rule(
            self,
            "DailyStockTrigger",
            schedule=events.Schedule.rate(Duration.hours(24)),
        )

        rule.add_target(targets.LambdaFunction(ingestion_lambda))