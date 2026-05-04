import streamlit as st
import streamlit.components.v1 as components
from few_shot import FewShotPosts
from post_generator import generate_post, evaluate_post

# Configure page
st.set_page_config(page_title="LinkedIn Post Generator", layout="wide")

# Options for dropdowns
length_options = ["Short", "Medium", "Long"]
language_options = ["English", "Hinglish"]
tone_options = ["Professional", "Casual & Authentic", "Storytelling", "Controversial / Hot Take", "Humorous"]

# Custom SaaS CSS safely compatible with Light/Dark Mode
st.markdown("""
<style>
    /* Clean up default Streamlit padding */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
    }

    /* Style primary button to look like a premium SaaS button */
    .stButton>button {
        background: linear-gradient(135deg, #0a66c2 0%, #004182 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.75rem 1.5rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px -1px rgba(10, 102, 194, 0.2);
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px -2px rgba(10, 102, 194, 0.3);
        border: none;
        color: white !important;
    }

    div[data-testid="stMetricValue"] {
        color: #0a66c2;
        font-weight: 800;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_few_shot():
    return FewShotPosts()

def init_session_state():
    if "history" not in st.session_state:
        st.session_state.history = []

def render_linkedin_mockup(post_text):
    """Renders a beautiful live preview of the post as it would look on LinkedIn"""
    
    formatted_text = post_text.replace('\n', '<br>')
    
    html = f"""
    <div style="
        background: #ffffff; 
        border-radius: 12px; 
        padding: 20px; 
        box-shadow: 0 4px 12px rgba(0,0,0,0.08); 
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        color: #333333;
        margin-top: 10px;
    ">
        <!-- Header: Profile Pic & Details -->
        <div style="display: flex; align-items: center; margin-bottom: 12px;">
            <div style="width: 48px; height: 48px; border-radius: 50%; background: linear-gradient(135deg, #e0e0e0, #bdbdbd); margin-right: 12px; display: flex; align-items: center; justify-content: center; overflow: hidden;">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#666" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
            </div>
            <div>
                <div style="font-weight: 600; font-size: 15px; color: #000000;">Jane Doe</div>
                <div style="font-size: 12px; color: #666666;">Software Engineer | Content Creator</div>
                <div style="font-size: 12px; color: #888888;">Just now • 🌎</div>
            </div>
        </div>
        
        <!-- Post Body -->
        <div style="font-size: 14px; line-height: 1.5; color: #000000; margin-bottom: 16px;">
            {formatted_text}
        </div>
        
        <!-- Footer / Engagement Bar -->
        <div style="border-top: 1px solid #ebebeb; padding-top: 12px; display: flex; justify-content: space-between; color: #666666; font-size: 13px; font-weight: 600;">
            <div style="display: flex; align-items: center; gap: 6px; cursor: pointer;">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3zM7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3"/></svg> Like
            </div>
            <div style="display: flex; align-items: center; gap: 6px; cursor: pointer;">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg> Comment
            </div>
            <div style="display: flex; align-items: center; gap: 6px; cursor: pointer;">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg> Share
            </div>
            <div style="display: flex; align-items: center; gap: 6px; cursor: pointer;">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg> Send
            </div>
        </div>
    </div>
    """
    
    height = 200 + (len(post_text) // 50) * 20
    components.html(html, height=height)

# Main app
def main():
    init_session_state()
    fs = get_few_shot()
    tags = fs.get_tags()

    # Fixed header text visibility by using natively responsive Streamlit styling
    title_svg = """
    <div style='display: flex; align-items: center; gap: 12px; margin-bottom: 20px;'>
        <div style='background: #0a66c2; padding: 10px; border-radius: 12px; display: flex;'>
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
        </div>
        <div>
            <h1 style='margin: 0; color: var(--text-color);'>PostForge Pro</h1>
            <p style='margin: 0; color: var(--text-color); opacity: 0.7; font-size: 15px;'>Craft viral LinkedIn content tailored to your brand.</p>
        </div>
    </div>
    """
    st.markdown(title_svg, unsafe_allow_html=True)
    
    # Layout Split: Form on Left, Output/Preview on Right
    left_col, right_col = st.columns([1, 1.2], gap="large")

    with left_col:
        st.markdown("<h3 style='color: var(--text-color); font-size: 18px; margin-bottom: 15px;'>Post Parameters</h3>", unsafe_allow_html=True)
        
        selected_tag = st.selectbox("Topic", options=tags)
        selected_audience = st.text_input("Target Audience", value="General Network", help="Who is this post for? e.g. Recruiters, Founders, Junior Devs")
        selected_length = st.selectbox("Length", options=length_options)
        selected_tone = st.selectbox("Tone / Voice", options=tone_options)
        selected_language = st.selectbox("Language", options=language_options)
        
        st.markdown("<br>", unsafe_allow_html=True)

        generate = st.button("Generate Post", use_container_width=True, type="primary")

    with right_col:
        st.markdown("<h3 style='color: var(--text-color); font-size: 18px; margin-bottom: 15px;'>Live Preview</h3>", unsafe_allow_html=True)
        
        if generate:
            with st.spinner("Analyzing data and generating..."):
                try:
                    # 1. Generate Post
                    post = generate_post(selected_length, selected_language, selected_tag, selected_tone, selected_audience)
                    
                    # 2. Evaluate Post (Viral Score)
                    evaluation = evaluate_post(post)
                    
                    # Save to history
                    st.session_state.history.insert(0, {
                        "topic": selected_tag,
                        "tone": selected_tone,
                        "text": post,
                        "score": evaluation.get("score", "N/A"),
                        "feedback": evaluation.get("feedback", "")
                    })

                    # Render UI
                    st.success("Analysis Complete!")
                    
                    # Show Metrics
                    metric_col1, metric_col2 = st.columns([1, 3])
                    metric_col1.metric(label="Viral Potential Score", value=f"{evaluation.get('score', '--')} / 100")
                    metric_col2.info(f"**AI Feedback:** {evaluation.get('feedback', 'Great post!')}")
                    
                    # Show LinkedIn Styled Mockup
                    render_linkedin_mockup(post)
                    
                    # Raw Code for copying
                    with st.expander("Show Raw Markdown for Copying"):
                        st.code(post, language="markdown")
                
                except Exception as e:
                    st.error(f"Failed to generate post: {str(e)}")
                    st.info("Make sure your API key in the .env file is correct.")
        
        elif len(st.session_state.history) == 0:
            st.info("Configure your parameters on the left and hit hit Generate to see your live preview here.")
        else:
            # If nothing is generating right now but we have history, show the last generated post
            last_post = st.session_state.history[0]
            metric_col1, metric_col2 = st.columns([1, 3])
            metric_col1.metric(label="Viral Potential Score", value=f"{last_post.get('score', '--')} / 100")
            metric_col2.info(f"**AI Feedback:** {last_post.get('feedback', 'Great post!')}")
            render_linkedin_mockup(last_post['text'])
            with st.expander("Show Raw Markdown for Copying"):
                st.code(last_post['text'], language="markdown")

    # Render History at Bottom
    if len(st.session_state.history) > 1:
        st.markdown("---")
        
        history_svg = """
        <div style='display: flex; align-items: center; gap: 8px; margin-bottom: 10px;'>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>
            <h3 style='margin: 0; color: var(--text-color);'>Session History</h3>
        </div>
        """
        st.markdown(history_svg, unsafe_allow_html=True)
        
        for i, draft in enumerate(st.session_state.history[1:]):
            with st.expander(f"Draft {len(st.session_state.history) - i - 1}: {draft['topic']} ({draft['tone']}) - Score: {draft.get('score', '--')}"):
                st.code(draft['text'], language="markdown")

if __name__ == "__main__":
    main()
