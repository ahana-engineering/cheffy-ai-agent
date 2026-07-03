THEMES = {
    "Default": {
        "bg": "#1a1a2e",
        "sidebar_bg": "#16213e",
        "text": "#e8e0ff",
        "accent": "#6c5ce7",
        "accent_light": "#a29bfe",
        "button_bg": "#6c5ce7",
        "button_text": "#ffffff",
        "input_bg": "#16213e",
        "chat_user_bg": "#2d2b55",
        "chat_bot_bg": "#1e1b3a",
        "font": "sans-serif",
        "header_font": "sans-serif",
        "border": "#6c5ce7",
    },
    "Friends": {
        "bg": "#fff8f0",
        "sidebar_bg": "#fdebd0",
        "text": "#5c3317",
        "accent": "#e8914a",
        "accent_light": "#f0b27a",
        "button_bg": "#e8914a",
        "button_text": "#ffffff",
        "input_bg": "#fef9f3",
        "chat_user_bg": "#fde8cc",
        "chat_bot_bg": "#fff3e0",
        "font": "Georgia, serif",
        "header_font": "Georgia, serif",
        "border": "#e8914a",
    },
    "Brooklyn Nine-Nine": {
        "bg": "#001f3f",
        "sidebar_bg": "#003366",
        "text": "#7fdbff",
        "accent": "#0074d9",
        "accent_light": "#7fdbff",
        "button_bg": "#0074d9",
        "button_text": "#ffffff",
        "input_bg": "#002b5c",
        "chat_user_bg": "#003d80",
        "chat_bot_bg": "#001a33",
        "font": "'Courier New', monospace",
        "header_font": "'Courier New', monospace",
        "border": "#0074d9",
    },
    "Big Bang Theory": {
        "bg": "#0d0d0d",
        "sidebar_bg": "#111111",
        "text": "#d8f5d0",
        "accent": "#39ff14",
        "accent_light": "#7fffd4",
        "button_bg": "#39ff14",
        "button_text": "#0d0d0d",
        "input_bg": "#1a1a1a",
        "chat_user_bg": "#15251a",
        "chat_bot_bg": "#0f1a0f",
        "font": "'Courier New', monospace",
        "header_font": "'Courier New', monospace",
        "border": "#39ff14",
    },
    "The Office": {
        "bg": "#f5f0e8",
        "sidebar_bg": "#ebe5d5",
        "text": "#2c2c2c",
        "accent": "#8b7355",
        "accent_light": "#b5a898",
        "button_bg": "#8b7355",
        "button_text": "#ffffff",
        "input_bg": "#faf7f2",
        "chat_user_bg": "#e8e0cc",
        "chat_bot_bg": "#f0ebe0",
        "font": "Georgia, serif",
        "header_font": "Georgia, serif",
        "border": "#8b7355",
    },
}


def get_theme_css(mode: str) -> str:
    t = THEMES.get(mode, THEMES["Default"])
    return f"""
    <style>
        /* Main app background */
        .stApp {{
            background-color: {t['bg']} !important;
            font-family: {t['font']} !important;
        }}

        /* Sidebar */
        [data-testid="stSidebar"] {{
            background-color: {t['sidebar_bg']} !important;
            border-right: 1px solid {t['border']} !important;
        }}
        [data-testid="stSidebar"] *:not([data-testid="stIconMaterial"]):not(.material-icons) {{
            color: {t['text']} !important;
            font-family: {t['font']} !important;
        }}

        /* Force Streamlit's built-in icons (sidebar collapse, etc.) to render as icons, not text */
        [data-testid="stIconMaterial"], .material-icons {{
            font-family: 'Material Symbols Rounded', 'Material Icons' !important;
            color: {t['accent']} !important;
        }}

        /* All text */
        .stApp p, .stApp span:not([data-testid="stIconMaterial"]), .stApp label,
        .stApp .stMarkdown, .stApp div:not([data-testid="stIconMaterial"]) {{
            color: {t['text']} !important;
            font-family: {t['font']} !important;
        }}

        /* Title and headers */
        .stApp h1, .stApp h2, .stApp h3 {{
            color: {t['accent']} !important;
            font-family: {t['header_font']} !important;
        }}

        /* Buttons */
        .stButton > button {{
            background-color: {t['button_bg']} !important;
            color: {t['button_text']} !important;
            border: 1px solid {t['border']} !important;
            border-radius: 8px !important;
            font-family: {t['font']} !important;
            transition: opacity 0.2s !important;
        }}
        .stButton > button:hover {{
            opacity: 0.85 !important;
        }}

        /* Input box */
        .stTextInput input, .stChatInput textarea,
        [data-testid="stChatInput"] textarea {{
            background-color: {t['input_bg']} !important;
            color: {t['text']} !important;
            border: 1px solid {t['border']} !important;
            border-radius: 8px !important;
            font-family: {t['font']} !important;
        }}

        /* Chat messages */
        [data-testid="stChatMessage"] {{
            background-color: {t['chat_bot_bg']} !important;
            border: 1px solid {t['border']}33 !important;
            border-radius: 12px !important;
        }}

        /* Selectbox */
        .stSelectbox select, [data-testid="stSelectbox"] {{
            background-color: {t['input_bg']} !important;
            color: {t['text']} !important;
            border: 1px solid {t['border']} !important;
        }}

        /* Multiselect */
        .stMultiSelect [data-baseweb="tag"] {{
            background-color: {t['accent']} !important;
            color: {t['button_text']} !important;
        }}

        /* Spinner */
        .stSpinner > div {{
            border-top-color: {t['accent']} !important;
        }}

        /* Divider */
        hr {{
            border-color: {t['border']}44 !important;
        }}

        /* Caption text */
        .stApp .stCaption {{
            color: {t['accent_light']} !important;
        }}

        /* Info box */
        .stInfo {{
            background-color: {t['chat_bot_bg']} !important;
            border-left-color: {t['accent']} !important;
            color: {t['text']} !important;
        }}

        /* Scrollbar */
        ::-webkit-scrollbar-track {{
            background: {t['bg']};
        }}
        ::-webkit-scrollbar-thumb {{
            background: {t['accent']}88;
            border-radius: 4px;
        }}
    </style>
    """
