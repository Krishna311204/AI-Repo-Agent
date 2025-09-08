from langgraph.graph import StateGraph, END

# Define the graph
workflow = StateGraph(AgentState)

# Add nodes for each agent
workflow.add_node("agent_1", agent_1_repository_access)
workflow.add_node("agent_2", agent_2_syntax_validator)
workflow.add_node("agent_3", agent_3_directory_validator)
workflow.add_node("agent_4", agent_4_summarizer_scorer)
workflow.add_node("agent_5", agent_5_solution_reporting)

# Set the entry point
workflow.set_entry_point("agent_1")

# Define the sequence
workflow.add_edge("agent_1", "agent_2")
workflow.add_edge("agent_2", "agent_3")
workflow.add_edge("agent_3", "agent_4")
workflow.add_edge("agent_4", "agent_5")

# The final agent ends the workflow
workflow.add_edge("agent_5", END)

# Compile the graph
app = workflow.compile()