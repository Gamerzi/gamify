import streamlit as st

# Page config
st.set_page_config(
    page_title="Course Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }
    .stButton button {
        width: 100%;
        border-radius: 8px;
        padding: 0.5rem;
        transition: all 0.3s;
    }
    .lecture-item {
        padding: 10px;
        margin: 5px 0;
        border-radius: 8px;
        background-color: #1e2130;
        border-left: 4px solid #4a90e2;
        transition: all 0.3s;
    }
    .lecture-item:hover {
        background-color: #2d3250;
        transform: translateX(5px);
    }
    .difficulty-easy {
        background-color: #10b981;
        color: white;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: bold;
    }
    .difficulty-medium {
        background-color: #f59e0b;
        color: white;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: bold;
    }
    .difficulty-hard {
        background-color: #ef4444;
        color: white;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: bold;
    }
    .video-container {
        position: relative;
        padding-bottom: 56.25%;
        height: 0;
        overflow: hidden;
    }
    .video-container iframe {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'completed_lectures' not in st.session_state:
    st.session_state.completed_lectures = set()
if 'selected_lecture' not in st.session_state:
    st.session_state.selected_lecture = None
if 'active_tab' not in st.session_state:
    st.session_state.active_tab = "Video"

# Course Data Structure
course_data = {
    "Data Structures & Algorithms": {
        "Linked List": [
            {
                "id": "ll-1",
                "title": "Lec 1: Learn 1D LinkedList",
                "video_url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
                "notes": """
# Introduction to Linked Lists

## What is a Linked List?
A linked list is a linear data structure where elements are stored in nodes.

## Key Concepts:
- **Node**: Contains data and pointer to next node
- **Head**: First node in the list
- **Tail**: Last node in the list

## Time Complexity:
- Access: O(n)
- Search: O(n)
- Insert: O(1)
- Delete: O(1)

## Advantages:
- Dynamic size
- Easy insertion/deletion

## Disadvantages:
- No random access
- Extra memory for pointers
                """,
                "practice": [
                    {"name": "Reverse a LinkedList", "difficulty": "Easy"},
                    {"name": "Detect Cycle", "difficulty": "Medium"},
                    {"name": "Merge Two Lists", "difficulty": "Easy"}
                ]
            },
            {
                "id": "ll-2",
                "title": "Lec 2: Learn Doubly LinkedList",
                "video_url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
                "notes": """
# Doubly Linked Lists

## Structure:
Each node has:
- Data
- Pointer to next node
- Pointer to previous node

## Advantages:
- Bidirectional traversal
- Easier deletion
- Can traverse backward

## Operations:
1. Insert at beginning - O(1)
2. Insert at end - O(1)
3. Delete node - O(1)
4. Search - O(n)
                """,
                "practice": [
                    {"name": "Reverse DLL", "difficulty": "Medium"},
                    {"name": "Delete Node in DLL", "difficulty": "Easy"}
                ]
            },
            {
                "id": "ll-3",
                "title": "Lec 3: Medium Problems of LL",
                "video_url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
                "notes": """
# Medium Level Problems

## Problem Types:
1. Two Pointer Technique
2. Slow-Fast Pointer
3. Dummy Node Usage

## Common Patterns:
- Floyd's Cycle Detection
- Reversing sections
- Merging lists

## Important Algorithms:
- Tortoise and Hare (Cycle Detection)
- Reversing in groups
- Finding intersections
                """,
                "practice": [
                    {"name": "Middle of LinkedList [TortoiseHare Method]", "difficulty": "Medium"},
                    {"name": "Reverse a LinkedList [Iterative]", "difficulty": "Medium"},
                    {"name": "Reverse a LL [Recursive]", "difficulty": "Medium"},
                    {"name": "Detect a loop in LL", "difficulty": "Medium"},
                    {"name": "Find starting point in LL", "difficulty": "Hard"}
                ]
            }
        ],
        "Stack & Queue": [
            {
                "id": "sq-1",
                "title": "Lec 1: Learn Stack",
                "video_url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
                "notes": """
# Stack Data Structure

## LIFO Principle
Last In, First Out

## Operations:
- Push: O(1)
- Pop: O(1)
- Peek: O(1)
- isEmpty: O(1)

## Applications:
- Function call stack
- Expression evaluation
- Backtracking algorithms
- Browser history
                """,
                "practice": [
                    {"name": "Valid Parentheses", "difficulty": "Easy"},
                    {"name": "Min Stack", "difficulty": "Medium"},
                    {"name": "Next Greater Element", "difficulty": "Medium"}
                ]
            },
            {
                "id": "sq-2",
                "title": "Lec 2: Learn Queue",
                "video_url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
                "notes": """
# Queue Data Structure

## FIFO Principle
First In, First Out

## Types:
- Simple Queue
- Circular Queue
- Priority Queue
- Deque (Double-ended queue)

## Operations:
- Enqueue: O(1)
- Dequeue: O(1)
- Front: O(1)
- Rear: O(1)
                """,
                "practice": [
                    {"name": "Implement Queue using Stack", "difficulty": "Easy"},
                    {"name": "Circular Queue", "difficulty": "Medium"}
                ]
            }
        ]
    },
    "System Design": {
        "Low Level Design": [
            {
                "id": "lld-1",
                "title": "Lec 1: SOLID Principles",
                "video_url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
                "notes": """
# SOLID Principles

## S - Single Responsibility Principle
A class should have only one reason to change.

## O - Open/Closed Principle
Open for extension, closed for modification.

## L - Liskov Substitution Principle
Objects should be replaceable with their subtypes.

## I - Interface Segregation Principle
Many specific interfaces are better than one general interface.

## D - Dependency Inversion Principle
Depend on abstractions, not concretions.
                """,
                "practice": [
                    {"name": "Design Parking Lot", "difficulty": "Medium"},
                    {"name": "Design Library System", "difficulty": "Easy"},
                    {"name": "Design Elevator System", "difficulty": "Hard"}
                ]
            }
        ],
        "High Level Design": [
            {
                "id": "hld-1",
                "title": "Lec 1: System Design Basics",
                "video_url": "https://www.youtube.com/embed/dQw4w9WgXcQ",
                "notes": """
# System Design Fundamentals

## Key Concepts:
- Scalability
- Load Balancing
- Caching
- Database Sharding
- Microservices

## CAP Theorem:
- Consistency
- Availability
- Partition Tolerance
                """,
                "practice": [
                    {"name": "Design URL Shortener", "difficulty": "Medium"},
                    {"name": "Design Twitter", "difficulty": "Hard"}
                ]
            }
        ]
    }
}

# Sidebar - Course Navigation
with st.sidebar:
    st.title("📚 Course Dashboard")
    st.markdown("---")
    
    for subject, topics in course_data.items():
        st.subheader(subject)
        
        for topic, lectures in topics.items():
            with st.expander(f"📖 {topic}", expanded=False):
                for lecture in lectures:
                    # Completion checkbox
                    col1, col2 = st.columns([1, 9])
                    with col1:
                        is_completed = lecture['id'] in st.session_state.completed_lectures
                        if st.checkbox("", value=is_completed, key=f"check_{lecture['id']}", label_visibility="collapsed"):
                            st.session_state.completed_lectures.add(lecture['id'])
                        else:
                            st.session_state.completed_lectures.discard(lecture['id'])
                    
                    with col2:
                        if st.button(
                            f"▶ {lecture['title']}", 
                            key=f"btn_{lecture['id']}",
                            use_container_width=True
                        ):
                            st.session_state.selected_lecture = lecture
                            st.session_state.active_tab = "Video"
                            st.rerun()

# Main Content Area
if st.session_state.selected_lecture:
    lecture = st.session_state.selected_lecture
    
    # Header
    st.title(lecture['title'])
    st.markdown("---")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["🎥 Video", "📝 Notes", "💻 Practice"])
    
    with tab1:
        st.markdown('<div class="video-container">', unsafe_allow_html=True)
        st.markdown(
            f'<iframe src="{lecture["video_url"]}" '
            'frameborder="0" allow="accelerometer; autoplay; clipboard-write; '
            'encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>',
            unsafe_allow_html=True
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Video description
        st.markdown("### 📌 About this lecture")
        st.info("Watch the complete video to understand the concepts thoroughly. Take notes and practice along!")
    
    with tab2:
        st.markdown(lecture['notes'])
        
        # Download notes button
        st.download_button(
            label="📥 Download Notes",
            data=lecture['notes'],
            file_name=f"{lecture['title']}_notes.md",
            mime="text/markdown"
        )
    
    with tab3:
        st.markdown("### 🎯 Practice Problems")
        st.write("Solve these problems to master the concepts:")
        
        for idx, problem in enumerate(lecture['practice'], 1):
            col1, col2, col3 = st.columns([6, 2, 2])
            
            with col1:
                st.markdown(f"**{idx}. {problem['name']}**")
            
            with col2:
                difficulty = problem['difficulty']
                if difficulty == "Easy":
                    st.markdown('<span class="difficulty-easy">Easy</span>', unsafe_allow_html=True)
                elif difficulty == "Medium":
                    st.markdown('<span class="difficulty-medium">Medium</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="difficulty-hard">Hard</span>', unsafe_allow_html=True)
            
            with col3:
                st.button("Solve", key=f"solve_{lecture['id']}_{idx}")
            
            st.markdown("---")
        
        # Progress tracking
        st.markdown("### 📊 Your Progress")
        total_lectures = sum(len(lectures) for topics in course_data.values() for lectures in topics.values())
        completed = len(st.session_state.completed_lectures)
        progress = (completed / total_lectures) * 100
        
        st.progress(progress / 100)
        st.write(f"Completed: {completed}/{total_lectures} lectures ({progress:.1f}%)")

else:
    # Welcome screen
    st.title("🎓 Welcome to Course Dashboard")
    st.markdown("### Select a lecture from the sidebar to begin learning!")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("📚 **Multiple Courses**\nDSA, System Design & More")
    
    with col2:
        st.success("🎥 **Video Lectures**\nHigh-quality content")
    
    with col3:
        st.warning("💻 **Practice Problems**\nHands-on coding")
    
    st.markdown("---")
    st.markdown("### 📈 Course Statistics")
    
    total_lectures = sum(len(lectures) for topics in course_data.values() for lectures in topics.values())
    completed = len(st.session_state.completed_lectures)
    
    metric_col1, metric_col2, metric_col3 = st.columns(3)
    metric_col1.metric("Total Lectures", total_lectures)
    metric_col2.metric("Completed", completed)
    metric_col3.metric("Remaining", total_lectures - completed)