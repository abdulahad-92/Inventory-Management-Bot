"""
Design System for Enhanced Streamlit UI

This module provides a comprehensive design system with:
- Color palette and theming
- Typography scale
- Spacing system
- Component styles
- Responsive design
"""

import streamlit as st

def load_design_system():
    """Load the complete design system CSS."""
    st.markdown("""
    <style>
        /* ===== DESIGN SYSTEM ===== */
        
        /* CSS Variables for Design System */
        :root {
            /* Color Palette */
            --primary-50: #eff6ff;
            --primary-100: #dbeafe;
            --primary-200: #bfdbfe;
            --primary-300: #93c5fd;
            --primary-400: #60a5fa;
            --primary-500: #3b82f6;
            --primary-600: #2563eb;
            --primary-700: #1d4ed8;
            --primary-800: #1e40af;
            --primary-900: #1e3a8a;
            
            --secondary-50: #faf5ff;
            --secondary-100: #f3e8ff;
            --secondary-200: #e9d5ff;
            --secondary-300: #d8b4fe;
            --secondary-400: #c084fc;
            --secondary-500: #a855f7;
            --secondary-600: #9333ea;
            --secondary-700: #7c3aed;
            --secondary-800: #6b21a8;
            --secondary-900: #581c87;
            
            --accent-50: #ecfeff;
            --accent-100: #cffafe;
            --accent-200: #a5f3fc;
            --accent-300: #67e8f9;
            --accent-400: #22d3ee;
            --accent-500: #06b6d4;
            --accent-600: #0891b2;
            --accent-700: #0e7490;
            --accent-800: #155e75;
            --accent-900: #164e63;
            
            --success-50: #f0fdf4;
            --success-100: #dcfce7;
            --success-200: #bbf7d0;
            --success-300: #86efac;
            --success-400: #4ade80;
            --success-500: #22c55e;
            --success-600: #16a34a;
            --success-700: #15803d;
            --success-800: #166534;
            --success-900: #14532d;
            
            --warning-50: #fffbeb;
            --warning-100: #fef3c7;
            --warning-200: #fde68a;
            --warning-300: #fcd34d;
            --warning-400: #fbbf24;
            --warning-500: #f59e0b;
            --warning-600: #d97706;
            --warning-700: #b45309;
            --warning-800: #92400e;
            --warning-900: #78350f;
            
            --error-50: #fef2f2;
            --error-100: #fee2e2;
            --error-200: #fecaca;
            --error-300: #fca5a5;
            --error-400: #f87171;
            --error-500: #ef4444;
            --error-600: #dc2626;
            --error-700: #b91c1c;
            --error-800: #991b1b;
            --error-900: #7f1d1d;
            
            --neutral-50: #f9fafb;
            --neutral-100: #f3f4f6;
            --neutral-200: #e5e7eb;
            --neutral-300: #d1d5db;
            --neutral-400: #9ca3af;
            --neutral-500: #6b7280;
            --neutral-600: #4b5563;
            --neutral-700: #374151;
            --neutral-800: #1f2937;
            --neutral-900: #111827;
            
            /* Typography Scale */
            --text-xs: 0.75rem;
            --text-sm: 0.875rem;
            --text-base: 1rem;
            --text-lg: 1.125rem;
            --text-xl: 1.25rem;
            --text-2xl: 1.5rem;
            --text-3xl: 1.875rem;
            --text-4xl: 2.25rem;
            --text-5xl: 3rem;
            
            /* Font Weights */
            --font-thin: 100;
            --font-light: 300;
            --font-normal: 400;
            --font-medium: 500;
            --font-semibold: 600;
            --font-bold: 700;
            --font-extrabold: 800;
            --font-black: 900;
            
            /* Spacing Scale */
            --space-1: 0.25rem;
            --space-2: 0.5rem;
            --space-3: 0.75rem;
            --space-4: 1rem;
            --space-5: 1.25rem;
            --space-6: 1.5rem;
            --space-8: 2rem;
            --space-10: 2.5rem;
            --space-12: 3rem;
            --space-16: 4rem;
            --space-20: 5rem;
            --space-24: 6rem;
            
            /* Border Radius */
            --radius-sm: 0.125rem;
            --radius-md: 0.375rem;
            --radius-lg: 0.5rem;
            --radius-xl: 0.75rem;
            --radius-2xl: 1rem;
            --radius-3xl: 1.5rem;
            --radius-full: 9999px;
            
            /* Shadows */
            --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
            --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
            --shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
            --shadow-2xl: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
            
            /* Transitions */
            --transition-fast: 150ms ease-in-out;
            --transition-normal: 250ms ease-in-out;
            --transition-slow: 350ms ease-in-out;
        }
        
        /* ===== BASE STYLES ===== */
        
        /* Reset and base styles */
        * {
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', 'Cantarell', sans-serif;
            line-height: 1.6;
            color: var(--neutral-900);
            background-color: var(--neutral-50);
        }
        
        /* ===== TYPOGRAPHY ===== */
        
        h1, h2, h3, h4, h5, h6 {
            font-weight: var(--font-bold);
            line-height: 1.2;
            margin: 0 0 var(--space-4) 0;
        }
        
        h1 { font-size: var(--text-4xl); }
        h2 { font-size: var(--text-3xl); }
        h3 { font-size: var(--text-2xl); }
        h4 { font-size: var(--text-xl); }
        h5 { font-size: var(--text-lg); }
        h6 { font-size: var(--text-base); }
        
        p {
            margin: 0 0 var(--space-4) 0;
            font-size: var(--text-base);
            line-height: 1.6;
        }
        
        .text-xs { font-size: var(--text-xs); }
        .text-sm { font-size: var(--text-sm); }
        .text-base { font-size: var(--text-base); }
        .text-lg { font-size: var(--text-lg); }
        .text-xl { font-size: var(--text-xl); }
        .text-2xl { font-size: var(--text-2xl); }
        .text-3xl { font-size: var(--text-3xl); }
        .text-4xl { font-size: var(--text-4xl); }
        
        .font-thin { font-weight: var(--font-thin); }
        .font-light { font-weight: var(--font-light); }
        .font-normal { font-weight: var(--font-normal); }
        .font-medium { font-weight: var(--font-medium); }
        .font-semibold { font-weight: var(--font-semibold); }
        .font-bold { font-weight: var(--font-bold); }
        .font-extrabold { font-weight: var(--font-extrabold); }
        
        /* ===== COMPONENT STYLES ===== */
        
        /* Modern Card */
        .modern-card {
            background: white;
            border-radius: var(--radius-xl);
            box-shadow: var(--shadow-md);
            padding: var(--space-6);
            transition: all var(--transition-normal);
            border: 1px solid var(--neutral-200);
        }
        
        .modern-card:hover {
            box-shadow: var(--shadow-lg);
            transform: translateY(-2px);
        }
        
        .modern-card--primary {
            border-left: 4px solid var(--primary-500);
        }
        
        .modern-card--success {
            border-left: 4px solid var(--success-500);
        }
        
        .modern-card--warning {
            border-left: 4px solid var(--warning-500);
        }
        
        .modern-card--error {
            border-left: 4px solid var(--error-500);
        }
        
        /* Metric Card */
        .metric-card {
            background: white;
            border-radius: var(--radius-xl);
            box-shadow: var(--shadow-md);
            padding: var(--space-6);
            transition: all var(--transition-normal);
            border: 1px solid var(--neutral-200);
            display: flex;
            align-items: center;
            gap: var(--space-4);
        }
        
        .metric-card:hover {
            box-shadow: var(--shadow-lg);
            transform: translateY(-2px);
        }
        
        .metric-card__icon {
            font-size: var(--text-3xl);
            width: 60px;
            height: 60px;
            border-radius: var(--radius-xl);
            display: flex;
            align-items: center;
            justify-content: center;
            background: var(--primary-50);
            color: var(--primary-600);
        }
        
        .metric-card__content {
            flex: 1;
        }
        
        .metric-card__title {
            font-size: var(--text-sm);
            font-weight: var(--font-medium);
            color: var(--neutral-600);
            margin: 0 0 var(--space-1) 0;
        }
        
        .metric-card__value {
            font-size: var(--text-2xl);
            font-weight: var(--font-bold);
            color: var(--neutral-900);
            margin: 0 0 var(--space-1) 0;
        }
        
        .metric-card__change {
            font-size: var(--text-sm);
            font-weight: var(--font-medium);
        }
        
        .metric-card__change--positive {
            color: var(--success-600);
        }
        
        .metric-card__change--negative {
            color: var(--error-600);
        }
        
        /* Button Styles */
        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            padding: var(--space-3) var(--space-6);
            border-radius: var(--radius-lg);
            font-size: var(--text-sm);
            font-weight: var(--font-medium);
            text-decoration: none;
            border: none;
            cursor: pointer;
            transition: all var(--transition-fast);
            gap: var(--space-2);
        }
        
        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .btn--primary {
            background: var(--primary-500);
            color: white;
        }
        
        .btn--primary:hover:not(:disabled) {
            background: var(--primary-600);
            transform: translateY(-1px);
            box-shadow: var(--shadow-md);
        }
        
        .btn--secondary {
            background: var(--neutral-100);
            color: var(--neutral-700);
            border: 1px solid var(--neutral-300);
        }
        
        .btn--secondary:hover:not(:disabled) {
            background: var(--neutral-200);
            transform: translateY(-1px);
            box-shadow: var(--shadow-md);
        }
        
        .btn--success {
            background: var(--success-500);
            color: white;
        }
        
        .btn--success:hover:not(:disabled) {
            background: var(--success-600);
            transform: translateY(-1px);
            box-shadow: var(--shadow-md);
        }
        
        .btn--warning {
            background: var(--warning-500);
            color: white;
        }
        
        .btn--warning:hover:not(:disabled) {
            background: var(--warning-600);
            transform: translateY(-1px);
            box-shadow: var(--shadow-md);
        }
        
        .btn--error {
            background: var(--error-500);
            color: white;
        }
        
        .btn--error:hover:not(:disabled) {
            background: var(--error-600);
            transform: translateY(-1px);
            box-shadow: var(--shadow-md);
        }
        
        .btn--ghost {
            background: transparent;
            color: var(--primary-600);
            border: 1px solid var(--primary-200);
        }
        
        .btn--ghost:hover:not(:disabled) {
            background: var(--primary-50);
            transform: translateY(-1px);
        }
        
        /* Button Sizes */
        .btn--sm {
            padding: var(--space-2) var(--space-4);
            font-size: var(--text-xs);
        }
        
        .btn--lg {
            padding: var(--space-4) var(--space-8);
            font-size: var(--text-lg);
        }
        
        /* ===== LAYOUT COMPONENTS ===== */
        
        /* Dashboard Grid */
        .dashboard-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: var(--space-6);
            padding: var(--space-6);
        }
        
        .dashboard-grid--2 {
            grid-template-columns: repeat(2, 1fr);
        }
        
        .dashboard-grid--3 {
            grid-template-columns: repeat(3, 1fr);
        }
        
        .dashboard-grid--4 {
            grid-template-columns: repeat(4, 1fr);
        }
        
        /* Flex Utilities */
        .flex {
            display: flex;
        }
        
        .flex-col {
            flex-direction: column;
        }
        
        .items-center {
            align-items: center;
        }
        
        .justify-center {
            justify-content: center;
        }
        
        .justify-between {
            justify-content: space-between;
        }
        
        .gap-2 { gap: var(--space-2); }
        .gap-3 { gap: var(--space-3); }
        .gap-4 { gap: var(--space-4); }
        .gap-6 { gap: var(--space-6); }
        .gap-8 { gap: var(--space-8); }
        
        /* Spacing Utilities */
        .p-2 { padding: var(--space-2); }
        .p-4 { padding: var(--space-4); }
        .p-6 { padding: var(--space-6); }
        .p-8 { padding: var(--space-8); }
        
        .px-2 { padding-left: var(--space-2); padding-right: var(--space-2); }
        .px-4 { padding-left: var(--space-4); padding-right: var(--space-4); }
        .px-6 { padding-left: var(--space-6); padding-right: var(--space-6); }
        
        .py-2 { padding-top: var(--space-2); padding-bottom: var(--space-2); }
        .py-4 { padding-top: var(--space-4); padding-bottom: var(--space-4); }
        .py-6 { padding-top: var(--space-6); padding-bottom: var(--space-6); }
        
        .m-2 { margin: var(--space-2); }
        .m-4 { margin: var(--space-4); }
        .m-6 { margin: var(--space-6); }
        
        .mb-2 { margin-bottom: var(--space-2); }
        .mb-4 { margin-bottom: var(--space-4); }
        .mb-6 { margin-bottom: var(--space-6); }
        .mb-8 { margin-bottom: var(--space-8); }
        
        /* ===== RESPONSIVE DESIGN ===== */
        
        @media (max-width: 768px) {
            .dashboard-grid {
                grid-template-columns: 1fr;
                padding: var(--space-4);
                gap: var(--space-4);
            }
            
            .modern-card {
                padding: var(--space-4);
            }
            
            .metric-card {
                flex-direction: column;
                text-align: center;
            }
            
            .metric-card__icon {
                width: 50px;
                height: 50px;
                font-size: var(--text-2xl);
            }
        }
        
        @media (max-width: 480px) {
            .dashboard-grid {
                padding: var(--space-2);
                gap: var(--space-2);
            }
            
            .modern-card {
                padding: var(--space-3);
            }
            
            .btn {
                width: 100%;
                justify-content: center;
            }
        }
        
        /* ===== ANIMATIONS ===== */
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        @keyframes slideIn {
            from { transform: translateX(-100%); }
            to { transform: translateX(0); }
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .animate-fadeIn {
            animation: fadeIn 0.5s ease-out;
        }
        
        .animate-slideIn {
            animation: slideIn 0.3s ease-out;
        }
        
        .animate-pulse {
            animation: pulse 2s infinite;
        }
        
        /* ===== DARK THEME ===== */
        
        @media (prefers-color-scheme: dark) {
            :root {
                --neutral-50: #111827;
                --neutral-100: #1f2937;
                --neutral-200: #374151;
                --neutral-300: #4b5563;
                --neutral-400: #6b7280;
                --neutral-500: #9ca3af;
                --neutral-600: #d1d5db;
                --neutral-700: #e5e7eb;
                --neutral-800: #f3f4f6;
                --neutral-900: #f9fafb;
            }
            
            body {
                background-color: var(--neutral-50);
                color: var(--neutral-900);
            }
            
            .modern-card {
                background: var(--neutral-100);
                border-color: var(--neutral-200);
            }
            
            .metric-card {
                background: var(--neutral-100);
                border-color: var(--neutral-200);
            }
        }
        
        /* ===== STREAMLIT OVERRIDES ===== */
        
        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Customize main container */
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1200px;
        }
        
        /* Customize sidebar */
        .css-1d391kg {
            background-color: var(--neutral-50);
        }
        
        /* Customize text input */
        .stTextInput > div > div > input {
            border-radius: var(--radius-lg);
            border: 1px solid var(--neutral-300);
            padding: var(--space-3);
        }
        
        .stTextInput > div > div > input:focus {
            border-color: var(--primary-500);
            box-shadow: 0 0 0 3px var(--primary-100);
        }
        
        /* Customize selectbox */
        .stSelectbox > div > div > div {
            border-radius: var(--radius-lg);
            border: 1px solid var(--neutral-300);
        }
        
        /* Customize button */
        .stButton > button {
            border-radius: var(--radius-lg);
            font-weight: var(--font-medium);
            transition: all var(--transition-fast);
        }
        
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: var(--shadow-md);
        }
        
        /* Customize dataframe */
        .stDataFrame {
            border-radius: var(--radius-lg);
            overflow: hidden;
        }
        
        /* Customize plotly charts */
        .js-plotly-plot {
            border-radius: var(--radius-lg);
            overflow: hidden;
        }
    </style>
    """, unsafe_allow_html=True)

def apply_theme(theme="light"):
    """Apply a specific theme."""
    if theme == "dark":
        st.markdown("""
        <style>
            :root {
                --neutral-50: #111827;
                --neutral-100: #1f2937;
                --neutral-200: #374151;
                --neutral-300: #4b5563;
                --neutral-400: #6b7280;
                --neutral-500: #9ca3af;
                --neutral-600: #d1d5db;
                --neutral-700: #e5e7eb;
                --neutral-800: #f3f4f6;
                --neutral-900: #f9fafb;
            }
        </style>
        """, unsafe_allow_html=True)
    else:
        load_design_system()

def get_color(color_name, shade=500):
    """Get a color value from the design system."""
    colors = {
        "primary": f"var(--primary-{shade})",
        "secondary": f"var(--secondary-{shade})",
        "accent": f"var(--accent-{shade})",
        "success": f"var(--success-{shade})",
        "warning": f"var(--warning-{shade})",
        "error": f"var(--error-{shade})",
        "neutral": f"var(--neutral-{shade})"
    }
    return colors.get(color_name, f"var(--neutral-{shade})")

def get_spacing(size):
    """Get a spacing value from the design system."""
    spacing = {
        1: "var(--space-1)",
        2: "var(--space-2)",
        3: "var(--space-3)",
        4: "var(--space-4)",
        5: "var(--space-5)",
        6: "var(--space-6)",
        8: "var(--space-8)",
        10: "var(--space-10)",
        12: "var(--space-12)",
        16: "var(--space-16)",
        20: "var(--space-20)",
        24: "var(--space-24)"
    }
    return spacing.get(size, "var(--space-4)")

def get_radius(size):
    """Get a border radius value from the design system."""
    radius = {
        "sm": "var(--radius-sm)",
        "md": "var(--radius-md)",
        "lg": "var(--radius-lg)",
        "xl": "var(--radius-xl)",
        "2xl": "var(--radius-2xl)",
        "3xl": "var(--radius-3xl)",
        "full": "var(--radius-full)"
    }
    return radius.get(size, "var(--radius-lg)")

def get_shadow(size):
    """Get a shadow value from the design system."""
    shadows = {
        "sm": "var(--shadow-sm)",
        "md": "var(--shadow-md)",
        "lg": "var(--shadow-lg)",
        "xl": "var(--shadow-xl)",
        "2xl": "var(--shadow-2xl)"
    }
    return shadows.get(size, "var(--shadow-md)")
