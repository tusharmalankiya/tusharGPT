from dotenv import load_dotenv
load_dotenv()
# from llm.local import rag
from llm.gemini import rag, refine_query
from database.queries import save_conversation
# from llm.gemini import faiss_rag as rag
# from llm.local import faiss_rag as rag
import uuid
import streamlit as st

st.title("TusharGPT", text_alignment="center")
with st.expander("⚠️ Disclaimer"):
    st.write("I am an AI-powered digital representation of Tushar Malankiya, designed to answer questions about his background, education, professional experience, technical skills, and projects. My responses are generated using the information available in my knowledge base and may not always reflect the latest updates or complete details. I strive to provide accurate and relevant information, but responses should not be considered an official verification of qualifications, experience, or achievements. If certain information is unavailable or unclear, I will acknowledge it rather than make assumptions. For accurate, updated, or official information, please contact Tushar directly.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []
    with st.chat_message('assistant'):
        message_placeholder = st.empty()
        message = """
            Welcome to my AI-powered portfolio assistant!

            I'm a digital representation of Tushar, here to help you learn more about my professional journey, technical expertise, education, and projects.

            What would you like to know?
            - 💼 Experience: My professional background and work experience.
            - 🎓 Education: My academic background and qualifications.
            - 🛠️ Technical Skills: Technologies, tools, and frameworks I work with.
            - 🚀 Projects: My personal, academic, and professional projects.
            - 🏆 Achievements: My certifications and accomplishments.
            - 🎯 Career Interests: My professional interests and aspirations.
            
            Feel free to ask me anything about my background!

            Note: My responses are based on the information available in my knowledge base. If something isn't documented, I'll let you know rather than guess.

            Let's connect and explore my journey!
        """
        message_placeholder.markdown(message)

if 'history' not in st.session_state:
    st.session_state['history'] = []

if 'uuid' not in st.session_state:
    st.session_state['uuid'] = str(uuid.uuid4())

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


if user_query := st.chat_input("Ask me"):
    with st.chat_message("user"):
        st.markdown(user_query)

    st.session_state.messages.append({'role': 'user', 'content': user_query})

    try:
        with st.chat_message('assistant'):
            response_placeholder = st.empty()

            with st.empty():
                with st.spinner("Comprehending..."):
                    refined_query = refine_query(user_query, st.session_state['history'][-3:])
            streamer = iter(rag(refined_query))
            response = ""

            # vanish spinner completely when not required
            with st.empty():
                with st.spinner('Thinking...'):
                    try:
                        first_chunk = next(streamer)
                    except StopIteration:
                        first_chunk = None

            if first_chunk is not None:
                response += first_chunk
                response_placeholder.markdown(first_chunk)

                for chunk in streamer:
                    response += chunk
                    response_placeholder.markdown(response)

        st.session_state.history.append((refined_query, response))
        # id = st.session_state['uuid']
        save_conversation(st.session_state['uuid'], refined_query, response)
        st.session_state.messages.append({'role': 'assistant', 'content': response})
    except Exception as e:
        st.error(f"Oops! I malfunctioned. Due to: {e}")
        print(e)