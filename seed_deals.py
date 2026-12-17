import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

client = Hindsight(
    base_url=os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.ai"),
    api_key=os.getenv("HINDSIGHT_API_KEY"),
)

DEMO_DATA = {
    "deal_acme_corp": [
        "Call #1 (Nov 10, 2026) - Stakeholder: Riya Verma (VP Engineering). Acme Corp evaluates migrating 40 engineers from legacy tooling. Budget target is $48,000/year. Main pain point: slow release cycles taking 3 days.",
        "Call #2 (Nov 18, 2026) - Stakeholder: Karthik Rao (CFO). Raised strong objection: 'We already froze Q4 SaaS spend and your competitor CodeFlow quoted $32,000/year.' Demanded proof of ROI within 90 days.",
        "Call #3 (Nov 29, 2026) - Security Lead flagged SOC2 Type II and self-hosted VPC deployment as mandatory blockers. Riya loved the live demo and wants a 2-week pilot starting January.",
        "Call #4 (Dec 10, 2026) - Pricing discussion: Team agreed to drop annual price from $48k to $38k only if Acme signs a 24-month contract before Dec 31. Still waiting on CFO sign-off.",
    ],
    "deal_nimbus_fin": [
        "Call #1 (Nov 05, 2026) - Stakeholder: Vikram Shah (CTO, Nimbus FinTech). Looking to cut cloud incident MTTR by 50%. Concerned about migration downtime.",
        "Call #2 (Nov 21, 2026) - Procurement compared us against OpsPulse ($29k/yr). Main objection: lack of upfront ROI case study for FinTech.",
        "Call #3 (Dec 08, 2026) - Shared a 90-day payback calculator + FinTech case study. CFO approved $42k/year on a split quarterly billing schedule.",
    ],
    "winning_playbook": [
        "WON DEAL (ZenPay, $54k ARR): CFO objected to annual upfront payment vs cheaper competitor. WINNING TACTIC: Offering split quarterly billing + a 90-day ROI guarantee beat the cheaper competitor without cutting list price.",
        "WON DEAL (Kinetix AI, $41k ARR): Security team blocked deal over VPC deployment. WINNING TACTIC: Sending the SOC2 Type II report + 1-hour architecture call with their CISO cleared approval in 4 days.",
        "LOST DEAL (NovaRetail): Sales rep offered a 25% discount too early before proving technical value. Lesson: Never discount before securing a technical champion.",
    ],
}

for bank_id, facts in DEMO_DATA.items():
    print(f"Seeding Hindsight bank: {bank_id}...")
    for fact in facts:
        client.retain(bank_id=bank_id, content=fact)
    print(f"  -> Retained {len(facts)} memories in {bank_id}")

print("\nDone! Open your Hindsight Cloud dashboard to inspect your memory banks.")
