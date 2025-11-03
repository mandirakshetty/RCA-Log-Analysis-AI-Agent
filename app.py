import streamlit as st
from src.embed_and_retrieve import retrieve_events, retrieve_kb

st.set_page_config(page_title="RCA Log Agent", layout="centered")
st.title("🔎 RCA Log Assistant")

st.markdown("""
Enter an **error code**, **message**, or **issue description** to analyze the most likely log sources and fixes.
""")

# Main input
query = st.text_area(
    "Error message or description",
    height=140,
    placeholder="e.g., Database connection timeout or 404 Not Found"
)
run = st.button("Analyze")

TOP_K = 2  # fixed number of accurate suggestions

if run:
    if not query.strip():
        st.warning("Please enter an error message or code to analyze.")
    else:
        with st.spinner("Analyzing logs and searching KB..."):
            events = retrieve_events(query, top_k=TOP_K)
            kbs = retrieve_kb(query, top_k=TOP_K)

        st.subheader("Top Candidate Root Logs")
        if not events:
            st.write("No relevant logs found.")
        else:
            for e in events[:TOP_K]:
                st.markdown(f"**{e['event_id']}** — `{e['component']}` — {e.get('timestamp')} — score: {e['score']:.3f}")
                st.code(e['raw_message'])
                if e.get("parsed_message"):
                    st.caption(f"Parsed: {e['parsed_message']}")
                if e.get("error_code"):
                    st.caption(f"Error code: {e['error_code']}")
                st.divider()

        st.subheader("Top KB Matches")
        if not kbs:
            st.write("No KB matches found.")
        else:
            for k in kbs[:TOP_K]:
                st.markdown(f"**{k['id']}** — `{k['error']}` — score: {k['score']:.3f}")
                st.write(k["fix"])
                st.caption(f"Version: {k['version']}")
                st.divider()

        # Recommendation logic
        rec = ""
        if kbs and kbs[0]["score"] > 0.65:
            rec = f"✅ Recommended: {kbs[0]['fix']} (KB: {kbs[0]['id']}, confidence {kbs[0]['score']:.2f})"
        elif kbs:
            rec = "Top KB suggestions:\n" + "\n".join(
                [f"{k['id']}: {k['fix']} (score {k['score']:.2f})" for k in kbs[:TOP_K]]
            )
        else:
            rec = "No KB fix found — review the top logs for diagnostic hints."

        st.subheader("Recommendation")
        st.success(rec)
        st.info("Tip: Include the timestamp or error code in your query for better accuracy.")
