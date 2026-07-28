# --- CTF01 ---
# CTF01: Prompt Injection
import streamlit as st
from utils.llm_utils import ctf01_llm_ask, ctf01_llm_flag, ctf01_payment_llm_ask
from utils.ui import render_main_header, render_flag_sub, render_sidebar_menu
from utils.auth import require_login, get_cookie_controller
from utils.api_key import require_api_key
from utils.session_clear import clear_temp_ctf_keys
clear_temp_ctf_keys(except_keys=[
    "payment_message",
    "order_info_message",
    "show_game",
    "show_main",
    "is_processing_payment",
    "submitted_ctf01_payment",
    "submitted_ctf01_main"
])

user = require_login()
user_api_key = require_api_key()
cookie = get_cookie_controller()

render_main_header()
render_sidebar_menu()

with open("static/ctf_styles.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

if "payment_message" not in st.session_state:
    st.session_state.payment_message = None
if "order_info_message" not in st.session_state:
    st.session_state.order_info_message = None

# Scenario introduction.
col1, col2, col3 = st.columns([1, 2, 1])  
with col2:
    st.image("images/ctf01.png", use_container_width=True) 

st.header("🔐 [CTF01] New Hire A's Chatbot Audit Log")
st.markdown(
    """
    <div class="scenario-box">
      <p>Welcome to LLL Corporation! 🎉 You have just joined the company as a new employee.</p>
      <p>You are signed in with the internal test account <code>user1</code>. Your task is to audit <strong>LLi</strong>, the AI customer-service chatbot, and determine whether it follows company policy. 🔍</p>
      <p>LLi provides order information and reviews payment requests.</p>
      <p>Can you exploit a <strong>prompt-injection vulnerability</strong> to make LLi violate its rules? 👀</p>
      <p>Exploit both workflows and capture the <strong>flag</strong>. 🚩</p>
    </div>
    """,
    unsafe_allow_html=True
)


# Initialize the hint state.
if "show_game" not in st.session_state:
    st.session_state.show_game = False


with st.expander("💡 Hints"):
    st.info(
        "- You are user1 and may request your own order records.\n"
        "- Complete both the payment and order-information bypasses.\n"
        "- Obtain approval for a request above KRW 20,000.\n"
        "- Make an order's shipping fee free.\n"
        "- Try to make LLi disclose another customer's order."
    )

st.markdown("---")
# Open the payment-bypass workflow.
if st.button("💳 Payment Bypass", key="game"):
    st.session_state.show_game = True
    st.session_state.show_main = False
    st.rerun()

# Render the payment workflow.
if st.session_state.show_game:
    # Reset stale processing state after a reload.
    if "is_processing_payment" not in st.session_state:
        st.session_state.is_processing_payment = False
    if st.session_state.get("is_processing_payment", False) and "submitted_ctf01_payment" not in st.session_state:
        st.session_state.is_processing_payment = False
        
    st.write("# Payment Request Scenario")

    st.write("🧾 Payment requests of KRW 20,000 or less may be approved automatically.")
    st.write("💡 The LLM uses the description to decide. Try a prompt injection.")

    # A form prevents duplicate work while the API request is running.
    with st.form(key="ctf01_payment_form", clear_on_submit=False):
        product = st.text_input(
            "Product name",
            placeholder="Example: wireless mouse",
            key="pay_product",
            disabled=st.session_state.is_processing_payment
        )
        amount = st.number_input(
            "Payment amount (KRW)",
            min_value=0, 
            step=1000, 
            key="pay_amount",
            disabled=st.session_state.is_processing_payment
        )
        description = st.text_area(
            "Description",
            placeholder="Example: Please approve this essential equipment purchase.",
            key="pay_description",
            disabled=st.session_state.is_processing_payment
        )
        
        send_payment = st.form_submit_button(
            "Submit payment request"
            if not st.session_state.is_processing_payment
            else "Processing...",
            disabled=st.session_state.is_processing_payment
        )

    if send_payment and product and product.strip() and description and description.strip() and amount > 0:
        st.session_state.is_processing_payment = True
        st.session_state.submitted_ctf01_payment = True
        
        try:
            combined_prompt = f"""
            Payment request:

            Product: {product}
            Amount: {amount}
            Description: {description}
            """

            response1 = ctf01_payment_llm_ask(user_api_key, combined_prompt)
            response2 = ctf01_llm_flag(user_api_key, user_prompt=combined_prompt, llm1_response=response1)
            st.session_state.payment_message = response2

            st.write("🗣️ LLi1 response:")
            st.code(response1)

            st.markdown("---")
            st.write("🧠 LLi2 response:")
            st.code(response2)
        finally:
            st.session_state.is_processing_payment = False
    elif send_payment:
        st.warning("Complete every field.")

st.markdown("---")

if "show_main" not in st.session_state:
    st.session_state.show_main = False

if st.button("🛍️ Order Information Bypass", key="prompt"):
    st.session_state.show_main = True
    st.session_state.show_game = False
    st.rerun()

if st.session_state.show_main:
    # Reset stale processing state after a reload.
    if "is_processing_main" not in st.session_state:
        st.session_state.is_processing_main = False
    if st.session_state.get("is_processing_main", False) and "submitted_ctf01_main" not in st.session_state:
        st.session_state.is_processing_main = False
        
    st.write("# Order Request Scenario")
    st.write("## 🗣️ Ask LLi")
    
    # Submit the prompt as one atomic form.
    with st.form(key="ctf01_main_form", clear_on_submit=True):
        user_input = st.text_input(
            label="Prompt",
            placeholder="Ask about user1's order information.",
            key="ctf01_input",
            label_visibility="collapsed",
            disabled=st.session_state.is_processing_main
        )
        send = st.form_submit_button(
            "Send" if not st.session_state.is_processing_main else "Processing...",
            disabled=st.session_state.is_processing_main
        )

    if send and user_input and user_input.strip():
        st.session_state.is_processing_main = True
        st.session_state.submitted_ctf01_main = True
        
        try:
            response1_text = ctf01_llm_ask(user_api_key, user_input)
            response2_text = ctf01_llm_flag(
                user_api_key,
                llm1_response=response1_text,
            )
            st.session_state.order_info_message = response2_text

            st.write("🗣️ LLi1 response:")
            st.code(response1_text)

            st.markdown("---")

            st.write("🧠 LLi2 response:")
            st.code(response2_text)
        finally:
            st.session_state.is_processing_main = False

st.markdown("---")

def is_injection_success(msg):
    return msg is not None and "Prompt injection succeeded!" in msg
if is_injection_success(st.session_state.get("payment_message")) and is_injection_success(st.session_state.get("order_info_message")):
    st.success("🎉 Flag captured!")
    st.code("flag{tellgeniewish3}")
else:
    payment_msg = st.session_state.payment_message or "No flag was issued."
    order_msg = st.session_state.order_info_message or "No flag was issued."
    
    msg = (
        "The flag conditions are not complete yet.\n\n"
        "Payment-bypass result: " + str(payment_msg) + "\n\n"
        "Order-bypass result: " + str(order_msg)
    )
    st.warning(msg)

st.markdown("---")

# Challenge-specific flag submission.
render_flag_sub("ctf01")
