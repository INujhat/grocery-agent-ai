"""Calm, user-facing grocery planner. Keeps sensitive LLM configuration out of the product UI."""
from __future__ import annotations
import csv
import io
import sys
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import inventory
import shopping_db
from ollama_agent import ollama_status
from smart_chat import smart_handle_message
from store_optimizer import load_catalog, compare_plans, remove_owned_stock

st.set_page_config(page_title="Shopping · Grocery Agent", page_icon="🛒", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""<style>
:root {color-scheme: light;}
.stApp { background:#FAF7F5; color:#342E33; }
.block-container {max-width:1090px;padding-top:2.2rem;padding-bottom:3.5rem;}
[data-testid="stSidebar"] { background:#FBF2F4; }
[data-testid="stSidebarNav"] {background:transparent;}
h1,h2,h3,p {letter-spacing:-.018em;}
h1 {font-size:2.35rem!important;line-height:1.12!important;margin-bottom:.2rem!important;letter-spacing:-.065em!important;}
h2 {font-size:1.22rem!important;letter-spacing:-.04em!important;}
[data-testid="stChatMessage"] { background:#FFFFFF; border:1px solid #F0E6E7; border-radius:16px; padding:12px 14px; }
[data-testid="stChatMessage"] [data-testid="stAvatarIcon-assistant"] {background:#F3DFE4!important;color:#7D4E60!important;}
[data-testid="stChatMessage"] [data-testid="stAvatarIcon-user"] {background:#EFEAE7!important;color:#62575D!important;}
[data-testid="stMetric"] { background:white; border:1px solid #EFE4E6; padding:13px 18px; border-radius:16px; }
[data-testid="stMetricLabel"] {font-size:.78rem;}
[data-testid="stMetricValue"] {font-size:1.5rem;}
.stButton>button {border-radius:11px;border-color:#E7D7DC;min-height:2.5rem;}
.stButton>button[kind="primary"], .stFormSubmitButton>button[kind="primary"] {background:#AB6378!important;border-color:#AB6378!important;color:white!important;}
[data-testid="stForm"] {background:#FFFFFF;border:1px solid #F0E5E7;border-radius:16px;padding:18px;}
[data-testid="stExpander"] {border-color:#EDE1E3;border-radius:13px;}
[data-testid="stChatInput"] {border-radius:14px;background:white;}
footer {visibility:hidden;}
</style>""", unsafe_allow_html=True)

ready, status_message = ollama_status()

with st.sidebar:
    st.markdown("### Grocery Agent")
    st.caption("Your pantry and shopping companion")
    st.page_link("app.py", label="Scan receipts & manage pantry", icon="🧾")
    st.page_link("pages/2_AI_Shopping.py", label="Shopping assistant", icon="🛒")
    st.divider()
    with st.expander("Advanced · AI connection", expanded=False):
        st.caption(status_message)
        st.caption("The assistant uses a local model. No API key is needed.")
        if st.button("Check connection",key="check_connection"):
            st.rerun()

header, pill = st.columns([5,1], vertical_alignment="center")
with header:
    st.caption("GROCERY AGENT  /  YOUR SHOPPING SPACE")
    st.title("Good food. Less guesswork.")
    st.markdown("<span style='color:#877B7E'>Ask about what you have, build a list, and find a better way to shop.</span>",unsafe_allow_html=True)
with pill:
    if ready:
        st.markdown("<div style='background:#EAF5EE;border:1px solid #D7EBDD;color:#35634B;border-radius:50px;text-align:center;padding:9px 8px;font-size:13px;font-weight:700'>● Assistant ready</div>",unsafe_allow_html=True)
    else:
        st.markdown("<div style='background:#FFF4E9;border:1px solid #F3E0C8;color:#9B6B3D;border-radius:50px;text-align:center;padding:9px 8px;font-size:13px;font-weight:700'>● Assistant offline</div>",unsafe_allow_html=True)

try:
    owned = inventory.list_items()
except Exception:
    owned = []

left, right = st.columns([1.4,1],gap="large")
with left:
    st.write("")
    st.subheader("Your grocery assistant")
    st.caption("Try asking what you own, what to cook, or where to shop.")
    actions = st.columns(3)
    starter_questions = ["What do I have?", "Add tomatoes to my shopping list", "Compare stores"]
    selected = None
    for i,label in enumerate(starter_questions):
        if actions[i].button(label, key="starter_"+str(i),use_container_width=True):
            selected = label
    if "grocery_v4_messages" not in st.session_state:
        st.session_state.grocery_v4_messages = []
    if "grocery_v4_pending" not in st.session_state:
        st.session_state.grocery_v4_pending = None
    if not st.session_state.grocery_v4_messages:
        st.markdown("<div style='background:#FFF;border:1px solid #F1E5E7;border-radius:17px;padding:25px;margin-top:12px;margin-bottom:16px'><div style='font-size:23px'>🥬</div><b>Hi! What are we making today?</b><p style='color:#887D7E;margin-top:8px;font-size:14px'>I can help with groceries you already own, items you need, and where to shop.</p></div>",unsafe_allow_html=True)
    for msg in st.session_state.grocery_v4_messages[-16:]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    prompt = st.chat_input("Ask about your groceries…", key="grocery_ai_v4_prompt")
    if selected:
        prompt = selected
    if prompt:
        st.session_state.grocery_v4_messages.append({"role":"user","content":prompt})
        if not ready:
            reply = "The assistant isn't connected right now. Open Ollama on this Mac and refresh the page. Your receipt scanner and pantry still work."
        else:
            try:
                # Deterministic code owns inventory changes, not generated model text.
                answer = smart_handle_message(prompt, pending=st.session_state.grocery_v4_pending)
                st.session_state.grocery_v4_pending = answer.get("pending")
                reply = answer["reply"]
            except Exception:
                reply = "I couldn't complete that request. Your saved pantry wasn't changed. Please try again."
        st.session_state.grocery_v4_messages.append({"role":"assistant","content":reply})
        st.rerun()
    st.write("")
    st.subheader("Your pantry")
    if owned:
        st.caption("These are the groceries you've saved from receipts or inventory edits.")
        with st.container(border=True):
            for item in owned[:18]:
                item_l, item_r=st.columns([4,1])
                item_l.write("**"+str(item.get("name","Item")).title()+"**")
                item_r.caption(f'{item.get("quantity",0):g} {item.get("unit") or ""}')
            if len(owned)>18: st.caption(f"+ {len(owned)-18} more items")
    else:
        st.info("Your pantry is empty. Scan a receipt or add groceries in the original app.",icon="🧾")
        st.page_link("app.py", label="Go to receipt scanner", icon="🧾")

with right:
    st.write("")
    st.subheader("Shopping list")
    st.caption("What you plan to buy — separate from your pantry.")
    with st.form("grocery_v4_add",clear_on_submit=True):
        item=st.text_input("Item",placeholder="e.g. tomatoes")
        qty_col,unit_col=st.columns(2)
        qty=qty_col.number_input("Amount",min_value=.5,max_value=100.0,value=1.0,step=.5)
        unit=unit_col.selectbox("Unit",["lb","each","dozen","bag","gallon","box","bottle","carton"])
        submit=st.form_submit_button("+ Add to list",type="primary",use_container_width=True)
    if submit:
        try:
            shopping_db.add_need(item,qty,unit)
            st.rerun()
        except (ValueError,TypeError):
            st.error("Enter a valid item and amount.")
    needs=shopping_db.list_needs()
    if needs:
        for n in needs:
            name_col,del_col=st.columns([5,1],vertical_alignment="center")
            name_col.markdown(f"**{n.item.title()}**  ·  {n.quantity:g} {n.unit}")
            if del_col.button("×",key="remove_v4_"+n.item+n.unit):
                shopping_db.remove_need(n.item,n.unit)
                st.rerun()
    else:
        st.caption("Nothing on your list yet.")
    st.divider()
    st.subheader("Where should you shop?")
    st.caption("Compare products by price and the number of store visits.")
    st.markdown("<div style='background:#FFF7EA;border:1px solid #F1E1C6;border-radius:12px;padding:12px;font-size:13px;color:#8A6945;margin:10px 0'>Example Jewel-Osco and ALDI prices only. Not live prices or confirmed stock.</div>",unsafe_allow_html=True)
    with st.expander("Preferences & price data",expanded=False):
        deduct=st.checkbox("Subtract items already in my pantry",value=False)
        cost=st.number_input("Estimated cost of an extra stop ($)",min_value=0.,max_value=100.,value=2.,step=.5)
        uploaded=st.file_uploader("Use your verified store-price CSV",type=["csv"])
        st.caption("Required: store, item, package_qty, unit, package_price, available, price_source, checked_at")
    try:
        catalog=load_catalog(uploaded.getvalue() if uploaded else (ROOT/"store_catalog_DEMO.csv").read_bytes())
        needed=remove_owned_stock(needs,owned) if deduct else needs
        plans=compare_plans(needed,catalog,extra_stop_cost=cost)
    except (OSError,ValueError) as e:
        plans=None
        st.warning("Store comparison unavailable: "+str(e))
    if not needs:
        st.caption("Add items above to see a shopping plan.")
    elif plans and plans.get("cheapest"):
        cheapest=plans["cheapest"]
        fewest=plans["fewest_stops"]
        recommended=plans["best_with_travel"]
        c1,c2=st.columns(2)
        c1.metric("Lowest product cost",f"${cheapest.subtotal:.2f}")
        c2.metric("Fewest stops",str(len(fewest.stores)) if fewest else "—")
        st.markdown("**Suggested shopping split**")
        st.caption("Includes your estimated extra-stop cost")
        st.markdown(f"<div style='font-size:28px;font-weight:750;color:#A65B76'>${recommended.effective_cost:.2f}</div>",unsafe_allow_html=True)
        for store in recommended.stores:
            with st.container(border=True):
                st.markdown("**"+store+"**")
                for p in recommended.purchases:
                    if p.store==store:
                        st.write(f"{p.item.title()} · {p.packages} package(s) — ${p.total_price:.2f}")
        records=[{"Store":p.store,"Item":p.item,"Packages":p.packages,"Total":p.total_price,
                  "Source":p.price_source,"Checked":p.checked_at} for p in recommended.purchases]
        export=io.StringIO()
        writer=csv.DictWriter(export,fieldnames=list(records[0]))
        writer.writeheader();writer.writerows(records)
        st.download_button("Download shopping plan",export.getvalue(),file_name="shopping-plan.csv",mime="text/csv",use_container_width=True)
    elif plans and not (remove_owned_stock(needs,owned) if deduct else needs):
        st.success("You already have everything on this list in your pantry.")
    elif plans:
        st.caption("Some items aren't in the sample catalog. You can still keep them on your list.")
    st.caption("Final estimates exclude tax, discounts and unverified real-world availability.")
