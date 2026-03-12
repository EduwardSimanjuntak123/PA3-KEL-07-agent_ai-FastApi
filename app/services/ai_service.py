from app.agent.decision_agent import decide_action
from app.agent.tool_executor import execute_action


def process_question(question, db=None):

    # 1 decision
    decision = decide_action(question)

    # 2 execute tool
    result = execute_action(
        decision["action"],
        decision["params"],
        db
    )

    return {
        "decision": decision,
        "result": result
    }