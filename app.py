
import os
from dotenv import load_dotenv
import streamlit as st

from relief.llm_reader import extract_messages
from relief.merge import merge_extraction, affected_areas
from relief.planner import build_plan
from relief.storage import save_report


# INITIAL CONFIGURATION
load_dotenv()

st.set_page_config(
    page_title="FloodRelief AI",
    page_icon="🌊",
    layout="wide"
)

st.title("🌊 FloodRelief AI")
st.caption("AI-assisted five-day flood relief planning • HackShpere 2026")


# SESSION STATE
if "state" not in st.session_state:
    st.session_state.state = None

if "trace" not in st.session_state:
    st.session_state.trace = []

if "plan" not in st.session_state:
    st.session_state.plan = None

if "call_number" not in st.session_state:
    st.session_state.call_number = 0

if "last_updated_areas" not in st.session_state:
    st.session_state.last_updated_areas = []


# HELPER FUNCTION
def validation_passed(plan):
    validation = plan.get("validation", {})
    return validation.get("valid", True)


# SIDEBAR
with st.sidebar:

    st.header("Model configuration")

    model = os.getenv("LLM_MODEL", "Not configured")

    st.write("Model:", model)

    st.write(
        "Endpoint:",
        os.getenv(
            "LLM_BASE_URL",
            "https://api.openai.com/v1"
        )
    )

    st.info(
        "Set credentials in .env. "
        "Do not paste API keys into the dashboard or commit them to Git."
    )

    st.markdown("---")
    st.markdown("**Pipeline**")

    st.write(
        "TXT → AI reader → facts → Python planners → validation → report"
    )


# LOAD MESSAGE PACK
st.subheader("1. Load the incoming message pack")

uploaded = st.file_uploader(
    "Upload a .txt file",
    type=["txt"]
)

default_text = ""

if uploaded:

    default_text = uploaded.getvalue().decode(
        "utf-8",
        errors="replace"
    )

elif os.path.exists("sample_messages.txt"):

    with open("sample_messages.txt", encoding="utf-8") as f:
        default_text = f.read()


raw = st.text_area(
    "Messages (you may also paste the text here)",
    value=default_text,
    height=240,
    help="The same processing command is used for the initial pack and later messages."
)


c1, c2 = st.columns([1, 1])


# GENERATE PLAN
with c1:

    if st.button(
        "Generate 5-day plan",
        type="primary",
        use_container_width=True
    ):

        if not raw.strip():

            st.error("Please upload or paste a message pack.")

        else:

            try:

                st.session_state.call_number += 1

                with st.spinner(
                    "AI is reading messages and extracting facts..."
                ):

                    extraction, trace = extract_messages(
                        raw,
                        st.session_state.call_number
                    )

                st.session_state.trace = [trace]

                st.session_state.state = merge_extraction(
                    extraction
                )

                st.session_state.plan = build_plan(
                    st.session_state.state
                )

                st.session_state.last_updated_areas = [
                    "shelter",
                    "food",
                    "transport",
                    "medical",
                    "budget",
                    "shifts"
                ]

                if validation_passed(st.session_state.plan):

                    st.success("Initial plan generated successfully.")

                else:

                    st.warning(
                        "Plan generated, but validation issues were found. "
                        "Please review the affected sections before approval."
                    )

            except Exception as e:

                st.error(f"Could not generate plan: {e}")


# RESET SESSION
with c2:

    if st.button(
        "Reset session",
        use_container_width=True
    ):

        for k in [
            "state",
            "trace",
            "plan",
            "call_number",
            "last_updated_areas"
        ]:

            st.session_state.pop(k, None)

        st.rerun()


# LIVE UPDATES
st.subheader("2. Process a new message / live update")

new_message = st.text_area(
    "Enter one new message",
    height=100,
    placeholder="Example: Supplier says the ration price is now Rs. 280 per kg from tomorrow."
)


if st.button(
    "Process new message",
    use_container_width=True
):

    if not st.session_state.state:

        st.warning("Generate the initial plan first.")

    elif not new_message.strip():

        st.warning("Enter a new message.")

    else:

        try:

            st.session_state.call_number += 1

            with st.spinner(
                "Reading the new message and updating affected sections..."
            ):

                extraction, trace = extract_messages(
                    new_message,
                    st.session_state.call_number
                )

            areas = affected_areas(extraction)

            st.session_state.trace.append(trace)

            st.session_state.state = merge_extraction(
                extraction,
                st.session_state.state
            )

            st.session_state.plan = build_plan(
                st.session_state.state
            )

            st.session_state.last_updated_areas = areas

            if validation_passed(st.session_state.plan):

                st.success(
                    "Update processed successfully. Python recalculated the plan."
                )

            else:

                st.warning(
                    "Update processed, but validation issues were found. "
                    "Review the rejected proposals and warnings before approval."
                )

        except Exception as e:

            st.error(f"Update failed safely: {e}")


# DISPLAY PLAN
if st.session_state.plan:

    p = st.session_state.plan

    st.markdown("---")
    st.subheader("3. Five-day operation overview")

    # VALIDATION STATUS
    if validation_passed(p):

        st.success("Plan validation passed.")

    else:

        st.error(
            "Plan requires review. One or more validation checks failed."
        )

    cols = st.columns(4)

    cols[0].metric(
        "Families",
        p["shelter"]["families"]
    )

    cols[1].metric(
        "People",
        p["shelter"]["people"]
    )

    cols[2].metric(
        "Food required",
        f'{p["food"]["total_kg"]:,.0f} kg'
    )

    cols[3].metric(
        "Volunteers/day",
        p["shifts"]["volunteers_required_per_day"]
    )

    st.caption(
        "Areas affected by the latest message: "
        + ", ".join(st.session_state.last_updated_areas)
    )


    # TABS
    tabs = st.tabs([
        "Shelter",
        "Food",
        "Transport",
        "Medical",
        "Budget",
        "Volunteer shifts",
        "Messages & evidence",
        "AI trace"
    ])


    # SHELTER
    with tabs[0]:

        st.subheader("Shelter")

        st.write(
            f'Families: **{p["shelter"]["families"]}** • '
            f'People: **{p["shelter"]["people"]}**'
        )

        st.write(
            f'Women and children: approximately '
            f'**{p["shelter"]["women_children_people"]}** '
            f'({p["shelter"]["women_children_percent"]}%).'
        )

        st.write(
            p["shelter"]["family_count_rule"]
        )

        st.dataframe(
            p["shelter"]["camp_allocations"],
            use_container_width=True,
            hide_index=True
        )

        st.write(
            "Total camp capacity:",
            p["shelter"]["total_capacity"]
        )

        if p["shelter"].get("warning"):

            st.warning(p["shelter"]["warning"])


    # FOOD
    with tabs[1]:

        st.subheader("Food")

        st.write(
            f'Required: **{p["food"]["total_kg"]:,.2f} kg**'
        )

        st.write(
            f'Latest extracted price: '
            f'**Rs. {p["food"]["price_per_kg"]:,.2f}/kg**'
        )

        st.write(
            f'Total cost: **Rs. {p["food"]["total_cost"]:,.2f}**'
        )

        st.write(
            f'Food fund remaining: '
            f'**Rs. {p["food"]["fund_remaining"]:,.2f}**'
        )


    # TRANSPORT
    with tabs[2]:

        st.subheader("Transport")

        # FLEET
        st.markdown("### Available fleet")

        st.dataframe(
            p["transport"]["fleet"],
            use_container_width=True,
            hide_index=True
        )

        # REJECTED PROPOSALS
        st.markdown("### Rejected transport proposals")

        rejected = p["transport"]["rejected_proposals"]

        if rejected:

            for proposal in rejected:

                st.error(
                    proposal.get(
                        "reason",
                        "This transport proposal was rejected."
                    )
                )

                if proposal.get("quantity_kg") is not None:

                    st.write(
                        f'Proposed quantity: '
                        f'**{proposal["quantity_kg"]:,.0f} kg**'
                    )

                if proposal.get("capacity_kg") is not None:

                    st.write(
                        f'Vehicle capacity: '
                        f'**{proposal["capacity_kg"]:,.0f} kg**'
                    )

                if proposal.get("minimum_trips") is not None:

                    st.write(
                        f'Minimum separate trips required: '
                        f'**{proposal["minimum_trips"]}**'
                    )

        else:

            st.success("No rejected transport proposals.")


        # ROAD CLOSURES
        st.markdown("### Road closures")

        closed_roads = p["transport"]["closed_roads"]

        if closed_roads:

            for road in closed_roads:

                st.write(f"🚧 {road}")

        else:

            st.success("No road closures reported.")


        # ACCESS RESTRICTIONS
        st.markdown("### Access restrictions")

        restrictions = p["transport"]["access_restrictions"]

        if restrictions:

            st.dataframe(
                restrictions,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.write("No access restrictions reported.")


        # COLD CHAIN VEHICLES
        st.markdown("### Cold-chain vehicle candidates")

        vehicles = p["medical"]["cold_chain_vehicle_candidates"]

        if vehicles:

            st.dataframe(
                vehicles,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.write("No suitable cold-chain vehicles found.")


        # TRIP ESTIMATES
        st.markdown(
            "### Trip estimates (each vehicle type used alone)"
        )

        st.dataframe(
            p["transport"]["vehicle_trip_estimates_for_all_food"],
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            p["transport"]["note"]
        )


        # TRANSPORT WARNINGS
        for warning in p["transport"]["warnings"]:

            st.warning(warning)


    # MEDICAL
    with tabs[3]:

        st.subheader("Medical")

        st.write(
            f'Medicine packs: **{p["medical"]["medicine_packs"]}**'
        )

        st.write(
            f'Medicine cost: '
            f'**Rs. {p["medical"]["medicine_total_cost"]:,.2f}**'
        )

        st.write(
            f'Medical fund remaining: '
            f'**Rs. {p["medical"]["fund_remaining"]:,.2f}**'
        )

        st.write(
            "Doctor end hour:",
            p["medical"]["doctor_end_hour"]
        )

        st.write(
            "Cold-chain required:",
            p["medical"]["cold_chain_required"]
        )

        st.write("Suitable vehicle candidates:")

        st.dataframe(
            p["medical"]["cold_chain_vehicle_candidates"],
            use_container_width=True,
            hide_index=True
        )


    # BUDGET
    with tabs[4]:

        st.subheader("Restricted donor funds")

        st.dataframe(
            [
                {
                    "Fund": "Food",
                    "Required": p["budget"]["food"]["required"],
                    "Available": p["budget"]["food"]["available"],
                    "Remaining": p["budget"]["food"]["remaining"]
                },
                {
                    "Fund": "Medical",
                    "Required": p["budget"]["medical"]["required"],
                    "Available": p["budget"]["medical"]["available"],
                    "Remaining": p["budget"]["medical"]["remaining"]
                },
                {
                    "Fund": "Shelter + transport",
                    "Required before transport": p["budget"]["shelter_transport"]["required"],
                    "Available": p["budget"]["shelter_transport"]["available"],
                    "Remaining before transport": p["budget"]["shelter_transport"]["remaining_before_transport"]
                }
            ],
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Donor pools are shown separately. "
            "The system does not transfer money between them."
        )


    # VOLUNTEER SHIFTS
    with tabs[5]:

        st.subheader("Volunteer shifts")

        shifts = p["shifts"]

        st.markdown("### Volunteer overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Volunteers available",
            shifts["volunteers_available"]
        )

        col2.metric(
            "Volunteers required per day",
            shifts["volunteers_required_per_day"]
        )

        col3.metric(
            "Number of camps",
            shifts["camp_count"]
        )

        st.markdown("---")

        st.markdown("### Shift arrangement")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Volunteers per camp per shift",
            shifts["volunteers_per_camp_per_shift"]
        )

        col2.metric(
            "Shifts per day",
            shifts["shifts_per_day"]
        )

        col3.metric(
            "Hours per shift",
            f'{shifts["shift_hours"]} hours'
        )

        st.markdown("---")

        st.markdown("### Working hours")

        col1, col2 = st.columns(2)

        col1.metric(
            "Maximum hours per volunteer",
            f'{shifts["max_hours_per_volunteer"]} hours'
        )

        col2.metric(
            "Camp operating hours",
            f'{shifts["camp_open_hour"]}:00 – '
            f'{shifts["camp_close_hour"]}:00'
        )

        st.markdown("---")

        st.markdown("### Doctor availability")

        doctor_hour = shifts["doctor_end_hour"]

        st.metric(
            "Doctor coverage ends at",
            f'{doctor_hour}:00' if doctor_hour is not None else "Not supplied"
        )

        st.info(
            shifts["schedule_note"]
        )

        if (
            shifts["volunteers_available"]
            >= shifts["volunteers_required_per_day"]
        ):

            st.success(
                "Available volunteers meet the daily requirement."
            )

        else:

            st.warning(
                "Additional volunteers are required to meet the daily requirement."
            )


    # MESSAGES AND EVIDENCE
    with tabs[6]:

        st.subheader("Message handling")

        st.write("Ignored / irrelevant messages")

        st.dataframe(
            p["ignored_messages"],
            use_container_width=True,
            hide_index=True
        )

        st.write("Evidence used")

        st.dataframe(
            p["source_evidence"],
            use_container_width=True,
            hide_index=True
        )

        st.write("Validation results")

        if p["validation"]["valid"]:

            st.success(
                "No hard validation issue detected by the current rule set."
            )

        else:

            for issue in p["validation"]["issues"]:

                st.error(issue)

        st.write("Rejected proposals")

        rejected_messages = p["validation"].get(
            "rejected_messages",
            []
        )

        if rejected_messages:

            st.dataframe(
                rejected_messages,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.success("No rejected proposals.")


    # AI TRACE
    with tabs[7]:

        st.subheader("Numbered model-call trace")

        for item in st.session_state.trace:

            with st.expander(
                f'Call {item["call"]} • '
                f'{item["model"]} • '
                f'{item["area"]}',
                expanded=False
            ):

                st.write("Input")
                st.code(item["input"])

                st.write("Output")
                st.code(item["output"])

                st.write(
                    "Input tokens:",
                    item["input_tokens"]
                )

                st.write(
                    "Output tokens:",
                    item["output_tokens"]
                )

                st.write(
                    "Total tokens:",
                    item["total_tokens"]
                )

                st.write(
                    "Elapsed seconds:",
                    item["elapsed_seconds"]
                )

                if item.get("token_note"):

                    st.warning(item["token_note"])

        totals = [
            x["total_tokens"]
            for x in st.session_state.trace
            if isinstance(x.get("total_tokens"), int)
        ]

        st.metric(
            "Total reported tokens (all calls)",
            sum(totals) if totals else "Not reported by provider"
        )

        st.caption(
            "Token values are taken from the model provider response; "
            "no estimated values are shown."
        )


    # DOWNLOAD REPORTS
    report_path, trace_path = save_report(
        p,
        st.session_state.trace,
        st.session_state.state
    )

    with open(report_path, "rb") as f:

        st.download_button(
            "Download final plan + trace (JSON)",
            f,
            file_name="final_report.json",
            mime="application/json"
        )

    with open(trace_path, "rb") as f:

        st.download_button(
            "Download trace only (JSON)",
            f,
            file_name="trace.json",
            mime="application/json"
        )


else:

    st.info(
        "Upload the message pack and click Generate 5-day plan to begin."
    )


# FOOTER
st.markdown("---")

st.caption(
    "Prototype note: this is decision-support software. "
    "A human relief coordinator must approve routes, dispatches, "
    "medical handling and final allocations."
)
