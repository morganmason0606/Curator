import streamlit as st
import os
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

# --- Set up Streamlit UI ---
st.title("🦜🔗 LangChain Research Chatbot")
st.markdown("Ask me anything about current events or general knowledge, and I'll search the web to find the answer!")

# --- Get API keys securely ---
# For local dev, you can also use os.getenv() with a .env file
try:
    openai_api_key = st.secrets["OPENAI_API_KEY"]
    tavily_api_key = st.secrets["TAVILY_API_KEY"]
except KeyError:
    st.error("API keys not found. Please add them to your `secrets.toml` file.")
    st.stop()

# --- LangChain Agent Setup ---
@st.cache_resource(show_spinner="Setting up the research agent...")
def setup_agent():
    """Initializes the LangChain agent with Tavily search capabilities."""
    llm = ChatOpenAI(model="gpt-4o", temperature=0, api_key=openai_api_key)
    
    # Define the tools the agent can use
    tools = [TavilySearchResults(api_key=tavily_api_key)]
    
    # Create the prompt for the agent
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful research assistant. Use the available tools to answer user questions about current events and general knowledge. Always cite your sources when possible. Do not make up information."),
        MessagesPlaceholder("chat_history", optional=True),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])

    # Create the agent executor
    agent = create_openai_tools_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    return agent_executor

research_agent = setup_agent()

# --- Chat History and State Management ---
# Use Streamlit's session state to store chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        AIMessage(content="Hello! I'm your research assistant. What would you like to know today?")
    ]

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message.type):
        st.write(message.content)

# Handle user input
if user_input := st.chat_input("Ask me a question..."):
    # Add user message to chat history
    st.session_state.messages.append(HumanMessage(content=user_input))
    with st.chat_message("human"):
        st.write(user_input)
    
    # Get a response from the agent
    with st.chat_message("assistant"):
        with st.spinner("Searching and thinking..."):
            try:
                # The agent uses the chat history from session state to maintain context
                response = research_agent.invoke({
                    "input": user_input,
                    "chat_history": st.session_state.messages
                })
                
                ai_response = response["output"]
                st.write(ai_response)
                
                # Add AI response to chat history
                st.session_state.messages.append(AIMessage(content=ai_response))
            except Exception as e:
                st.error(f"An error occurred: {e}")