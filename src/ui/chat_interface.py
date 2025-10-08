"""
Chat Interface Module

This module provides Streamlit UI components for chat interface,
message history management, and real-time conversation features.
"""

from typing import Dict, List, Optional, Any, Tuple
import logging
import streamlit as st
import json
import time
from datetime import datetime
from dataclasses import dataclass, asdict
import uuid

logger = logging.getLogger(__name__)

@dataclass
class ChatMessage:
    """Chat message data structure."""
    id: str
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: str
    metadata: Dict[str, Any] = None

@dataclass
class ChatSession:
    """Chat session data structure."""
    session_id: str
    store_id: str
    messages: List[ChatMessage]
    created_at: str
    last_activity: str
    is_active: bool = True

class ChatInterface:
    """
    Handles chat interface UI components and message management.
    
    Provides real-time chat interface, message history, typing indicators,
    and response streaming for the inventory bot.
    """
    
    def __init__(self):
        """Initialize the chat interface."""
        self.session_key = "chat_session"
        self.messages_key = "chat_messages"
        self.typing_key = "is_typing"
        
        # Initialize session state
        self._initialize_session_state()
    
    def _initialize_session_state(self):
        """Initialize Streamlit session state for chat."""
        if self.session_key not in st.session_state:
            st.session_state[self.session_key] = {
                "session_id": str(uuid.uuid4()),
                "store_id": "default",
                "created_at": datetime.now().isoformat(),
                "last_activity": datetime.now().isoformat()
            }
        
        if self.messages_key not in st.session_state:
            st.session_state[self.messages_key] = []
        
        if self.typing_key not in st.session_state:
            st.session_state[self.typing_key] = False
    
    def render_chat_interface(self, on_message_send: callable = None) -> str:
        """
        Render the main chat interface.
        
        Args:
            on_message_send: Callback function for when user sends a message
            
        Returns:
            User's message if sent, None otherwise
        """
        try:
            # Chat container
            chat_container = st.container()
            
            with chat_container:
                # Display chat messages
                self._display_messages()
                
                # Message input
                user_message = self._render_message_input(on_message_send)
                
                # Chat controls
                self._render_chat_controls()
            
            return user_message
            
        except Exception as e:
            logger.error(f"Error rendering chat interface: {e}")
            st.error(f"Error loading chat interface: {str(e)}")
            return None
    
    def _display_messages(self):
        """Display chat messages in the interface."""
        try:
            messages = st.session_state.get(self.messages_key, [])
            
            if not messages:
                self._display_welcome_message()
                return
            
            # Create chat messages container
            for message in messages:
                self._display_single_message(message)
            
            # Auto-scroll to bottom
            st.markdown("""
                <script>
                    window.scrollTo(0, document.body.scrollHeight);
                </script>
            """, unsafe_allow_html=True)
            
        except Exception as e:
            logger.error(f"Error displaying messages: {e}")
            st.error("Error displaying chat messages")
    
    def _display_single_message(self, message: ChatMessage):
        """Display a single chat message."""
        try:
            # Determine message alignment and style
            if message.role == "user":
                message_style = "user-message"
                alignment = "right"
            else:
                message_style = "assistant-message"
                alignment = "left"
            
            # Create message container
            with st.container():
                col1, col2, col3 = st.columns([1, 8, 1])
                
                if alignment == "right":
                    with col3:
                        self._render_message_bubble(message, message_style)
                else:
                    with col2:
                        self._render_message_bubble(message, message_style)
            
        except Exception as e:
            logger.error(f"Error displaying single message: {e}")
    
    def _render_message_bubble(self, message: ChatMessage, style: str):
        """Render a message bubble with appropriate styling."""
        try:
            # Format timestamp
            timestamp = datetime.fromisoformat(message.timestamp).strftime("%H:%M")
            
            # Create message HTML
            if style == "user-message":
                bubble_html = f"""
                <div class="user-message-bubble">
                    <div class="message-content">{message.content}</div>
                    <div class="message-timestamp">{timestamp}</div>
                </div>
                """
            else:
                bubble_html = f"""
                <div class="assistant-message-bubble">
                    <div class="message-content">{message.content}</div>
                    <div class="message-timestamp">{timestamp}</div>
                </div>
                """
            
            st.markdown(bubble_html, unsafe_allow_html=True)
            
        except Exception as e:
            logger.error(f"Error rendering message bubble: {e}")
    
    def _display_welcome_message(self):
        """Display welcome message for new chat sessions."""
        welcome_message = """
        👋 **Welcome to the Enhanced Inventory Bot!**
        
        I can help you with:
        - 📊 **Data Analysis**: Stock levels, sales data, inventory reports
        - 🎯 **Business Strategy**: Profit optimization, supplier negotiation, holiday planning
        - 💬 **General Questions**: Store management, best practices
        
        **Try asking:**
        - "What's my current stock level?"
        - "How can I increase my profit margins?"
        - "What's my holiday strategy for this year?"
        """
        
        st.info(welcome_message)
    
    def _render_message_input(self, on_message_send: callable = None) -> Optional[str]:
        """
        Render message input area.
        
        Args:
            on_message_send: Callback function for message sending
            
        Returns:
            User's message if sent, None otherwise
        """
        try:
            # Message input container
            with st.container():
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    user_input = st.text_input(
                        "Type your message...",
                        key="chat_input",
                        placeholder="Ask about your inventory or business strategy...",
                        label_visibility="collapsed"
                    )
                
                with col2:
                    send_button = st.button("Send", key="send_button", type="primary")
                
                # Handle message sending
                if send_button and user_input:
                    if on_message_send:
                        on_message_send(user_input)
                    else:
                        self.add_user_message(user_input)
                    
                    # Clear input
                    st.session_state.chat_input = ""
                    st.rerun()
                
                return user_input if send_button else None
                
        except Exception as e:
            logger.error(f"Error rendering message input: {e}")
            return None
    
    def _render_chat_controls(self):
        """Render chat control buttons."""
        try:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if st.button("Clear Chat", key="clear_chat"):
                    self.clear_chat()
                    st.rerun()
            
            with col2:
                if st.button("Export Chat", key="export_chat"):
                    self.export_chat()
            
            with col3:
                if st.button("Save Session", key="save_session"):
                    self.save_chat_session()
            
            with col4:
                if st.button("Load Session", key="load_session"):
                    self.load_chat_session()
                    
        except Exception as e:
            logger.error(f"Error rendering chat controls: {e}")
    
    def add_user_message(self, content: str, metadata: Dict[str, Any] = None):
        """
        Add a user message to the chat.
        
        Args:
            content: Message content
            metadata: Optional message metadata
        """
        try:
            message = ChatMessage(
                id=str(uuid.uuid4()),
                role="user",
                content=content,
                timestamp=datetime.now().isoformat(),
                metadata=metadata or {}
            )
            
            st.session_state[self.messages_key].append(message)
            self._update_last_activity()
            
            logger.info(f"User message added: {content[:50]}...")
            
        except Exception as e:
            logger.error(f"Error adding user message: {e}")
    
    def add_assistant_message(self, content: str, metadata: Dict[str, Any] = None):
        """
        Add an assistant message to the chat.
        
        Args:
            content: Message content
            metadata: Optional message metadata
        """
        try:
            message = ChatMessage(
                id=str(uuid.uuid4()),
                role="assistant",
                content=content,
                timestamp=datetime.now().isoformat(),
                metadata=metadata or {}
            )
            
            st.session_state[self.messages_key].append(message)
            self._update_last_activity()
            
            logger.info(f"Assistant message added: {content[:50]}...")
            
        except Exception as e:
            logger.error(f"Error adding assistant message: {e}")
    
    def show_typing_indicator(self):
        """Show typing indicator for assistant."""
        try:
            st.session_state[self.typing_key] = True
            
            # Display typing indicator
            with st.spinner("Assistant is typing..."):
                time.sleep(0.5)  # Brief delay for UX
            
            st.session_state[self.typing_key] = False
            
        except Exception as e:
            logger.error(f"Error showing typing indicator: {e}")
    
    def clear_chat(self):
        """Clear all chat messages."""
        try:
            st.session_state[self.messages_key] = []
            logger.info("Chat cleared")
            
        except Exception as e:
            logger.error(f"Error clearing chat: {e}")
    
    def export_chat(self):
        """Export chat messages to downloadable file."""
        try:
            messages = st.session_state.get(self.messages_key, [])
            
            if not messages:
                st.warning("No messages to export")
                return
            
            # Convert messages to exportable format
            export_data = {
                "session_info": st.session_state.get(self.session_key, {}),
                "messages": [asdict(msg) for msg in messages],
                "exported_at": datetime.now().isoformat()
            }
            
            # Create downloadable file
            json_str = json.dumps(export_data, indent=2)
            
            st.download_button(
                label="Download Chat History",
                data=json_str,
                file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
            
        except Exception as e:
            logger.error(f"Error exporting chat: {e}")
            st.error(f"Error exporting chat: {str(e)}")
    
    def save_chat_session(self):
        """Save current chat session."""
        try:
            session_data = {
                "session_info": st.session_state.get(self.session_key, {}),
                "messages": [asdict(msg) for msg in st.session_state.get(self.messages_key, [])],
                "saved_at": datetime.now().isoformat()
            }
            
            # Save to session state (in a real app, this would be saved to database)
            st.session_state["saved_session"] = session_data
            
            st.success("Chat session saved successfully!")
            
        except Exception as e:
            logger.error(f"Error saving chat session: {e}")
            st.error(f"Error saving chat session: {str(e)}")
    
    def load_chat_session(self):
        """Load a saved chat session."""
        try:
            saved_session = st.session_state.get("saved_session")
            
            if not saved_session:
                st.warning("No saved session found")
                return
            
            # Load session data
            st.session_state[self.session_key] = saved_session["session_info"]
            
            # Load messages
            messages = []
            for msg_data in saved_session["messages"]:
                message = ChatMessage(**msg_data)
                messages.append(message)
            
            st.session_state[self.messages_key] = messages
            
            st.success("Chat session loaded successfully!")
            st.rerun()
            
        except Exception as e:
            logger.error(f"Error loading chat session: {e}")
            st.error(f"Error loading chat session: {str(e)}")
    
    def get_chat_history(self) -> List[ChatMessage]:
        """Get current chat history."""
        return st.session_state.get(self.messages_key, [])
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get current session information."""
        return st.session_state.get(self.session_key, {})
    
    def set_store_context(self, store_id: str):
        """
        Set the store context for the chat session.
        
        Args:
            store_id: Store identifier
        """
        try:
            if self.session_key in st.session_state:
                st.session_state[self.session_key]["store_id"] = store_id
                self._update_last_activity()
                
        except Exception as e:
            logger.error(f"Error setting store context: {e}")
    
    def _update_last_activity(self):
        """Update last activity timestamp."""
        try:
            if self.session_key in st.session_state:
                st.session_state[self.session_key]["last_activity"] = datetime.now().isoformat()
                
        except Exception as e:
            logger.error(f"Error updating last activity: {e}")
    
    def get_chat_stats(self) -> Dict[str, Any]:
        """Get chat interface statistics."""
        try:
            messages = st.session_state.get(self.messages_key, [])
            session_info = st.session_state.get(self.session_key, {})
            
            user_messages = [msg for msg in messages if msg.role == "user"]
            assistant_messages = [msg for msg in messages if msg.role == "assistant"]
            
            return {
                "total_messages": len(messages),
                "user_messages": len(user_messages),
                "assistant_messages": len(assistant_messages),
                "session_id": session_info.get("session_id", "unknown"),
                "store_id": session_info.get("store_id", "unknown"),
                "created_at": session_info.get("created_at", "unknown"),
                "last_activity": session_info.get("last_activity", "unknown")
            }
            
        except Exception as e:
            logger.error(f"Error getting chat stats: {e}")
            return {"error": str(e)}
    
    def render_chat_sidebar(self):
        """Render chat sidebar with controls and information."""
        try:
            with st.sidebar:
                st.header("💬 Chat Controls")
                
                # Session info
                session_info = self.get_session_info()
                st.write(f"**Session ID**: {session_info.get('session_id', 'Unknown')[:8]}...")
                st.write(f"**Store**: {session_info.get('store_id', 'Unknown')}")
                
                # Chat stats
                stats = self.get_chat_stats()
                st.write(f"**Messages**: {stats.get('total_messages', 0)}")
                
                st.divider()
                
                # Quick actions
                if st.button("🗑️ Clear Chat", use_container_width=True):
                    self.clear_chat()
                    st.rerun()
                
                if st.button("💾 Save Session", use_container_width=True):
                    self.save_chat_session()
                
                if st.button("📥 Load Session", use_container_width=True):
                    self.load_chat_session()
                
                if st.button("📤 Export Chat", use_container_width=True):
                    self.export_chat()
                
                st.divider()
                
                # Quick questions
                st.subheader("🚀 Quick Questions")
                quick_questions = [
                    "What's my current stock level?",
                    "How can I increase profits?",
                    "Show me low stock items",
                    "What's my holiday strategy?",
                    "Analyze my sales data"
                ]
                
                for question in quick_questions:
                    if st.button(question, use_container_width=True):
                        self.add_user_message(question)
                        st.rerun()
                
        except Exception as e:
            logger.error(f"Error rendering chat sidebar: {e}")
            st.error("Error loading chat sidebar")
