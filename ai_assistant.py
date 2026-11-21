import json
import streamlit as st
from google import genai
from google.genai import types
import time
from google.genai.errors import ServerError
from google.genai.errors import ClientError

MODEL_NAME = "gemini-3.8-flash"   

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

    for attempt in range(3):
        try:
            reply = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=RULES,
                    temperature=0.2,
                ),
            )

            if not reply.text:
                raise ValueError("Empty Gemini response")

            return reply.text

        except ServerError:
            if attempt == 2:
                raise

            time.sleep(2 ** (attempt + 1))




import traceback


def ask_mission_control(question, facts, history_text=""):
    try:
        return _call(
            question,
            json.dumps(facts, indent=2),
            history_text
        )

    except ClientError as e:
        if getattr(e, "status_code", None) == 429:
            q = question.lower()

            if "score" in q or "risk" in q:
                o = facts["object"]
                return (
                    f"{o['name']} has a risk score of "
                    f"{o['risk_score']} ({o['risk_level']}). "
                    "This score estimates the chance of appearing "
                    "on a CelesTrak close-approach list. "
                    "It is NOT the probability of a collision."
                )

            return (
                "Mission Control has reached its daily Gemini "
                "API limit. Please try again after the quota resets. "
                "You can still explore the object's information "
                "in the Risk Checker."
            )

        print("Gemini API error:", e)
        return "Mission Control is temporarily unavailable."

    except Exception as e:
        print("Unexpected Gemini error:", e)
        return "Mission Control encountered an unexpected error."

