from flask import Flask, request, jsonify
from flask_cors import CORS

from langchain.agents import initialize_agent, AgentType
from langchain.memory import ConversationBufferMemory
from langchain.llms import OpenAI
from langchain_core.tools import tool
from langchain.agents.agent import AgentExecutor


from ddgs import DDGS
import requests


app = Flask(__name__)
CORS(app)  # Allow requests from React frontend

# Store memory per chat_id
chat_memories = {}
@tool
def search_duckduckgo(query):
    """search duckduckgo and recieve a list of webistes (html as a string)

    Args:
        query (str): search query

    Returns:
        List[str]: html of pages found in search
    """
    max_results=2
    with DDGS() as ddgs:
        results = []
        for r in ddgs.text(query, max_results=max_results):
            html = None
            try:
                resp = requests.get(r["href"])
                if resp.status_code == 200:
                    html = resp.text
            except Exception as e:
                print('fail')
                html = None
            results.append({
                "title": r["title"],
                "href": r["href"],
                "body": r["body"],
                "html": html
            })
        
        return results


def get_agent(chat_id) -> AgentExecutor:
    if chat_id not in chat_memories:
        memory = ConversationBufferMemory()
        llm = OpenAI(temperature=0)
        agent = initialize_agent(
            tools=[search_duckduckgo],
            llm=llm,
            agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
            memory=memory,
            verbose=False
        )
        chat_memories[chat_id] = agent
    return chat_memories[chat_id]


@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    thread_id = data.get('thread_id')
    message = data.get('message')
    if not thread_id or not message:
        return jsonify({'error': 'chat_id and message required'}), 400
    agent = get_agent(thread_id)
    response = agent.run(message)
    return jsonify({'response': response})

if __name__ == '__main__':
    app.run(port=5000)