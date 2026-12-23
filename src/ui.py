from pathlib import Path

import streamlit as st


def style():
    css = (Path(__file__).resolve().parents[1] / "assets/style.css").read_text(
        encoding="utf8"
    )
    st.html(f"<style>{css}</style>")


def render(turn, key, lang):
    with st.chat_message("user"):
        st.text(turn["question"])
    with st.chat_message("assistant", avatar=":material/auto_awesome:"):
        st.caption(metrics(turn))
        st.markdown(turn["answer"])
        content = turn["answer"]
        if turn["search"]:
            content += "".join(f"\n\n{label}\n{text}" for label, text in turn["hits"])
        controls(data={"text": content, "lang": lang}, key=key)
        if turn["hits"]:
            with st.expander("Source passages", expanded=turn["search"]):
                for label, text in turn["hits"]:
                    st.caption(label)
                    st.text(text)


def export(turns):
    sections = []
    for turn in turns:
        sources = "\n\n".join(f"{label}\n\n{text}" for label, text in turn["hits"])
        sections.append(
            f"## You\n\n{turn['question']}\n\n## {turn['model']}\n\n{turn['answer']}\n\n{sources}"
        )
    return "\n\n---\n\n".join(sections)


def welcome(sample, doc):
    st.html(
        '<div class="intro"><small>SHAFAN &nbsp; / &nbsp; WORKSPACE</small><h1>'
        + ("Explore your notes." if doc else "What’s on your mind?")
        + "</h1></div>"
    )
    if sample:
        st.write("Try a question from the sample machine learning notes.")
        items = [
            ("Precision", "What is precision?"),
            ("Recall", "How is recall calculated?"),
            ("Overfitting", "How can I spot overfitting?"),
            ("Data leakage", "How can I avoid data leakage?"),
        ]
    elif doc:
        st.write("Use specific terms from your document to find supporting passages.")
        return None
    else:
        st.write("Choose a starting point or ask your own question.")
        items = [
            ("Learn", "Explain quantum computing in simple terms."),
            ("Code", "Write Python to convert JSON to CSV."),
            ("Optimize", "Suggest five ways to speed up SQL queries."),
            ("Write", "Draft an email asking for feedback on a project."),
        ]
    cols = st.columns(2)
    for i, (label, q) in enumerate(items):
        if cols[i % 2].button(f"**{label}**\n\n{q}", width="stretch"):
            return q


controls = st.components.v2.component(
    "chat_tools",
    html='<span role="status"></span>',
    css="""
button{font:inherit;font-size:.86rem;background:transparent;color:inherit;border:1px solid currentColor;border-radius:12px;padding:5px 12px;margin-right:8px;cursor:pointer}
button:hover{background:#43bb9d24} span{font-size:.82rem}
""",
    js=(Path(__file__).resolve().parents[1] / "assets/controls.js").read_text(
        encoding="utf8"
    ),
)


def metrics(turn):
    stats = turn.get("stats", {})
    parts = [turn["model"]]
    if "seconds" in stats:
        parts.append(f"{stats['seconds']:.2f} s")
    for key in ("input", "output"):
        if stats.get(key) is not None:
            parts.append(f"{stats[key]} {key} tokens")
    return "   ·   ".join(parts)
