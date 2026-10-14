"""
Streamlit Web UI for System Design Graph-RAG.
Run with: streamlit run app.py
"""
import streamlit as st
import time

# Page configuration
st.set_page_config(
    page_title="Graph-RAG System Design Assistant",
    page_icon="🕸️",
    layout="wide"
)

# Cache system components so Streamlit doesn't reload on every button click
@st.cache_resource(show_spinner="Booting Graph-RAG Engine & Vector Stores...")
def init_system():
    from api.dependencies import get_system_components
    return get_system_components()

components = init_system()
retriever = components["retriever"]
graph_querier = components["graph_querier"]
answer_gen = components["answer_gen"]

# --- SIDEBAR CONFIGURATION ---
st.sidebar.title("⚙️ RAG Engine Settings")

rag_mode = st.sidebar.radio(
    "Select Retrieval Mode:",
    ["🕸️ Graph-Augmented RAG", "📄 Vanilla Hybrid RAG (Dense + BM25)"],
    index=0
)

top_k = st.sidebar.slider("Top Passages (Top-K):", min_value=1, max_value=8, value=3)

st.sidebar.markdown("---")
st.sidebar.subheader("📊 System Stats")
st.sidebar.write(f"• **Indexed Nodes**: {graph_querier.graph.number_of_nodes()}")
st.sidebar.write(f"• **Indexed Edges**: {graph_querier.graph.number_of_edges()}")
st.sidebar.write("• **Vector Dimension**: 384 (all-MiniLM-L6-v2)")
st.sidebar.write("• **Fusion Algorithm**: Reciprocal Rank Fusion (k=60)")

# --- MAIN APP HEADER ---
st.title("🕸️ System Design Graph-RAG Engine")
st.markdown(
    "*Query 25 canonical distributed systems and AI systems research papers using "
    "**Qdrant Dense Search**, **BM25 Keyword Search**, and a **Knowledge Graph**.*"
)

# Example questions dropdown
example_prompts = [
    "How does Dynamo maintain availability and handle failure detection?",
    "What are vector clocks and how are they used for conflict resolution?",
    "How does LLM-as-a-judge evaluate bias and consistency?",
    "Explain anti-entropy and Merkle trees in Amazon Dynamo."
]

selected_example = st.selectbox("💡 Choose an example query or type your own below:", [""] + example_prompts)

query_input = st.text_input(
    "Ask a Technical System Design Question:",
    value=selected_example if selected_example else ""
)

if st.button("🚀 Execute Query", type="primary"):
    if not query_input.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Retrieving evidence & traversing Knowledge Graph..."):
            start_time = time.time()

            # 1. Retrieve text chunks
            top_chunks = retriever.retrieve(query=query_input, top_k=top_k)

            # 2. Extract graph reasoning context if mode enabled
            enable_graph = "Graph-Augmented" in rag_mode
            graph_context = ""
            if enable_graph:
                graph_context = graph_querier.extract_graph_context(query_input)

            # 3. Generate Answer
            response = answer_gen.generate(
                question=query_input,
                retrieved_chunks=top_chunks,
                graph_context=graph_context
            )
            latency = time.time() - start_time

        # Display Latency & Mode pill
        st.success(f"Execution completed in **{latency:.3f} seconds** ({rag_mode})")

        # Two-Column Layout
        col1, col2 = st.columns([3, 2])

        with col1:
            st.subheader("💡 Synthesized Answer")
            st.markdown(response["answer"])

            st.markdown("---")
            st.subheader("📑 Primary Document Citations")
            for idx, cite in enumerate(response["citations"], 1):
                chunk_obj = top_chunks[idx - 1][0]
                with st.expander(f"Passage #{idx}: {cite['source']} (RRF Score: {cite['rrf_score']:.5f})"):
                    st.caption(f"**Chunk ID**: `{cite['chunk_id']}` | **Position**: Chunk #{chunk_obj.metadata.get('chunk_index')} of {chunk_obj.metadata.get('total_chunks')}")
                    st.write(chunk_obj.text)

        with col2:
            st.subheader("🕸️ Knowledge Graph Traversal")
            if enable_graph and graph_context:
                st.info("Discovered semantic paths and relational neighborhoods from query entities:")
                st.code(graph_context, language="markdown")
            elif enable_graph and not graph_context:
                st.warning("No explicit graph entities matched this query. Falling back strictly to hybrid passages.")
            else:
                st.write("Graph augmentation is disabled in Vanilla mode.")

            # Interactive Multi-Hop Path Finder
            st.markdown("---")
            st.subheader("🔍 Interactive Entity Path Finder")
            all_nodes = sorted(list(graph_querier.graph.nodes))
            c_a, c_b = st.columns(2)
            src_node = c_a.selectbox("Source Entity", all_nodes, index=all_nodes.index("DYNAMO") if "DYNAMO" in all_nodes else 0)
            dst_node = c_b.selectbox("Target Entity", all_nodes, index=all_nodes.index("CONSISTENCY") if "CONSISTENCY" in all_nodes else 1)

            if st.button("Find Reasoning Path"):
                path_steps = graph_querier.find_shortest_path(src_node, dst_node)
                if path_steps:
                    st.success(f"Shortest path discovered ({len(path_steps)} hop):")
                    for step in path_steps:
                        st.markdown(f"**`({step['source']})`** $\\xrightarrow{{\\text{{{step['relation']}}}}}$ **`({step['target']})`** *(Weight: {step['weight']})*")
                else:
                    st.error(f"No semantic path found between {src_node} and {dst_node}.")