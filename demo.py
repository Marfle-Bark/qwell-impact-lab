"""Demo backup mode: save real results once, replay them if the API fails on stage.

Owner: roadkill. gateway.ask() calls these; see "Demo backup mode" in AGENTS.md.
DEMO_RECORD=1 saves each result; DEMO_MODE=1 replays them with no API calls.
"""

import os
from pathlib import Path

from pydantic import BaseModel

SAVED = Path(__file__).parent / "demo_saved"


def replaying() -> bool:
    return os.environ.get("DEMO_MODE") == "1"


def recording() -> bool:
    return os.environ.get("DEMO_RECORD") == "1"


def save(name: str, result: BaseModel) -> None:
    """Save a result under a name, but only while DEMO_RECORD=1."""
    if recording():
        SAVED.mkdir(exist_ok=True)
        (SAVED / f"{name}.json").write_text(result.model_dump_json(indent=2))


def load[T: BaseModel](name: str, model: type[T]) -> T:
    """Return the saved result for a name, as the given Pydantic model."""
    path = SAVED / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(
            f"No saved demo result for '{name}'. Run the flow once with DEMO_RECORD=1."
        )
    return model.model_validate_json(path.read_text())


# --- Gift demo screen (Track 1 minimum demo) ---
# Run with: uv run streamlit run demo.py
# Only runs as a Streamlit page; gateway's `import demo` never reaches it.
def _gift_screen() -> None:
    import streamlit as st

    import gateway
    import logic

    notice_default = (
        "Dec 10, 2026. Juniper Circle gave $250 for volunteer training. Gift reference DEMO-017."
    )
    st.set_page_config(page_title="QWELL gift log")
    ss = st.session_state
    ss.setdefault("ledger", [])
    ss.setdefault("row", None)
    ss.setdefault("flag", "")
    ss.setdefault("held", [])
    ss.setdefault("unsupported", {})
    ss.setdefault("baseline", gateway.usage_totals())

    with st.sidebar:
        st.subheader("Big red button")
        if logic.paused():
            st.error("Paused: no Claude calls and no outbox drafts.")
            if st.button("Resume"):
                logic.set_paused(False)
                st.rerun()
        elif st.button("Pause everything", type="primary"):
            logic.set_paused(True)
            st.rerun()
        now, base = gateway.usage_totals(), ss.baseline
        st.caption(
            f"This demo: {now['calls'] - base['calls']} Claude calls, "
            f"{now['input_tokens'] - base['input_tokens']:,} tokens in, "
            f"{now['output_tokens'] - base['output_tokens']:,} out, "
            f"${now['cost_usd'] - base['cost_usd']:.4f}"
        )

    st.title("QWELL gift log")
    if logic.demo_mode():
        st.info("Demo backup mode: showing results saved earlier, not live API calls.")

    st.subheader("1. Paste a gift notice")
    notice = st.text_area("Gift notice", notice_default, height=80)
    if st.button("Read notice"):
        # One notice per line; a repeat, in this paste or already exported, is held.
        ss.row, ss.flag, seen = None, "", list(ss.ledger)
        for line in [x for x in notice.splitlines() if x.strip()]:
            row = logic.parse_gift(line)  # on this laptop, no Claude call
            if logic.record_gift(row, seen).duplicate:
                ss.held = [*ss.held, row]  # never reaches Approve: no second row or thank-you
                ss.flag = (
                    f"Duplicate held for review: {row.reference or 'this gift'} appears more "
                    "than once. Nothing was added and no new thank-you was drafted."
                )
            elif ss.row is None:
                ss.row = row
                seen.append(row)

    if ss.flag:
        st.warning(ss.flag, icon="⚠️")

    row = ss.row
    if row:
        st.subheader("2. Check the row, then approve it")
        left, right = st.columns(2)
        with left:
            st.caption("Source")
            st.code(row.source, language=None)
            st.caption("Read on this laptop. The donor's name is never sent to Claude.")
        with right:
            row.date = st.text_input("Date", row.date)
            row.donor = st.text_input("Donor", row.donor)
            row.amount = st.number_input("Amount ($)", value=row.amount, step=1.0)
            row.purpose = st.text_input("Stated purpose", row.purpose)
            row.reference = st.text_input("Reference", row.reference)
        if st.button("Approve row", type="primary"):
            check = logic.record_gift(row, ss.ledger)
            if check.duplicate:
                ss.held = [*ss.held, row]
                ss.flag = (
                    f"Duplicate flagged for review: {row.reference or 'this gift'} is already "
                    "in the export. Nothing was added and no new thank-you was drafted."
                )
            else:
                new = row.model_copy()
                try:
                    new.thank_you, bad = logic.draft_thank_you(new)
                    ss.unsupported[new.reference] = bad
                except Exception as e:  # Paused, NeedsPerson, or the API failing
                    st.error(f"No thank-you drafted: {e}")
                ss.ledger = [*check.ledger[:-1], new]
            ss.row = None
            st.rerun()

    if ss.ledger:
        st.subheader("3. Export")
        total = sum(r.amount for r in ss.ledger)
        a, b = st.columns(2)
        a.metric("Gifts in export", f"{len(ss.ledger)}", f"${total:,.2f} total", delta_color="off")
        b.metric("Held for review (duplicates)", len(ss.held))
        for h in ss.held:
            st.error(
                f"Held for review, not exported: {h.date} · {h.donor} · ${h.amount:,.2f} · "
                f"{h.reference}. Same gift as one already in the export.",
                icon="⚠️",
            )
        for i, r in enumerate(ss.ledger):
            st.markdown(
                f"**{r.date} · {r.donor} · ${r.amount:,.2f} · {r.purpose} · {r.reference}**"
            )
            r.thank_you = st.text_area(
                "Thank-you draft (edit before approving)", r.thank_you, key=f"ty{i}", height=180
            )
            if ss.unsupported.get(r.reference):
                st.warning(f"Check these numbers: {', '.join(sorted(ss.unsupported[r.reference]))}")
        st.download_button(
            "Download CSV", logic.export_csv(ss.ledger), "qwell_gifts.csv", "text/csv"
        )
        st.caption(
            "Nothing is sent from here. A person approves each thank-you before it goes out."
        )

    with st.expander("What we sent to Claude"):
        sent = logic.last_sent()
        if not sent:
            st.caption("Nothing yet.")
        for text in sent:
            st.code(text, language=None)


if __name__ == "__main__":
    _gift_screen()
