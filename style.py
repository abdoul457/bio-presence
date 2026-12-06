import streamlit as st


STYLES_STATUTS = {
    "Présent": "color: #14532D; background-color: #E8F5EC; font-weight: 600;",
    "Retard": "color: #914400; background-color: #FFF2E5; font-weight: 600;",
    "Absent": "color: #991B1B; background-color: #FDECEC; font-weight: 600;",
    "Non pointé": "color: #714500; background-color: #FFF2CC; font-weight: 600;",
}


def appliquer_style() -> None:
    """Applique les finitions visuelles communes aux pages."""
    st.markdown(
        """
        <style>
        /* Les data-testid évitent de dépendre des classes CSS générées. */
        [data-testid="stAppViewContainer"] { background: #F2F6FB; }
        [data-testid="stHeader"] {
            background: rgba(242, 246, 251, 0.96); border-bottom: 1px solid #DCE6F0;
        }
        [data-testid="stMainBlockContainer"] {
            width: 100%; max-width: 1680px; margin: auto;
            padding: clamp(1rem, 2.4vw, 2.4rem) clamp(1rem, 3vw, 3rem) 3rem;
        }
        h1 { color: #102B46; font-size: clamp(1.9rem, 3vw, 2.65rem); letter-spacing: -0.03em; }
        h2, h3 { color: #102B46; letter-spacing: -0.02em; }
        [data-testid="stCaptionContainer"] { color: #52697F; }
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF;
            border-color: #DCE6F0;
            border-radius: 16px;
            box-shadow: 0 6px 24px rgba(11, 38, 68, 0.07);
        }
        [data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #DCE6F0;
            border-top: 3px solid #1B5F9E;
            border-radius: 14px; padding: 0.9rem; min-height: 108px;
        }
        [data-testid="stDataFrame"] {
            max-width: 100%; border: 1px solid #DCE6F0;
            border-radius: 10px; overflow: hidden;
        }
        [data-testid="stAlert"] { border-radius: 12px; }
        [data-testid="stAlert"] p { font-size: 1.12rem; font-weight: 650; }
        button[kind="primary"], [data-testid="stFormSubmitButton"] button {
            border-radius: 10px; font-weight: 650;
        }
        [data-testid="stPageLink"] a {
            min-height: 2.8rem; border-radius: 10px; font-weight: 650;
        }
        [data-testid="stPageLink"] a:hover { background: #EAF2FA; border-color: #1B5F9E; }
        input::placeholder, textarea::placeholder { color: #52697F; opacity: 1; }
        a:focus-visible, button:focus-visible, input:focus-visible {
            outline: 2px solid #0B2644; outline-offset: 2px;
            box-shadow: 0 0 0 4px #FEB702;
        }
        @media (max-width: 760px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1rem 0.85rem 2rem;
            }
            h1 { font-size: clamp(1.75rem, 7vw, 2.1rem); }
            [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap; gap: 0.75rem;
            }
            [data-testid="stHorizontalBlock"] > [data-testid="column"] {
                flex: 1 1 calc(50% - 0.4rem) !important;
                min-width: calc(50% - 0.4rem) !important;
            }
        }
        @media (max-width: 370px) {
            [data-testid="stHorizontalBlock"] > [data-testid="column"] {
                flex-basis: 100% !important; min-width: 100% !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
