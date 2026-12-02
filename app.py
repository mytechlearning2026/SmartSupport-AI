
import os
from datetime import datetime
import streamlit as st

# ==========================================
# STREAMLIT PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="SmartSupport AI",
    page_icon="🤖",
    layout="wide"
)

from dotenv import load_dotenv

from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import SerperDevTool
from crewai.tools import tool


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError("OpenAI API key is missing!")

if not SERPER_API_KEY:
    raise ValueError("Serper API key is missing!")


# ==========================================
# 2. CONFIGURE OPENAI MODEL
# ==========================================

llm = LLM(
    model="openai/gpt-4.1-mini",
    temperature=0.2
)


# ==========================================
# 3. INITIALIZE WEB SEARCH TOOL
# ==========================================

search_tool = SerperDevTool()


# ==========================================
# 4. ENTRY AGENT FILE SAVING TOOL
# ==========================================

@tool("Save Customer Support Record")
def save_support_record(record_content: str) -> str:
    """Save the original query and both AI answers into answers.txt."""

    with open("answers.txt", "a", encoding="utf-8") as file:

        file.write("\n" + "=" * 60 + "\n")
        file.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        file.write("=" * 60 + "\n")
        file.write(record_content)
        file.write("\n\n")

    return "Customer support record successfully saved to answers.txt"


# ==========================================
# 5. CREATE AGENT 1 - ASSISTANT
# ==========================================

assistant_agent = Agent(
    role="Customer Support Assistant",

    goal="Answer customer questions directly using your own knowledge.",

    backstory=(
        "You are a helpful customer support specialist. "
        "You provide clear, accurate and friendly answers. "
        "You must answer using your own knowledge without "
        "performing web searches."
    ),

    llm=llm,
    verbose=True
)


# ==========================================
# 6. CREATE AGENT 2 - WEB SEARCH ASSISTANT
# ==========================================

web_search_agent = Agent(
    role="Web Research Customer Support Assistant",

    goal=(
        "Search the internet and answer customer questions "
        "using reliable and up-to-date information with source URLs."
    ),

    backstory=(
        "You are an expert internet researcher. "
        "You use web search to find relevant information, "
        "verify important facts and provide clear answers "
        "with source references."
    ),

    tools=[search_tool],
    llm=llm,
    verbose=True
)


# ==========================================
# 7. CREATE AGENT 3 - ENTRY AGENT
# ==========================================

entry_agent = Agent(
    role="Customer Support Record Manager",

    goal=(
        "Collect the original customer query and both AI answers, "
        "save them into a text file, and return both answers."
    ),

    backstory=(
        "You are a careful record management specialist. "
        "You organize customer queries and AI responses into "
        "clear records. You must preserve both answers accurately "
        "and use the file-saving tool to save every completed record."
    ),

    tools=[save_support_record],
    llm=llm,
    verbose=True
)


# ==========================================
# 8. TASK 1 - DIRECT AI ANSWER
# ==========================================

assistant_task = Task(

    description=(
        "Answer the following customer support query using only "
        "your existing knowledge: {customer_query}. "
        "Do not perform web searches or use external tools. "
        "Provide a clear, accurate, friendly and helpful answer."
    ),

    expected_output=(
        "A clear and helpful customer support answer "
        "based on the Assistant's own knowledge."
    ),

    agent=assistant_agent
)


# ==========================================
# 9. TASK 2 - WEB RESEARCHED ANSWER
# ==========================================

web_search_task = Task(

    description=(
        "Research the following customer support query: {customer_query}. "
        "Use the Serper web search tool to find relevant and reliable "
        "information. Prefer recent sources for time-sensitive questions. "
        "Prepare a clear and helpful answer based on your search results. "
        "Include source URLs wherever available. "
        "Do not invent facts or references."
    ),

    expected_output=(
        "A well-structured customer support answer based on web research, "
        "including relevant source URLs."
    ),

    agent=web_search_agent
)


# ==========================================
# 10. TASK 3 - ENTRY AGENT RECORD
# ==========================================

entry_task = Task(

    description=(
        "Original customer query: {customer_query}.\n\n"

        "Review the results from the Assistant Task and "
        "the Web Search Task.\n\n"

        "Prepare a structured record containing:\n"
        "1. Original customer query.\n"
        "2. Assistant's direct AI answer.\n"
        "3. Web Search Assistant's researched answer.\n"
        "4. Source URLs from web research.\n\n"

        "Preserve both answers accurately. "
        "Use the Save Customer Support Record tool exactly once "
        "to save the complete record into answers.txt. "
        "Pass the complete formatted record to the tool. "
        "After successful saving, return both answers separately "
        "with clear headings and confirm that the record was saved."
    ),

    expected_output=(
        "The original query, both complete answers, "
        "web source references and file-saving confirmation."
    ),

    agent=entry_agent,

    context=[assistant_task, web_search_task]
)


# ==========================================
# 11. CREATE SMARTSUPPORT AI CREW
# ==========================================

support_crew = Crew(

    agents=[
        assistant_agent,
        web_search_agent,
        entry_agent
    ],

    tasks=[
        assistant_task,
        web_search_task,
        entry_task
    ],

    process=Process.sequential,

    verbose=True
)


# ==========================================
# 12. EXECUTE CUSTOMER SUPPORT QUERY
# ==========================================

def run_support_query(customer_query):

    print("\n" + "=" * 55)
    print("       SMARTSUPPORT AI - PROCESSING")
    print("=" * 55)

    result = support_crew.kickoff(
        inputs={
            "customer_query": customer_query
        }
    )

    # Extract individual task outputs
    assistant_answer = result.tasks_output[0].raw

    web_search_answer = result.tasks_output[1].raw

    entry_answer = result.tasks_output[2].raw

    print("\nSmartSupport AI execution completed!")

    return {
        "query": customer_query,
        "assistant_answer": assistant_answer,
        "web_search_answer": web_search_answer,
        "entry_answer": entry_answer
    }


# ==========================================
# 13. APPLICATION CONFIGURATION STATUS
# ==========================================

print("=" * 55)
print("             SMARTSUPPORT AI")
print("=" * 55)

print("OpenAI API: Configured")
print("Serper API: Configured")
print("Agent 1: Assistant - Ready")
print("Agent 2: Web Search Assistant - Ready")
print("Agent 3: Entry Agent - Ready")
print("CrewAI Process: Sequential")

print("=" * 55)
print("Application configuration successful!")
print("=" * 55)


# ==========================================
# STREAMLIT DASHBOARD HEADER
# ==========================================

st.title("🤖 SmartSupport AI")

st.subheader(
    "Dual-Brain Customer Support Intelligence System"
)

st.markdown(
    """
    Compare two intelligent answers to the same question.

    🧠 **Direct AI Answer** – Powered by OpenAI knowledge.

    🌐 **Web Research Answer** – Powered by live internet research.

    Our three AI agents work together to deliver helpful answers.
    """
)

st.divider()

# ==========================================
# CUSTOMER QUESTION INPUT
# ==========================================

st.subheader("💬 Ask SmartSupport AI")

customer_query = st.text_area(
    "Enter your customer support question:",
    placeholder="Example: How can I reset my password?",
    height=120
)
# ==========================================
# SUBMIT CUSTOMER QUESTION
# ==========================================

submit_button = st.button(
    "🚀 Get AI Answers",
    type="primary",
    use_container_width=True
)
# ==========================================
# RUN SMARTSUPPORT AI
# ==========================================

if submit_button:
    if customer_query.strip():

        with st.spinner("🤖 SmartSupport AI is processing your question..."):

            try:
                response = run_support_query(customer_query)

                # DISPLAY AI ANSWERS
                st.divider()

                st.subheader("🧠 Agent 1 – Direct AI Answer")
                st.write(response["assistant_answer"])

                st.divider()

                st.subheader("🌐 Agent 2 – Web Research Answer")
                st.write(response["web_search_answer"])

                st.divider()

                st.subheader("📁 Agent 3 – Entry Agent")
                st.write(response["entry_answer"])

                st.success("📁 All answers have been saved in answers.txt")
                st.success("✅ Customer support query completed!")

            except Exception as e:
                st.error(f"An error occurred: {e}")

    else:
        st.warning("Please enter a customer support question.")
