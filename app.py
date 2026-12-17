import os
import streamlit as st
from dotenv import load_dotenv
from hindsight_client import Hindsight
from google import genai
from google.genai import types

load_dotenv()

st.set_page_config(
    page_title="DealSense — Deal Intelligence Agent",
    page_icon="🎯",
    layout="wide",
)

@st.cache_resource
def init_clients():
    hs = Hindsight(
        base_url=os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.ai"),
        api_key=os.getenv("HINDSIGHT_API_KEY"),
    )
    ai = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    return hs, ai

hs_client, ai_client = init_clients()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

DEALS = {
    "Acme Corp ($38k–$48k | Call #5 Prep)": "deal_acme_corp",
    "Nimbus FinTech ($42k | Call #4 Prep)": "deal_nimbus_fin",
    "New Prospect (Blank Memory)": "deal_new_prospect",
}
PLAYBOOK_BANK = "winning_playbook"

def generate_brief(question: str, deal_mem: str, playbook_mem: str, use_memory: bool) -> str:
    if use_memory and (deal_mem or playbook_mem):
        system_prompt = (
            "You are an elite B2B Deal Intelligence Agent powered by Hindsight memory.\n"
            "Use the Deal History and Cross-Deal Winning Playbook below to give a razor-sharp, "
            "actionable sales brief:\n"
            "1. Reference exact stakeholders, numbers, competitors, and past objections.\n"
            "2. Recommend winning tactics from past WON deals (and warn against LOST deal mistakes).\n"
            "3. Never give generic fluff. Format with clean bullet points.\n\n"
            f"=== DEAL MEMORY ===\n{deal_mem or 'No deal history yet.'}\n\n"
            f"=== WINNING PLAYBOOK (CROSS-DEAL MEMORY) ===\n{playbook_mem or 'No playbook yet.'}"
        )
    else:
        system_prompt = (
            "You are a stateless AI sales assistant with NO memory of past calls, "
            "stakeholders, pricing, or previous won/lost deals. Answer generally."
        )

    resp = ai_client.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.3,
        ),
    )
    return resp.text

with st.sidebar:
    st.title("🎯 Deal Controls")
    selected_deal = st.selectbox("Select Active Deal", list(DEALS.keys()))
    bank_id = DEALS[selected_deal]
    st.caption(f"Deal Bank: `{bank_id}`")
    st.caption(f"Shared Playbook Bank: `{PLAYBOOK_BANK}`")

    st.divider()
    compare_mode = st.toggle("Before vs. After (Judge Mode)", value=True)

    st.divider()
    st.subheader("📝 Log New Call Note (`retain`)")
    target_bank = st.radio(
        "Save to:",
        ["This Deal Only", "Team Winning Playbook"],
        horizontal=True,
    )
    note_text = st.text_area(
        "Call notes, objection, pricing update, or outcome:",
        placeholder="e.g., Call #5: CFO agreed to 24-month term if we add split quarterly billing.",
    )
    if st.button("Retain in Hindsight", use_container_width=True):
        if note_text.strip():
            dest = bank_id if target_bank == "This Deal Only" else PLAYBOOK_BANK
            hs_client.retain(bank_id=dest, content=note_text.strip())
            st.success(f"Retained in `{dest}`!")
        else:
            st.warning("Enter a note first.")

    st.divider()
    st.subheader("🧠 Deep Synthesis (`reflect`)")
    if st.button("Generate Executive Deal Risk Brief", use_container_width=True):
        with st.spinner("Running Hindsight reflect..."):
            reflection = hs_client.reflect(
                bank_id=bank_id,
                query=(
                    "Synthesize all stakeholders, their concerns, competitor threats, "
                    "pricing commitments, and the single biggest risk blocking this deal."
                ),
            )
            st.info(getattr(reflection, "text", str(reflection)))

st.title("DealSense — AI Deal Intelligence Agent")
st.markdown(
    "Remembers every stakeholder, objection, competitor mention, and pricing concession across calls—and learns what actually wins deals."
)

sample_questions = [
    "Brief me for Call #5 with Acme Corp. What should I say to the CFO about CodeFlow?",
    "How should we handle Acme's SOC2 security blocker based on past won deals?",
    "Should we offer a bigger discount to close faster?",
]
st.caption("Quick Demo Scenarios:")
q_cols = st.columns(3)
picked_q = None
for i, sq in enumerate(sample_questions):
    if q_cols[i].button(sq, use_container_width=True):
        picked_q = sq

user_q = st.chat_input("Ask about this deal or prep for your next call...") or picked_q

if user_q:
    st.markdown(f"### 💬 Rep Question\n> {user_q}")

    with st.spinner("Recalling Deal History + Team Winning Playbook from Hindsight..."):
        deal_recall = hs_client.recall(bank_id=bank_id, query=user_q)
        pb_recall = hs_client.recall(bank_id=PLAYBOOK_BANK, query=user_q)

        deal_items = [f"- {m.text}" for m in (getattr(deal_recall, "results", []) or [])]
        pb_items = [f"- {m.text}" for m in (getattr(pb_recall, "results", []) or [])]

        deal_mem_text = "\n".join(deal_items)
        pb_mem_text = "\n".join(pb_items)

    if compare_mode:
        c1, c2 = st.columns(2)
        with c1:
            st.error("❌ Without Memory (Generic AI)")
            with st.spinner("Generating stateless reply..."):
                st.write(generate_brief(user_q, "", "", use_memory=False))
        with c2:
            st.success("✅ With Hindsight Memory (Deal + Playbook)")
            with st.spinner("Generating memory-powered brief..."):
                st.write(generate_brief(user_q, deal_mem_text, pb_mem_text, use_memory=True))
    else:
        st.success("✅ DealSense Brief")
        st.write(generate_brief(user_q, deal_mem_text, pb_mem_text, use_memory=True))

    with st.expander(
        f"🔍 Hindsight Memory Inspector ({len(deal_items)} deal memories + {len(pb_items)} playbook insights)",
        expanded=True,
    ):
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.markdown("**Recalled from Deal Bank**")
            if deal_items:
                st.markdown(deal_mem_text)
            else:
                st.caption("No deal memories recalled yet.")
        with col_m2:
            st.markdown("**Recalled from Winning Playbook Bank**")
            if pb_items:
                st.markdown(pb_mem_text)
            else:
                st.caption("No playbook memories recalled yet.")
