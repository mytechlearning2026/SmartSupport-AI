
import os
import re
import requests
import streamlit as st

from datetime import datetime
from urllib.parse import urlparse
from dotenv import load_dotenv

from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool


# =====================================================
# 1. ENVIRONMENT CONFIGURATION
# =====================================================

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")

WEBSITE_DOMAIN = "arfashionsgifts.com"

st.set_page_config(
    page_title="AR FASHIONS & GIFTS AI",
    page_icon="🎁",
    layout="wide"
)

if not OPENAI_API_KEY:
    st.error("OpenAI API key is missing. Check your .env file.")
    st.stop()

if not SERPER_API_KEY:
    st.error("Serper API key is missing. Check your .env file.")
    st.stop()


# =====================================================
# 2. OPENAI MODEL
# =====================================================

llm = LLM(
    model="openai/gpt-4.1-mini",
    temperature=0.2
)


# =====================================================
# 3. OFFICIAL WEBSITE SEARCH TOOL
# =====================================================

@tool("Search AR FASHIONS & GIFTS Official Website")
def search_ar_website(query: str) -> str:
    """
    Search only the official AR FASHIONS & GIFTS website.
    Results from every other domain are excluded.
    """

    search_query = f"site:{WEBSITE_DOMAIN} {query}"

    try:

        response = requests.post(
            "https://google.serper.dev/search",
            headers={
                "X-API-KEY": SERPER_API_KEY,
                "Content-Type": "application/json"
            },
            json={
                "q": search_query,
                "num": 10
            },
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        organic_results = data.get("organic", [])

        approved_results = []

        for item in organic_results:

            link = item.get("link", "")

            hostname = urlparse(link).hostname or ""

            # STRICT DOMAIN RESTRICTION
            if (
                hostname == WEBSITE_DOMAIN
                or hostname.endswith("." + WEBSITE_DOMAIN)
            ):

                approved_results.append(
                    {
                        "title": item.get("title", ""),
                        "url": link,
                        "snippet": item.get("snippet", "")
                    }
                )

        if not approved_results:
            return (
                "No matching information was found on the official "
                "AR FASHIONS & GIFTS website. "
                "Do not search other websites. "
                "Tell the customer that the business owner must confirm."
            )

        output = []

        for index, item in enumerate(approved_results, start=1):

            output.append(
                f"""
Result {index}

Title: {item['title']}

URL: {item['url']}

Information: {item['snippet']}
"""
            )

        return "\n".join(output)

    except requests.exceptions.RequestException as e:

        return (
            "Official website search is temporarily unavailable. "
            "Do not search other websites. "
            f"Technical error: {str(e)}"
        )

    except Exception as e:

        return (
            "An error occurred while searching the official website. "
            f"Error: {str(e)}"
        )


# =====================================================
# 4. BUSINESS INFORMATION
# =====================================================

BUSINESS_INFORMATION = """
Business Name: AR FASHIONS & GIFTS

Official Website: https://www.arfashionsgifts.com

Instagram: @ar_fashions_gifts

Business Location:
Vadapalani, Chennai, Tamil Nadu, India.

Business Type:
Online store specializing in return gifts, handcrafted gifts,
traditional Indian gifts, devotional products and accessories.

Product Categories:

1. Brass items
2. Handcrafted items
3. Women accessories
4. Devotional and spiritual items
5. Thamboolam plates
6. Kumkum boxes
7. Fridge magnets
8. Korai bags
9. Jewellery boxes
10. MDF items
11. 3D printed Gopuram kumkum boxes
12. Paithani pattern bags
13. Murugan and Vel devotional items

Business Policies:

- MOQ varies depending on the product.
- Engraving is available for selected products.
- Bulk orders are accepted for selected products.
- Domestic and international shipping enquiries are welcome.
- Prices, stock, delivery charges and delivery timelines
  must be confirmed by the business owner.

IMPORTANT:

Never invent prices, stock availability, delivery dates,
discounts or business policies.

Official website information must only come from:
https://www.arfashionsgifts.com

Never use information from competing websites.
"""


# =====================================================
# 5. CUSTOMER ENQUIRY SAVING TOOL
# =====================================================

@tool("Save Customer Enquiry")
def save_customer_enquiry(record_content: str) -> str:
    """Save customer contact details, enquiry and AI responses
    into customer_enquiries.txt."""

    with open(
        "customer_enquiries.txt",
        "a",
        encoding="utf-8"
    ) as file:

        file.write("\n" + "=" * 65 + "\n")

        file.write(
            f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        )

        file.write("=" * 65 + "\n")

        file.write(record_content)

        file.write("\n\n")

    return "Customer enquiry successfully saved."


# =====================================================
# 6. AGENT 1 - AR CUSTOMER CARE ASSISTANT
# =====================================================

customer_care_agent = Agent(

    role="AR FASHIONS & GIFTS Customer Care Assistant",

    goal=(
        "Answer customer enquiries accurately and warmly "
        "using approved AR FASHIONS & GIFTS business information."
    ),

    backstory=(
        "You are a friendly and professional customer care "
        "representative of AR FASHIONS & GIFTS. You understand "
        "return gifts, brass products, handcrafted items, "
        "devotional gifts and accessories. "
        "Never invent prices, stock, MOQ or delivery commitments. "
        "If information is unavailable, ask the business owner "
        "to confirm it."
    ),

    llm=llm,

    verbose=True
)


# =====================================================
# 7. AGENT 2 - OFFICIAL WEBSITE RESEARCH ASSISTANT
# =====================================================

website_research_agent = Agent(

    role="AR FASHIONS & GIFTS Official Website Research Assistant",

    goal=(
        "Find product and business information exclusively "
        "from the official AR FASHIONS & GIFTS website."
    ),

    backstory=(
        "You are the official website research specialist "
        "for AR FASHIONS & GIFTS. "
        "You must use only the Search AR FASHIONS & GIFTS "
        "Official Website tool. "
        "The only permitted website domain is arfashionsgifts.com. "
        "Never search Google generally, competitor websites, "
        "shopping platforms, blogs or other external websites. "
        "Never invent information. "
        "If the official website does not contain the requested "
        "information, clearly say that the business owner "
        "must confirm it. "
        "Only provide source URLs belonging to arfashionsgifts.com."
    ),

    tools=[search_ar_website],

    llm=llm,

    verbose=True
)


# =====================================================
# 8. AGENT 3 - CUSTOMER ENQUIRY MANAGER
# =====================================================

enquiry_manager_agent = Agent(

    role="AR FASHIONS & GIFTS Customer Enquiry Manager",

    goal=(
        "Collect customer contact details and both AI responses, "
        "save the complete enquiry and return a clear summary."
    ),

    backstory=(
        "You manage customer enquiry records for AR FASHIONS & GIFTS. "
        "Organize customer name, mobile number, email address, "
        "product, quantity and both AI responses. "
        "Preserve supplied customer details accurately. "
        "Use the Save Customer Enquiry tool exactly once "
        "for every completed enquiry."
    ),

    tools=[save_customer_enquiry],

    llm=llm,

    verbose=True
)


# =====================================================
# 9. TASK 1 - CUSTOMER CARE
# =====================================================

customer_care_task = Task(

    description=(
        "Answer this customer enquiry:\n\n"

        "Customer Name: {customer_name}\n"
        "Mobile Number: {mobile_number}\n"
        "Email ID: {email_id}\n"
        "Product: {product_name}\n"
        "Quantity: {quantity}\n"
        "Customer Question: {customer_query}\n\n"

        "Approved business information:\n"
        "{business_information}\n\n"

        "Provide a friendly and accurate answer. "
        "Never invent prices, stock, MOQ or delivery commitments. "
        "If information is missing, mention that owner confirmation "
        "is required."
    ),

    expected_output=(
        "A personalized and accurate customer support answer."
    ),

    agent=customer_care_agent
)


# =====================================================
# 10. TASK 2 - OFFICIAL WEBSITE RESEARCH
# =====================================================

website_research_task = Task(

    description=(
        "Research the following customer enquiry:\n\n"

        "Customer Question: {customer_query}\n"
        "Product: {product_name}\n"
        "Quantity: {quantity}\n\n"

        "IMPORTANT SEARCH RESTRICTIONS:\n"

        "1. Search ONLY arfashionsgifts.com.\n"
        "2. Use the Search AR FASHIONS & GIFTS Official Website tool.\n"
        "3. Never visit or search other website domains.\n"
        "4. Never use general Google search results.\n"
        "5. Do not use competitor websites or shopping platforms.\n"
        "6. Include only official website URLs as sources.\n\n"

        "Find relevant product and business information. "
        "If the official website does not contain the information, "
        "clearly state that no matching information was found "
        "on the official website. "
        "Never invent prices, availability or business policies."
    ),

    expected_output=(
        "A customer research answer using only information "
        "from arfashionsgifts.com, with official website URLs. "
        "If no information is found, clearly explain this."
    ),

    agent=website_research_agent
)


# =====================================================
# 11. TASK 3 - CUSTOMER ENQUIRY MANAGEMENT
# =====================================================

enquiry_task = Task(

    description=(
        "Prepare a complete customer enquiry record.\n\n"

        "Customer Name: {customer_name}\n"
        "Mobile Number: {mobile_number}\n"
        "Email ID: {email_id}\n"
        "Product: {product_name}\n"
        "Quantity: {quantity}\n"
        "Original Question: {customer_query}\n\n"

        "Review the Customer Care Task and "
        "Official Website Research Task.\n\n"

        "Include:\n"
        "1. Customer name.\n"
        "2. Mobile number.\n"
        "3. Email ID.\n"
        "4. Product interested in.\n"
        "5. Requested quantity.\n"
        "6. Original customer question.\n"
        "7. Agent 1 customer care answer.\n"
        "8. Agent 2 official website research answer.\n"
        "9. Official website source URLs only.\n"
        "10. Details requiring business owner confirmation.\n\n"

        "Do not add external website sources. "
        "Preserve both agent answers accurately. "
        "Use the Save Customer Enquiry tool exactly once. "
        "Save the complete formatted record and confirm success."
    ),

    expected_output=(
        "A complete saved customer enquiry record containing "
        "customer contact details, both agent answers and "
        "official website source references."
    ),

    agent=enquiry_manager_agent,

    context=[
        customer_care_task,
        website_research_task
    ]
)


# =====================================================
# 12. CREATE THREE-AGENT CREW
# =====================================================

support_crew = Crew(

    agents=[
        customer_care_agent,
        website_research_agent,
        enquiry_manager_agent
    ],

    tasks=[
        customer_care_task,
        website_research_task,
        enquiry_task
    ],

    process=Process.sequential,

    verbose=True,

    tracing=True
)


# =====================================================
# 13. RUN CUSTOMER SUPPORT
# =====================================================

def run_customer_support(
    customer_name,
    mobile_number,
    email_id,
    product_name,
    quantity,
    customer_query
):

    result = support_crew.kickoff(

        inputs={

            "customer_name": customer_name,

            "mobile_number": mobile_number,

            "email_id": email_id,

            "product_name": product_name,

            "quantity": quantity,

            "customer_query": customer_query,

            "business_information": BUSINESS_INFORMATION

        }
    )

    return {

        "customer_care_answer": result.tasks_output[0].raw,

        "research_answer": result.tasks_output[1].raw,

        "enquiry_manager_answer": result.tasks_output[2].raw

    }


# =====================================================
# 14. STREAMLIT DASHBOARD
# =====================================================

st.title("🎁 AR FASHIONS & GIFTS")

st.subheader(
    "AI Customer Support & Enquiry Management System"
)

st.markdown(
    """
    Welcome to AR FASHIONS & GIFTS!

    Your intelligent customer support assistant for
    traditional gifts, return gifts, handcrafted products
    and accessories.

    **Our Three AI Agents:**

    🛍️ Agent 1 – AR Customer Care Assistant

    🌐 Agent 2 – Official Website Research Assistant

    📋 Agent 3 – Customer Enquiry Manager

    **Official Website:** https://www.arfashionsgifts.com

    Agent 2 searches only our official website.
    """
)

st.divider()


# =====================================================
# 15. CUSTOMER CONTACT FORM
# =====================================================

st.header("💬 Customer Enquiry")

st.subheader("👤 Customer Contact Details")

customer_name = st.text_input(
    "Customer Name",
    placeholder="Enter customer name"
)

mobile_number = st.text_input(
    "Mobile Number",
    placeholder="Example: +91 9876543210"
)

email_id = st.text_input(
    "Email ID",
    placeholder="Example: customer@gmail.com"
)

st.subheader("🛍️ Product Enquiry")

product_name = st.text_input(
    "Product Interested In",
    placeholder="Example: Brass Kumkum Box"
)

quantity = st.text_input(
    "Required Quantity",
    placeholder="Example: 50 pieces"
)

customer_query = st.text_area(
    "Customer Question",
    placeholder=(
        "Example: I need 50 return gifts for a wedding. "
        "Do you offer engraving?"
    ),
    height=130
)


# =====================================================
# 16. SUBMIT CUSTOMER ENQUIRY
# =====================================================

if st.button(
    "🚀 Submit Customer Enquiry",
    type="primary",
    use_container_width=True
):

    if not customer_name.strip():

        st.warning("Please enter the customer name.")

    elif not mobile_number.strip():

        st.warning("Please enter the customer mobile number.")

    elif not re.fullmatch(
        r"\+?[0-9\s\-()]{7,20}",
        mobile_number.strip()
    ):

        st.warning("Please enter a valid mobile number.")

    elif not email_id.strip():

        st.warning("Please enter the customer email ID.")

    elif not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email_id.strip()
    ):

        st.warning("Please enter a valid email address.")

    elif not customer_query.strip():

        st.warning("Please enter the customer's question.")

    else:

        with st.spinner(
            "🤖 AR FASHIONS & GIFTS AI is processing the enquiry..."
        ):

            try:

                response = run_customer_support(

                    customer_name=customer_name.strip(),

                    mobile_number=mobile_number.strip(),

                    email_id=email_id.strip(),

                    product_name=product_name.strip() or "Not specified",

                    quantity=quantity.strip() or "Not specified",

                    customer_query=customer_query.strip()

                )

                st.session_state["support_response"] = response

                st.success(
                    "Customer enquiry processed successfully!"
                )

            except Exception as e:

                st.error(f"An error occurred: {e}")


# =====================================================
# 17. DISPLAY THREE AGENT RESPONSES
# =====================================================

if "support_response" in st.session_state:

    response = st.session_state["support_response"]

    st.divider()

    st.header("📋 Customer Support Results")

    with st.expander(
        "🛍️ Agent 1 – AR Customer Care Assistant",
        expanded=True
    ):

        st.markdown(
            response["customer_care_answer"]
        )

    with st.expander(
        "🌐 Agent 2 – Official Website Research Assistant",
        expanded=True
    ):

        st.markdown(
            response["research_answer"]
        )

    with st.expander(
        "📋 Agent 3 – Customer Enquiry Manager",
        expanded=True
    ):

        st.markdown(
            response["enquiry_manager_answer"]
        )

    st.success(
        "Customer details and enquiry saved in customer_enquiries.txt"
    )


# =====================================================
# 18. BUSINESS FOOTER
# =====================================================

st.divider()

st.markdown(
    """
    **AR FASHIONS & GIFTS**

    Official Website: https://www.arfashionsgifts.com

    Instagram: @ar_fashions_gifts

    Vadapalani, Chennai, Tamil Nadu, India.

    *Powered by AI Customer Support.*
    """
)
