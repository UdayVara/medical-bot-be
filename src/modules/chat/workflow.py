import requests

from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_ollama import ChatOllama

from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from langchain_tavily import TavilySearch


# ============================================================
# LLM
# ============================================================

llm = ChatOllama(
    model="llama3.1:8b",
    temperature=0,
)


# ============================================================
# WEATHER TOOL
# ============================================================

@tool
def get_weather(city: str) -> str:
    """
    Get the current weather for a city.

    Use this tool whenever the user asks about current weather,
    temperature, humidity, rain, or wind conditions for a city.
    """

    try:
        # Convert city name -> latitude / longitude
        geocoding_url = (
            "https://geocoding-api.open-meteo.com/v1/search"
        )

        geo_response = requests.get(
            geocoding_url,
            params={
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json",
            },
            timeout=10,
        )

        geo_response.raise_for_status()

        geo_data = geo_response.json()

        if not geo_data.get("results"):
            return f"Could not find city: {city}"

        location = geo_data["results"][0]

        latitude = location["latitude"]
        longitude = location["longitude"]

        city_name = location.get("name", city)
        country = location.get("country", "")


        # Get current weather
        weather_url = (
            "https://api.open-meteo.com/v1/forecast"
        )

        weather_response = requests.get(
            weather_url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,"
                    "apparent_temperature,"
                    "relative_humidity_2m,"
                    "precipitation,"
                    "wind_speed_10m"
                ),
                "timezone": "auto",
            },
            timeout=10,
        )

        weather_response.raise_for_status()

        weather_data = weather_response.json()

        current = weather_data.get(
            "current",
            {}
        )

        return f"""
Current weather in {city_name}, {country}:

Temperature: {current.get("temperature_2m")} °C
Feels Like: {current.get("apparent_temperature")} °C
Humidity: {current.get("relative_humidity_2m")} %
Precipitation: {current.get("precipitation")} mm
Wind Speed: {current.get("wind_speed_10m")} km/h
""".strip()

    except Exception as e:
        return (
            f"Failed to fetch weather for {city}: {str(e)}"
        )


# ============================================================
# WEB SEARCH TOOL
# ============================================================

tavily_search = TavilySearch(
    max_results=5,
    tavily_api_key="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"
)


@tool
def web_search(query: str) -> str:
    """
    Search the web for current or recent information.

    Use this tool when the user asks about:
    - Latest news
    - Current events
    - Recent developments
    - Current facts
    - Information that may have changed over time
    """

    try:

        result = tavily_search.invoke({
            "query": query
        })

        return str(result)

    except Exception as e:

        return (
            f"Web search failed: {str(e)}"
        )


# ============================================================
# BIND TOOLS TO LLAMA 3.1
# ============================================================

tools = [
    get_weather,
    web_search,
]

llm_with_tools = llm.bind_tools(
    tools
)


# ============================================================
# GRAPH STATE
# ============================================================

class ChatState(TypedDict):

    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]


# ============================================================
# CHATBOT NODE
# ============================================================

SYSTEM_PROMPT = """
You are a helpful AI assistant.

Rules:
- Do not use any tool unless it is necessary to answer the user's question.
- Use get_weather only for current weather-related questions.
- Use web_search only when the user asks for current, recent, or time-sensitive information.
- Never invent tools.
- Never call a tool named help because no such tool exists.
- If no tool is needed, answer the user directly.
"""


def chatbot(state: ChatState):
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        *state["messages"],
    ]

    response = llm_with_tools.invoke(messages)


    print("CONTENT:", response.content)
    print("TOOL CALLS:", response.tool_calls)
    print("ADDITIONAL KWARGS:", response.additional_kwargs)

    return {
        "messages": [response]
    }


# ============================================================
# TOOL NODE
# ============================================================

tool_node = ToolNode(
    tools
)


# ============================================================
# GRAPH
# ============================================================

graph = StateGraph(
    ChatState
)


graph.add_node(
    "chatbot",
    chatbot
)

graph.add_node(
    "tools",
    tool_node
)


# START -> CHATBOT

graph.add_edge(
    START,
    "chatbot"
)


# CHATBOT -> TOOLS or END

graph.add_conditional_edges(
    "chatbot",
    tools_condition,
)


# TOOLS -> CHATBOT

graph.add_edge(
    "tools",
    "chatbot"
)


# ============================================================
# COMPILE
# ============================================================

chat_workflow = graph.compile()


# # ============================================================
# # TEST
# # ============================================================
#
# result = chat_workflow.invoke({
#     "messages": [
#         HumanMessage(
#             content="What is the weather in Ahmedabad?"
#         )
#     ]
# })
#
#
# print(
#     result["messages"][-1].content
# )