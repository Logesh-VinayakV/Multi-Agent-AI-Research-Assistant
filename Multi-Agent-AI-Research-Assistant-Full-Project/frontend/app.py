import requests
import streamlit as st

st.set_page_config(page_title="Multi-Agent Research Assistant", page_icon="📚", layout="wide")
API = st.sidebar.text_input("Backend API URL", "http://localhost:8000/api")
st.title("Multi-Agent AI Research Assistant")
st.caption("Upload research documents, retrieve evidence with RAG, and run a planner–researcher–writer–critic workflow.")
st.sidebar.markdown("### Workflow")
st.sidebar.markdown("1. Planner\n2. Evidence researcher\n3. Research writer\n4. Critical reviewer")
tab1, tab2 = st.tabs(["Document library", "Research workspace"])
with tab1:
    st.subheader("Upload research material")
    file = st.file_uploader("PDF, DOCX, TXT or Markdown", type=["pdf","docx","txt","md"])
    if st.button("Index document", disabled=file is None):
        try:
            response = requests.post(f"{API}/documents", files={"file":(file.name,file.getvalue())}, timeout=180)
            response.raise_for_status()
            st.success(response.json())
        except Exception as exc:
            st.error(str(exc))
    st.subheader("Indexed documents")
    if st.button("Refresh library"):
        st.rerun()
    try:
        docs = requests.get(f"{API}/documents", timeout=10).json()
        st.dataframe(docs, use_container_width=True)
    except Exception as exc:
        st.info(f"Backend not available yet: {exc}")
with tab2:
    st.subheader("Ask a research question")
    question = st.text_area("Research question", placeholder="Compare the methods and findings across the uploaded papers.", height=120)
    max_sources = st.slider("Maximum sources to show", 1, 12, 6)
    if st.button("Run multi-agent research", type="primary", disabled=len(question.strip()) < 5):
        with st.spinner("Planner, researcher, writer and critic agents are working…"):
            try:
                response = requests.post(f"{API}/research", json={"question":question,"max_sources":max_sources}, timeout=240)
                response.raise_for_status()
                result = response.json()
                st.markdown("### Research synthesis")
                st.markdown(result["answer"])
                with st.expander("Agent plan"):
                    st.write(result["plan"])
                with st.expander("Retrieved evidence and sources"):
                    for i, source in enumerate(result["sources"], 1):
                        st.markdown(f"**Source {i}: {source['filename']}** · similarity {source['score']:.3f}")
                        st.write(source["chunk_text"])
                with st.expander("Critic / verification review"):
                    st.write(result["verification"])
            except Exception as exc:
                st.error(str(exc))
st.divider()
st.caption("Academic research aid only. Verify every citation and claim against original publications.")
