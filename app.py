import streamlit as st
from src.database import initialize
from src.conversation_manager import Conversation
from src.onboarding_service import profile, tasks

initialize()

# Page configuration
st.set_page_config(
    page_title="Smart Onboard AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary: #6366f1;
        --secondary: #8b5cf6;
        --success: #10b981;
        --warning: #f59e0b;
        --danger: #ef4444;
        --light: #f8fafc;
        --dark: #1e293b;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(99, 102, 241, 0.2);
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    
    .main-header p {
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
        opacity: 0.95;
        font-weight: 300;
    }
    
    /* Card styling */
    .info-card {
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    
    .info-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.08);
    }
    
    .status-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #6366f1;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
    
    /* Progress bar styling */
    .progress-container {
        margin: 1rem 0;
    }
    
    .progress-text {
        font-weight: 600;
        color: #1e293b;
        margin-bottom: 0.5rem;
    }
    
    .progress-bar {
        width: 100%;
        height: 8px;
        background: #e2e8f0;
        border-radius: 10px;
        overflow: hidden;
    }
    
    .progress-fill {
        height: 100%;
        background: linear-gradient(90deg, #6366f1 0%, #8b5cf6 100%);
        border-radius: 10px;
        transition: width 0.3s ease;
    }
    
    /* Task list styling */
    .task-item {
        display: flex;
        align-items: center;
        padding: 0.75rem 1rem;
        margin: 0.5rem 0;
        background: white;
        border-radius: 8px;
        border: 1px solid #e2e8f0;
        transition: all 0.2s ease;
    }
    
    .task-item:hover {
        background: #f8fafc;
        border-color: #cbd5e1;
    }
    
    .task-icon {
        font-size: 1.5rem;
        margin-right: 1rem;
    }
    
    .task-name {
        flex: 1;
        color: #334155;
        font-weight: 500;
    }
    
    .task-complete {
        color: #10b981;
    }
    
    .task-incomplete {
        color: #64748b;
        opacity: 0.7;
    }
    
    /* Sidebar styling */
    .sidebar-section {
        background: #f8fafc;
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        border: 1px solid #e2e8f0;
    }
    
    .sidebar-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .emp-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        border-left: 3px solid #6366f1;
        margin-bottom: 0.75rem;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    
    .emp-card:hover {
        background: #f1f5f9;
        transform: translateX(4px);
    }
    
    .emp-id {
        font-weight: 700;
        color: #6366f1;
        margin-bottom: 0.25rem;
    }
    
    .emp-role {
        font-size: 0.85rem;
        color: #64748b;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px rgba(99, 102, 241, 0.3);
    }
    
    /* Chat styling */
    .stChatMessage {
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    
    /* User message */
    [data-testid="chatAvatarIcon-user"] ~ div {
        background: #dbeafe;
        border-left: 3px solid #3b82f6;
    }
    
    /* Assistant message */
    [data-testid="chatAvatarIcon-assistant"] ~ div {
        background: #f0f9ff;
        border-left: 3px solid #6366f1;
    }
    
    /* Input styling */
    .stChatInputContainer {
        margin-top: 2rem;
        padding: 1rem 0;
        border-top: 2px solid #e2e8f0;
    }
    
    .stTextInput input {
        border-radius: 8px;
        border: 2px solid #e2e8f0;
        padding: 0.75rem 1rem;
        font-size: 1rem;
    }
    
    .stTextInput input:focus {
        border-color: #6366f1;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
    }
    
    /* Badges */
    .badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        background: #f1f5f9;
        color: #334155;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-right: 0.5rem;
    }
    
    .badge-success {
        background: #dcfce7;
        color: #166534;
    }
    
    .badge-warning {
        background: #fef3c7;
        color: #92400e;
    }
    
    /* Animations */
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .animated {
        animation: slideIn 0.3s ease;
    }
    
    /* Divider */
    .divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, #e2e8f0, transparent);
        margin: 1.5rem 0;
    }
    
    /* Responsive */
    @media (max-width: 640px) {
        .main-header h1 {
            font-size: 1.8rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "bot" not in st.session_state:
    st.session_state.bot = Conversation()
if "messages" not in st.session_state:
    st.session_state.messages = [("assistant", "Welcome! Please enter your employee ID (EMP101, EMP102, or EMP103).")]

# Main header
st.markdown("""
<div class="main-header">
    <h1>🚀 Smart Onboard AI</h1>
    <p>Your Intelligent Employee Onboarding Assistant</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-title">👥 Demo Employees</div>', unsafe_allow_html=True)
    
    employees = [
        {"id": "EMP101", "name": "Alex", "role": "Software Engineer"},
        {"id": "EMP102", "name": "Sam", "role": "Data Analyst"},
        {"id": "EMP103", "name": "Taylor", "role": "HR Specialist"}
    ]
    
    for emp in employees:
        st.markdown(f"""
        <div class="emp-card">
            <div class="emp-id">{emp['id']}</div>
            <div class="emp-role">{emp['role']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Quick actions
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-title">⚡ Quick Actions</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Reset Chat", use_container_width=True):
            st.session_state.bot = Conversation()
            st.session_state.messages = [("assistant", "Chat reset! Please enter your employee ID.")]
            st.rerun()
    
    with col2:
        if st.button("❓ Help", use_container_width=True):
            st.session_state.messages.append(("user", "help"))
            answer = st.session_state.bot.respond("help")
            st.session_state.messages.append(("assistant", answer))
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Info section
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-title">ℹ️ About</div>', unsafe_allow_html=True)
    st.markdown("""
    **Smart Onboard AI** is an intelligent conversational assistant designed to help employees navigate their onboarding process.
    
    - 📋 Track your tasks
    - ✅ Mark tasks complete
    - 💬 Natural conversation
    - 🎯 Role-specific guidance
    
    **Demo Data Only** | Group 170
    """)
    st.markdown('</div>', unsafe_allow_html=True)

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    # Chat interface
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    # Display chat messages
    for role, text in st.session_state.messages:
        with st.chat_message(role, avatar="🤖" if role == "assistant" else "👤"):
            st.markdown(text)
    
    # Chat input
    if prompt := st.chat_input("Type your message...", key="chat_input"):
        # Add user message
        st.session_state.messages.append(("user", prompt))
        
        # Get bot response
        answer = st.session_state.bot.respond(prompt)
        st.session_state.messages.append(("assistant", answer))
        
        # Rerun to display new messages
        st.rerun()

with col2:
    # Status panel
    if st.session_state.bot.employee_id:
        try:
            emp_profile = profile(st.session_state.bot.employee_id)
            emp_tasks = tasks(st.session_state.bot.employee_id)
            
            if emp_profile and emp_tasks:
                st.markdown('<div class="status-card">', unsafe_allow_html=True)
                st.markdown(f"### 👤 {emp_profile['name']}")
                st.markdown(f"**Role:** {emp_profile['role']}")
                
                # Progress calculation
                completed = sum(1 for t in emp_tasks if t['completed'])
                total = len(emp_tasks)
                progress_percent = (completed / total * 100) if total > 0 else 0
                
                # Progress display
                st.markdown(f"""
                <div class="progress-container">
                    <div class="progress-text">
                        Progress: {completed}/{total} tasks
                        <span class="badge badge-success">{int(progress_percent)}%</span>
                    </div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {progress_percent}%"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Task list
                st.markdown("#### 📋 Your Tasks")
                for task in emp_tasks:
                    status_icon = "✅" if task['completed'] else "⭕"
                    task_class = "task-complete" if task['completed'] else "task-incomplete"
                    st.markdown(f"""
                    <div class="task-item">
                        <div class="task-icon">{status_icon}</div>
                        <div class="task-name {task_class}">
                            {task['task']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown('</div>', unsafe_allow_html=True)
        except Exception as e:
            st.warning("Unable to load employee profile")
    else:
        # Onboarding section
        st.markdown('<div class="info-card">', unsafe_allow_html=True)
        st.markdown("""
        ### 🎯 Getting Started
        
        Welcome to Smart Onboard AI! To begin, please enter your employee ID:
        
        - **EMP101** - Software Engineer
        - **EMP102** - Data Analyst  
        - **EMP103** - HR Specialist
        
        Start by typing your employee ID in the chat!
        """)
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="info-card">', unsafe_allow_html=True)
        st.markdown("""
        ### 💡 Pro Tips
        
        - **Show tasks:** "show checklist" or "what's my progress?"
        - **Complete task:** "I completed laptop setup"
        - **List pending:** "what's pending?" or "what do I still need?"
        - **Fix mistake:** "actually, that's not done"
        - **Get help:** "help" or "how does this work?"
        """)
        st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
st.markdown("""
<div style="text-align: center; color: #64748b; font-size: 0.9rem; padding: 1rem;">
    <p>🚀 <strong>Smart Onboard AI</strong> | Group 170 | Employee Onboarding Assistant</p>
    <p>Demo data only | Not for production use</p>
</div>
""", unsafe_allow_html=True)

