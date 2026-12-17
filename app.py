st.set_page_config(
    page_title='PowerGuard AI',
    page_icon='⚡',
    layout='centered'
)

st.markdown("""
<style>
.main-title {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 5px;
}

.bolt {
    font-size: 45px;
    color: #FFD700;
}

.title-text {
    font-size: 30px;
    font-weight: 700;
    color: #1976D2;
}

.subtitle {
    color: #808080;
    font-size: 15px;
    margin-bottom: 25px;
}
</style>

<div class="main-title">
    <span class="bolt">⚡</span>
    <span class="title-text">PowerGuard AI</span>
</div>

<div class="subtitle">
    Intelligent Electricity Theft Detection Assistant
    <br>
    Detecting unusual consumption. Keeping electricity accountable.
</div>
""", unsafe_allow_html=True)
