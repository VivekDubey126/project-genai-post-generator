import streamlit as st
from few_shot import FewShotPosts
from post_generator import generate_post


# Options for dropdowns
length_options = ["Short", "Medium", "Long"]
language_options = ["English", "Hinglish"]
tone_options = ["Professional", "Casual & Authentic", "Storytelling", "Controversial / Hot Take", "Humorous"]

# Configure page
st.set_page_config(page_title="LinkedIn Post Generator", layout="wide")


# Cache the FewShotPosts loading to improve speed
@st.cache_resource
def get_few_shot():
    return FewShotPosts()

def init_session_state():
    if "history" not in st.session_state:
        st.session_state.history = []

# Main app layout
def main():
    init_session_state()
    fs = get_few_shot()
    tags = fs.get_tags()

    title_svg = """
    <div style='display: flex; align-items: center; gap: 10px; margin-bottom: 5px;'>
        <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
        <h1 style='margin: 0;'>Viral LinkedIn Post Generator</h1>
    </div>
    """
    st.markdown(title_svg, unsafe_allow_html=True)
    st.markdown("Craft high-engagement posts tailored to your brand voice and audience.")
    
    st.markdown("---")

    # Define User Inputs in Columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        selected_tag = st.selectbox("Topic", options=tags)
        selected_audience = st.text_input("Target Audience", value="General Network", help="Who is this post for? e.g. Recruiters, Founders, Junior Devs")

    with col2:
        selected_length = st.selectbox("Length", options=length_options)
        selected_tone = st.selectbox("Tone / Voice", options=tone_options)

    with col3:
        selected_language = st.selectbox("Language", options=language_options)
        
    st.markdown("<br>", unsafe_allow_html=True)

    # Generate Button
    if st.button("Generate Post", use_container_width=True, type="primary"):
        with st.spinner("Writing your post... Please wait"):
            try:
                post = generate_post(selected_length, selected_language, selected_tag, selected_tone, selected_audience)
                
                # Save to history
                st.session_state.history.insert(0, {
                    "topic": selected_tag,
                    "tone": selected_tone,
                    "text": post
                })

                st.success("Post generated successfully!")
                st.code(post, language="markdown")
            
            except Exception as e:
                st.error(f"Failed to generate post: {str(e)}")
                st.info("Make sure your API key in the .env file is correct.")

    # Render History
    if len(st.session_state.history) > 0:
        st.markdown("---")
        
        history_svg = """
        <div style='display: flex; align-items: center; gap: 8px; margin-bottom: 10px;'>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>
            <h3 style='margin: 0;'>Session History</h3>
        </div>
        """
        st.markdown(history_svg, unsafe_allow_html=True)
        
        for i, draft in enumerate(st.session_state.history):
            with st.expander(f"Draft {len(st.session_state.history) - i}: {draft['topic']} ({draft['tone']})"):
                st.code(draft['text'], language="markdown")


# Run the app
if __name__ == "__main__":
    main()
