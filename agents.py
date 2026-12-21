from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
import os

load_dotenv()

from tools import web_search, scrape_website

llm = ChatOpenAI(
    model="mistralai/mistral-small-3.2-24b-instruct",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
) 

# 1st Agent - Research Agent
def build_research_agent():
    return create_agent(
        model=llm,
        tools=[web_search]
    )


# 2nd Agent - Reader Agent
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_website]
    )


# writer chain 
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),

    ("human", """
    Write a detailed research report on the topic below.

    Topic: {topic}

    Research Gathered:
    {research}

    Structure the report as:

    - Introduction
    - Key Findings (minimum 3 well-explained points)
    - Conclusion
    - Sources (list all URLs found in the research)

    Be detailed, factual and professional.
    """)
])

writer_chain = writer_prompt | llm | StrOutputParser()

#critic_chain

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),

    ("human", """
    Report:
    {report}

    Review the research report below and evaluate it strictly.

    Respond in this exact format:

    Score: X/10

    Strengths:
    - 

    Areas to Improve:
    - 

    One-line Verdict:
    """)
])

critic_chain = critic_prompt | llm | StrOutputParser()