# MDS GPT - Network Pre-Sales Assistant

MDS GPT is a prototype AI assistant designed to support networking Pre-Sales activities.  
The project combines a fine-tuned small language model with a local Cisco product knowledge base to generate structured Pre-Sales recommendation reports.

## Project Status

This project is currently a working proof of concept.

Current capabilities:

- Fine-tuned small LLM for networking documentation style
- Cisco product retrieval from local CSV knowledge base
- Deterministic product suitability checking
- Structured Pre-Sales recommendation reports
- Validation and safety notes before BoQ submission
- Batch testing for multiple customer requirements
- Streamlit demo interface

## Main Use Case

The assistant accepts customer requirements such as:

```text
Customer needs 48 access ports with PoE for IP phones and wireless access points.

valid prompts //////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////

Customer needs 48 access ports with PoE for IP phones and wireless access points.
Customer needs 24 access ports with PoE for small branch users.
Customer needs 48 access ports without PoE for office users.
Customer needs an access switch for 24 non-PoE users.
Customer needs a higher-scale access switch with 48 ports, PoE, stacking, and advanced Layer 3 features.
Customer needs a branch router for SD-WAN connectivity.
Customer needs a medium branch WAN edge router with SD-WAN support.
Customer needs an enterprise access switch with 48 ports, PoE, modular uplinks, and stacking support.
Customer needs a small branch access switch for 24 users and IP phones.
Customer needs a non-PoE 48-port access switch for wired office users.
Customer needs a Cisco router for branch WAN edge with SD-WAN support and modular interface options.
Customer needs a 48-port access switch with advanced Layer 3 features and PoE support.

Valid prompt style:

Customer needs + number of ports + PoE or non-PoE + use case + switch/router role.
/////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////////

important Production Note

This project should not be used as a final BoQ approval tool without validation.

Before using any recommendation in a customer proposal, the Pre-Sales or Technical team must validate:

Exact Cisco SKU
PoE budget
Power supply
Uplink module
License tier
Cisco CCW availability
EoS/EoL status
Internal technical approval
Why Product Data Is Not Hardcoded Into the LLM

The fine-tuned model is used for documentation style and professional wording.
Product facts are retrieved from a local product knowledge base because Cisco product specifications, lifecycle status, licensing, and availability can change.

This design allows the product database to be updated without retraining the model.

Current Limitation

The product knowledge base currently contains limited Cisco sample data.
To move toward production, the Pre-Sales and Technical teams should expand and verify the product database across all required vendors and product families.
Also there should be a AI team to handle the high demand and the huge informations for the vendors

Run the Streamlit Demo
streamlit run app/streamlit_presales_demo.py
Run Batch Test
python src/11_batch_presales_test.py

created and coded by 
 Eng Abdelrahman Alshurafa