import os
import json
import re
from dotenv import load_dotenv
from langchain_groq import ChatGroq

# ⚠️ OPTIONAL: disable moviepy crash blocking API
try:
    from moviepy.editor import TextClip, CompositeVideoClip
    MOVIEPY_AVAILABLE = True
except:
    MOVIEPY_AVAILABLE = False

load_dotenv()

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.7,
    api_key=os.getenv("GROQ_API_KEY")
)

# 🔍 Research Agent
def research_agent(topic):
    print("🔍 Research Agent working...")

    prompt = f"""
    Find 3 trending YouTube video ideas about: {topic}.
    Explain why they are trending.
    """

    response = llm.invoke(prompt)
    return response.content


# ✍️ Content Agent
def content_agent(trends):
    print("✍️ Content Agent generating...")

    prompt = f"""
    Based on these trends:
    {trends}

    Generate ONE JSON ONLY:

    {{
      "title": "string",
      "hook": "string",
      "script": "string",
      "caption": "string",
      "hashtags": "#ai #youtube #viral"
    }}
    """

    response = llm.invoke(prompt)
    return response.content


# 🎬 Video Creation (SAFE VERSION)
def create_video(script):
    print("🎬 Creating video...")

    if not MOVIEPY_AVAILABLE:
        print("⚠️ MoviePy not available, skipping video creation")
        return "video_skipped.mp4"

    try:
        clip = TextClip(
            script[:200],
            fontsize=40,
            color='white',
            size=(720, 1280)
        ).set_duration(10)

        video = CompositeVideoClip([clip])
        video.write_videofile("output.mp4", fps=24)

        return "output.mp4"

    except Exception as e:
        print("⚠️ Video error:", e)
        return "video_error.mp4"


# 👨‍💼 Manager Agent
def manager_agent(goal):
    print("👨‍💼 Manager Agent started...")

    trends = research_agent(goal)

    if len(trends) < 50:
        print("⚠️ Weak trends detected, retrying...")
        trends = research_agent("latest trending YouTube topics")

    content = content_agent(trends)

    # ✅ SAFE JSON PARSING FIX
    try:
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            content_json = json.loads(json_match.group())
        else:
            raise ValueError("No JSON found")

    except Exception as e:
        print("⚠️ JSON parsing failed:", e)
        content_json = {
            "title": "Generated Title",
            "hook": "Generated Hook",
            "script": content,
            "caption": "Generated Caption",
            "hashtags": "#ai #youtube"
        }

    video_file = create_video(content_json.get("script", ""))

    return {
        "trends": trends,
        "title": content_json.get("title"),
        "hook": content_json.get("hook"),
        "script": content_json.get("script"),
        "caption": content_json.get("caption"),
        "hashtags": content_json.get("hashtags"),
        "video_file": video_file
    }