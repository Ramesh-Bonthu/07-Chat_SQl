## Langchain project : Chat with SQL DB

## importing libraries
import streamlit as st
from pathlib import Path
from urllib.parse import quote_plus
from langchain.agents import create_sql_agent
from langchain.agents.agent_types import AgentType
from langchain.callbacks import StreamlitCallbackHandler
from langchain_groq import ChatGroq
from langchain.sql_database import SQLDatabase
from langchain.agents.agent_toolkits import SQLDatabaseToolkit
from sqlalchemy import create_engine
import sqlite3

st.set_page_config(page_title="LangChain: Chat with SQL DB", page_icon="🦜")
st.title("🦜 LangChain: Chat with SQL DB")

## Global varibles
LOCALDB = 'USE_LOCALDB'
MYSQL = 'USE_MYSQL'

radio_opt = ["Use Sqlite Database - student.db","Connect to MYSQL Database"]

selected_opt = st.sidebar.radio(label="Select the Database you want to chat",options=radio_opt)

if radio_opt.index(selected_opt) == 1:
    db_uri = MYSQL
    db_hostname = st.sidebar.text_input("Enter the localhost name :")
    db_username = st.sidebar.text_input("Enter the username :")
    db_password = st.sidebar.text_input("Enter the password : ",type="password")
    db_database = st.sidebar.text_input("Enter your database name : ")
else:
    db_uri = LOCALDB

api_key = st.sidebar.text_input(label="Enter Groq API key",type="password")

if not db_uri :
    st.info("Enter the DataBase information")

if not api_key:
    st.info("Enter the Groq API key")
    st.stop()

llm = ChatGroq(groq_api_key=api_key,model="llama-3.1-8b-instant",streaming=True)

@st.cache_resource(ttl="2h")
def configure_db(db_uri,db_hostname=None,db_username=None,db_password=None,db_database=None):
    if db_uri == LOCALDB:
        dffilepath = (Path(__file__).parent/"student.db").absolute()
        creator = lambda : sqlite3.connect(f"file:{dffilepath}?mode=ro",uri=True)
        return SQLDatabase(create_engine('sqlite://',creator=creator))
    elif db_uri == MYSQL:
        if not (db_hostname and db_username and db_password and db_database):
            st.warning("Please provide the database information")
            st.stop()
        encoded_password = quote_plus(db_password)

        return SQLDatabase(
            create_engine(
                f"mysql+mysqlconnector://{db_username}:{encoded_password}@{db_hostname}/{db_database}"
            )
        ) 
if db_uri == MYSQL:
    db = configure_db(db_uri,db_hostname,db_username,db_password,db_database)
else:
    db = configure_db(db_uri)

## tool kit
toolkit = SQLDatabaseToolkit(db=db,llm=llm)

agent = create_sql_agent(
    llm,
    toolkit,
    agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True
)

if "messages" not in st.session_state or st.sidebar.button("Clear Message History"):
    st.session_state['messages'] = [{"role" : "assistant","content":"How can i help you today?"}]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

user_query = st.chat_input(placeholder="Ask any thing from the Database")

if user_query:
    st.session_state.messages.append({'role':'user','content':user_query})
    st.chat_message("user").write(user_query)

    with st.chat_message("assistant"):
        st_cb = StreamlitCallbackHandler(st.container())
        response = agent.run(user_query,callbacks=[st_cb])
        st.session_state.messages.append({"role":'assistant',"content":response})
        st.write(response)