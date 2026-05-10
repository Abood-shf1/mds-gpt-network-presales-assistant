import sys
from pathlib import Path
from datetime import datetime

import streamlit as st

# Allow importing from src folder
BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR / "src"
sys.path.append(str(SRC_DIR))

from presales_assistant import (
    load_finetuned_model,
    search_products,
    build_product_context,
    build_prompt,
    generate_recommendation,
    build_deterministic_report,
)


OUTPUT_DIR = BASE_DIR / "outputs" / "streamlit_presales_reports"


st.set_page_config(
    page_title="MDS GPT",
    page_icon="🌐",
    layout="wide",
)


st.title("🌐 MDS GPT")
st.caption("Network Pre-Sales Assistant powered by local Cisco product knowledge and fine-tuned LLM")

@st.cache_resource
def load_model_once():
    tokenizer, model = load_finetuned_model()
    return tokenizer, model


def clean_unsafe_phrases(text):
    unsafe_phrases = [
        "validated last verified date",
        "confirmed as compatible",
        "approved solution",
        "final solution",
        "confirmed solution",
        "validated solution",
    ]

    for phrase in unsafe_phrases:
        text = text.replace(phrase, "requires validation")

    return text


with st.sidebar:
    st.header("Demo Notes")
    st.write(
        "This demo uses a local Cisco product knowledge base and a fine-tuned small LLM "
        "to generate Pre-Sales recommendation reports."
    )

    st.warning(
        "Production note: Final BoQ recommendations must be validated by Pre-Sales/Technical teams "
        "using Cisco official sources, CCW, and EoS/EoL checks."
    )

    show_context = st.checkbox("Show retrieved product context", value=True)


default_requirement = (
    "Customer needs 48 access ports with PoE for IP phones and wireless access points."
)

customer_requirement = st.text_area(
    "Customer Requirement",
    value=default_requirement,
    height=120,
)


if st.button("Generate Pre-Sales Recommendation", type="primary"):
    if not customer_requirement.strip():
        st.error("Please enter a customer requirement.")
    else:
        with st.spinner("Loading model and generating recommendation..."):
            tokenizer, model = load_model_once()

            search_results = search_products(customer_requirement, top_k=3)
            product_context = build_product_context(search_results)
            prompt = build_prompt(customer_requirement, product_context)

            model_summary = generate_recommendation(tokenizer, model, prompt)
            model_summary = clean_unsafe_phrases(model_summary)

            final_report = build_deterministic_report(
                customer_requirement=customer_requirement,
                search_results=search_results,
                model_summary=model_summary,
            )

        st.success("Recommendation generated successfully.")

        st.subheader("Pre-Sales Recommendation Report")
        st.markdown(final_report)

        if show_context:
            st.subheader("Retrieved Cisco Product Context")
            st.code(product_context, language="text")

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = OUTPUT_DIR / f"streamlit_presales_report_{timestamp}.md"

        with open(output_file, "w", encoding="utf-8") as file:
            file.write(final_report)

        st.info(f"Report saved to: {output_file}")

        st.download_button(
            label="Download Report as Markdown",
            data=final_report,
            file_name=f"presales_report_{timestamp}.md",
            mime="text/markdown",
        )