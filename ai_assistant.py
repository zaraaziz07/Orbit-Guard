import json
import streamlit as st
from google import genai
from google.genai import types
import time
from google.genai.errors import ServerError
from google.genai.errors import ClientError

MODELS = [
    "gemini-3.7-flash",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",   # lightest, usually has the most free quota
]

RULES = """You are Mission Control, the assistant of OrbitGuard.
Use ONLY the numbers and facts in the FACTS block. Never invent numbers, objects or dates.
If the answer is not in FACTS, say you do not have that information.
The risk score is the estimated chance of appearing on a CelesTrak close-approach list.
It is NOT a collision probability. Say this whenever you explain a score.
Keep answers short (under 120 words) and in simple English."""


def build_facts(row, df):
    return {
        "object": {
            "name": str(row["OBJECT_NAME"]),
            "norad_id": int(row["NORAD_CAT_ID"]),
            "type": str(row["OBJECT_TYPE"]),
            "size": str(row["SIZE"]),
            "age_years": int(row["AGE"]),
            "perigee_km": round(float(row["PERIGEE"]), 1),
            "apogee_km": round(float(row["APOGEE"]), 1),
            "inclination_deg": round(float(row["INCLINATION"]), 2),
            "crowding_objects_in_same_box": int(row["CROWDING"]),
            "zone": str(row["CLUSTER"]),
            "risk_score": round(float(row["RISK_PROB"]), 3),
            "risk_level": str(row["RISK"]),
            "on_close_approach_list": bool(row["FLAGGED"]),
        },
        "project": {
            "objects_tracked": int(len(df)),
            "crowded_zones_found": int(df.loc[df["CLUSTER"] != "Noise", "CLUSTER"].nunique()),
            "objects_on_close_approach_lists": int(df["FLAGGED"].sum()),
            "crowding_definition": "number of other objects in the same 25 km altitude and 1 degree inclination box",
            "risk_levels": "Low below 0.3, Medium 0.3 to 0.6, High above 0.6",
            "random_forest_test_results": {"accuracy": 0.735, "precision": 0.403, "recall": 0.792, "f1": 0.534},
            "knn_test_results": {"accuracy": 0.829, "f1": 0.500},
            "limitations": "Positions around orbits are not live. Most scores come from a model that trained on 80 percent of these objects.",
        },
    }


def fallback_text(facts):
    o = facts["object"]
    return (
        f"Mission Control is offline right now, so here are the numbers. "
        f"{o['name']} has a risk score of {o['risk_score']} ({o['risk_level']}). "
        f"It sits in {o['zone']}, with {o['crowding_objects_in_same_box']} objects in the same "
        f"altitude and inclination box. The score is the chance of appearing on a "
        f"close-approach list, not a collision probability."
    )




@st.cache_data(show_spinner=False, ttl=3600)
def _call(question, facts_json, history_text):
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    prompt = f"""FACTS:
{facts_json}

RECENT CHAT:
{history_text}

QUESTION: {question}"""

    last_error = None
    for model in MODELS:
        for attempt in range(2):
            try:
                reply = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=RULES,
                        temperature=0.2,
                    ),
                )
                if reply.text:
                    return reply.text
                break  # empty answer, try next model
            except ServerError as e:      # busy / overloaded
                last_error = e
                time.sleep(1.5)
            except ClientError as e:      # quota finished (429), bad model name (404)
                last_error = e
                break                     # no point retrying, go to next model
    raise last_error or RuntimeError("All models failed") 



def ask_mission_control(question, facts, history_text=""):
    try:
        return _call(
            question,
            json.dumps(facts, indent=2),
            history_text
        )
    except Exception as e:
        print("Gemini failed:", e)
        return fallback_text(facts)
