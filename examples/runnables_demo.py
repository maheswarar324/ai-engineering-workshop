# uv run python examples/runnables_demo.py

from langchain_core.runnables import (
    RunnableLambda,
    RunnableParallel,
    RunnablePassthrough,
)

sales_workflow = RunnableParallel(
    original_data=RunnablePassthrough(),
    total_sales=RunnableLambda(lambda data: sum(data["amounts"])),
    average_sales=RunnableLambda(
        lambda data: (
            sum(data["amounts"]) / len(data["amounts"]) if data["amounts"] else 0.0
        )
    ),
)


if __name__ == "__main__":
    # sales = {
    #     "region": "UK",
    #     "amounts": [100, 200, 300],
    # }

    sales = {"region": "UK", "amounts": []}

    result = sales_workflow.invoke(sales)
    print(result)
