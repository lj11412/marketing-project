from pathlib import Path
import calendar
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title='US Marketing Job Market', layout='wide')

@st.cache_data
def load_data():
    df = pd.read_csv(Path(__file__).with_name('IHLIDXUSTPMARK.csv'))
    df = df.rename(columns={'observation_date': 'Date', 'IHLIDXUSTPMARK': 'Job postings index'})
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df['Job postings index'] = pd.to_numeric(df['Job postings index'], errors='coerce')
    df = df.dropna().drop_duplicates().sort_values('Date')
    df['Year'] = df['Date'].dt.year
    df['Month'] = df['Date'].dt.month_name()
    return df

df = load_data()
st.title('US Marketing Job Market Explorer')
st.write('How did the marketing job postings index change between December 2021 and December 2026?')
with st.expander('How to use this dashboard', expanded=True):
    st.write('Choose years, months and index levels in the sidebar. The metrics, charts and table update together. The index measures relative job posting activity, not the number of jobs or hires. Annual averages use only selected observations; 2021 and 2026 are partial years.')

st.sidebar.header('Explore the data')
years = st.sidebar.slider('Year range', int(df.Year.min()), int(df.Year.max()), (int(df.Year.min()), int(df.Year.max())))
months = st.sidebar.multiselect('Months', list(calendar.month_name)[1:], default=list(calendar.month_name)[1:])
level = st.sidebar.selectbox('Index level', ['All levels', 'Below 100', '100 or above'])
filtered = df[df.Year.between(*years) & df.Month.isin(months)].copy()
col = 'Job postings index'
if level == 'Below 100':
    filtered = filtered[filtered[col] < 100]
elif level == '100 or above':
    filtered = filtered[filtered[col] >= 100]
if filtered.empty:
    st.warning('No observations match your filters. Try selecting more months or years.')
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric('Average index', f'{filtered[col].mean():.2f}')
c2.metric('Highest index', f'{filtered[col].max():.2f}')
c3.metric('Lowest index', f'{filtered[col].min():.2f}')
change = (filtered[col].iloc[-1] / filtered[col].iloc[0] - 1) * 100
c4.metric('First-to-last change', f'{change:+.2f}%')
st.caption(f'{len(filtered):,} selected daily observations. Change compares the first and last selected dates.')
left, right = st.columns(2)
with left:
    st.subheader('Job postings over time')
    # Break the line at gaps introduced by filters.
    filtered['Segment'] = filtered.Date.diff().dt.days.ne(1).cumsum()
    fig = px.line(filtered, x='Date', y=col, line_group='Segment')
    fig.add_hline(y=100, line_dash='dash', annotation_text='Index 100')
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader('Average index by year')
    annual = filtered.groupby('Year', as_index=False)[col].mean()
    annual['Year'] = annual.Year.astype(str)
    fig = px.bar(annual, x='Year', y=col, text_auto='.1f', labels={col:'Average index'})
    st.plotly_chart(fig, use_container_width=True)
st.subheader('Explore the selected records')
st.dataframe(filtered[['Date', col, 'Year', 'Month']], hide_index=True, use_container_width=True)
st.caption('Source: FRED series IHLIDXUSTPMARK (Indeed). Analysis uses the supplied CSV snapshot.')
