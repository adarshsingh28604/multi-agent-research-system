# from agents import build_research_agent, build_reader_agent
# from agents import writer_chain, critic_chain


# def run_research_pipeline(topic: str) -> dict:

#     state = {}

#     # Step 1 - Search Agent
#     print("\n[Step 1] Search Agent is working...")

#     search_agent = build_research_agent()

#     search_result = search_agent.invoke({
#         "messages": [
#             {
#                 "role": "user",
#                 "content": f"Find recent, reliable and detailed information about: {topic}"
#             }
#         ]
#     })

#     state["search_result"] = search_result['messages'][-1].content

#     print("\n search result ", state['search_result'])

#     # Step 2 - Reader Agent
#     print("\n[Step 2] Reader Agent is scraping top resources...")

#     reader_agent = build_reader_agent()

#     reader_result = reader_agent.invoke({
#         "messages": [
#             {
#                 "role": "user",
#                 "content": (
#                     f"Based on the following search results about '{topic}', "
#                     f"pick the most relevant URL and scrape it for deeper content.\n"
#                     f"Search results: {str(search_result)[:800]}"
#                 )
#             }
#         ]
#     })

    

#     state["scraped_content"] =  reader_result["messages"][-1].content

#     print("\n scraped content ", state['scraped_content'])
    
#     # Step 3 - Writer Chain
#     print("\n[Step 3] Writer is drafting the report...")

#     research_combined = (
#         f"SEARCH RESULTS:\n{str(search_result)}\n\n"
#         f"DETAILED SCRAPED CONTENT:\n{reader_result}"
#     )

#     state["report"] = writer_chain.invoke({
#         "topic": topic,
#         "research": research_combined
#     })

#     print(state["report"])

#     # Step 4 - Critic Report
#     print("\n[Step 4] Critic is reviewing the report...")

#     state["feedback"] = critic_chain.invoke({
#         "report": state["report"]
#     })

#     print("\nCritic Report:\n", state["feedback"])


# if __name__ == "__main__":
#     topic = input("\n Enter a research topic: ")
#     run_research_pipeline(topic)

from agents import build_research_agent, build_reader_agent
from agents import writer_chain, critic_chain


def to_text(result) -> str:
    content = getattr(result, "content", result)
    if isinstance(content, list):  # some models return a list of blocks
        return "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return str(content)


def ask(agent, prompt: str) -> str:
    result = agent.invoke({"messages": [{"role": "user", "content": prompt}]})
    return to_text(result["messages"][-1])


def stream_research_pipeline(topic: str):
    search = ask(build_research_agent(),
                 f"Find recent, reliable and detailed information about: {topic}")
    yield "search_result", search

    scraped = ask(build_reader_agent(),
                  f"Based on the following search results about '{topic}', "
                  f"pick the most relevant URL and scrape it for deeper content.\n"
                  f"Search results: {search[:3000]}")
    yield "scraped_content", scraped

    report = to_text(writer_chain.invoke({
        "topic": topic,
        "research": f"SEARCH RESULTS:\n{search}\n\nDETAILED SCRAPED CONTENT:\n{scraped}",
    }))
    yield "report", report

    yield "feedback", to_text(critic_chain.invoke({"report": report}))


def run_research_pipeline(topic: str) -> dict:
    state = {}
    for key, value in stream_research_pipeline(topic):
        state[key] = value
        print(f"\n[{key}]\n{value}")
    return state


if __name__ == "__main__":
    run_research_pipeline(input("\n Enter a research topic: "))