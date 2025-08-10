import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import logging
from typing import List, Tuple
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import numpy as np
from collections import Counter
import re
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cache the data loading function
@st.cache_data
def load_data(uploaded_file=None) -> pd.DataFrame:
    try:
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
        else:
            # Try to load the cleaned data first
            if os.path.exists('netflix_cleaned_processed.csv'):
                df = pd.read_csv('netflix_cleaned_processed.csv')
            else:
                df = pd.read_csv('netflix_cleaned.csv')
        
        df['date_added'] = pd.to_datetime(df['date_added'])
        return df
    except Exception as e:
        logger.error(f"Error loading data: {str(e)}")
        st.error("Error loading the file. Please check the file format and try again.")
        return None

# Cache the filtered data
@st.cache_data
def filter_data(df: pd.DataFrame, selected_type: List[str], selected_country: str,
                selected_year: Tuple[int, int], selected_actor: str, selected_genre: str) -> pd.DataFrame:
    try:
        filtered_df = df[
            (df['type'].isin(selected_type)) &
            (df['release_year'] >= selected_year[0]) &
            (df['release_year'] <= selected_year[1])
        ]

        if selected_country != "All":
            filtered_df = filtered_df[filtered_df['country'] == selected_country]

        if selected_actor != "All":
            filtered_df = filtered_df[filtered_df['cast'].str.contains(selected_actor, na=False)]

        if selected_genre != "All":
            filtered_df = filtered_df[filtered_df['listed_in'].str.contains(selected_genre, na=False)]

        return filtered_df
    except Exception as e:
        logger.error(f"Error filtering data: {str(e)}")
        st.error("Error applying filters. Please try again.")
        return df

def create_visualization(selected_plot: str, filtered_df: pd.DataFrame):
    try:
        if selected_plot == "Movies vs TV Shows":
            type_count = filtered_df['type'].value_counts().reset_index()
            type_count.columns = ['Type', 'Count']
            fig = px.bar(type_count, x='Type', y='Count', color='Type', text='Count', 
                        template='plotly_white', title="Movies vs TV Shows Distribution")
            fig.update_traces(textposition='outside')
            return fig

        elif selected_plot == "Top 10 Actors":
            actors_series = filtered_df[filtered_df['cast'] != 'Unknown']['cast'].str.split(', ')
            actors_exploded = actors_series.explode()
            top_actors = actors_exploded.value_counts().head(10).reset_index()
            top_actors.columns = ['Actor', 'Appearances']
            fig = px.bar(top_actors, x='Actor', y='Appearances', color='Appearances', 
                        template='plotly_dark', text='Appearances', title="Top 10 Actors")
            fig.update_traces(textposition='outside')
            return fig

        elif selected_plot == "Top 10 Genres":
            genres_series = filtered_df['listed_in'].str.split(', ')
            genres_exploded = genres_series.explode()
            top_genres = genres_exploded.value_counts().head(10).reset_index()
            top_genres.columns = ['Genre', 'Count']
            fig = px.bar(top_genres, x='Genre', y='Count', color='Count', 
                        template='plotly_white', text='Count', title="Top 10 Genres")
            fig.update_traces(textposition='outside')
            return fig

        elif selected_plot == "Content Added Over Time":
            year_added = filtered_df['date_added'].dt.year.value_counts().sort_index().reset_index()
            year_added.columns = ['Year', 'Content Count']
            fig = px.line(year_added, x='Year', y='Content Count', markers=True, 
                         title="Content Added by Year")
            return fig

        elif selected_plot == "Top 10 Countries by Content":
            top_countries_count = filtered_df['country'].value_counts().head(10).reset_index()
            top_countries_count.columns = ['Country', 'Count']
            fig = px.bar(top_countries_count, x='Country', y='Count', color='Count', 
                        text='Count', template='plotly_dark', title="Top 10 Countries by Content")
            fig.update_traces(textposition='outside')
            return fig

    except Exception as e:
        logger.error(f"Error creating visualization: {str(e)}")
        st.error("Error creating visualization. Please try again.")
        return None

def create_wordcloud(text: str) -> plt.Figure:
    wordcloud = WordCloud(width=800, height=400, background_color='white').generate(text)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    return fig

def analyze_descriptions(df: pd.DataFrame) -> Tuple[plt.Figure, pd.DataFrame]:
    # Combine all descriptions
    all_descriptions = ' '.join(df['description'].dropna())
    
    # Create wordcloud
    wordcloud_fig = create_wordcloud(all_descriptions)
    
    # Analyze word frequencies
    words = re.findall(r'\w+', all_descriptions.lower())
    word_freq = Counter(words)
    word_freq_df = pd.DataFrame(word_freq.most_common(20), columns=['Word', 'Frequency'])
    
    return wordcloud_fig, word_freq_df

def create_duration_distribution(df: pd.DataFrame) -> go.Figure:
    movie_durations = df[df['type'] == 'Movie']['duration_num'].dropna()
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=movie_durations, nbinsx=30, name='Movie Duration'))
    fig.update_layout(title='Movie Duration Distribution', xaxis_title='Duration (minutes)', yaxis_title='Count')
    return fig

def create_rating_distribution(df: pd.DataFrame) -> go.Figure:
    rating_counts = df['rating'].value_counts().reset_index()
    rating_counts.columns = ['Rating', 'Count']
    fig = px.pie(rating_counts, values='Count', names='Rating', title='Content Rating Distribution')
    return fig

def create_monthly_heatmap(df: pd.DataFrame) -> go.Figure:
    monthly_data = df.groupby(['year_added', 'month_added']).size().reset_index(name='count')
    pivot_data = monthly_data.pivot(index='year_added', columns='month_added', values='count')
    
    fig = go.Figure(data=go.Heatmap(
        z=pivot_data.values,
        x=pivot_data.columns,
        y=pivot_data.index,
        colorscale='Viridis'
    ))
    
    fig.update_layout(
        title='Content Added Heatmap by Month and Year',
        xaxis_title='Month',
        yaxis_title='Year'
    )
    return fig

def main():
    st.set_page_config(page_title="Netflix Dashboard", page_icon="🎬", layout="wide")
    
    # Theme toggle
    st.sidebar.header("🎨 Theme")
    theme = st.sidebar.radio("Choose Theme", ["Light", "Dark"])
    
    # Upload file
    uploaded_file = st.sidebar.file_uploader("Upload Cleaned Netflix CSV (Optional)", type=["csv"])
    
    # Load data
    with st.spinner("Loading data..."):
        df = load_data(uploaded_file)
        
    if df is not None:
        # Search functionality
        st.sidebar.header("🔍 Search")
        search_query = st.sidebar.text_input("Search titles", "")
        
        if search_query:
            df = df[df['title'].str.contains(search_query, case=False, na=False)]
        
        # Sidebar Filters
        st.sidebar.header("🔍 Filters")
        
        all_types = df['type'].unique().tolist()
        all_years = sorted(df['release_year'].unique().tolist())
        top_countries = df['country'].value_counts().head(30).index.tolist()
        
        selected_type = st.sidebar.multiselect("Type", all_types, default=all_types)
        selected_country = st.sidebar.selectbox("Country", ["All"] + top_countries)
        selected_year = st.sidebar.slider("Release Year", 
                                        min_value=min(all_years), 
                                        max_value=max(all_years), 
                                        value=(min(all_years), max(all_years)))
        
        all_actors = df[df['cast'] != 'Unknown']['cast'].str.split(', ').explode().dropna().unique().tolist()
        all_genres = df['listed_in'].str.split(', ').explode().dropna().unique().tolist()
        
        selected_actor = st.sidebar.selectbox("🎭 Filter by Actor (Optional)", ["All"] + sorted(all_actors))
        selected_genre = st.sidebar.selectbox("🎞️ Filter by Genre (Optional)", ["All"] + sorted(all_genres))
        
        # Reset filters button
        if st.sidebar.button("🔄 Reset Filters"):
            st.experimental_rerun()
        
        # Apply filters
        filtered_df = filter_data(df, selected_type, selected_country, 
                                selected_year, selected_actor, selected_genre)
        
        # Metrics
        st.markdown("### 🔢 Quick Stats")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Titles", len(filtered_df))
        col2.metric("Movies", filtered_df[filtered_df['type'] == 'Movie'].shape[0])
        col3.metric("TV Shows", filtered_df[filtered_df['type'] == 'TV Show'].shape[0])
        col4.metric("Average Duration", f"{filtered_df[filtered_df['type'] == 'Movie']['duration_num'].mean():.1f} min")
        
        # Plot Selector
        st.sidebar.header("📊 Choose a Visualization")
        selected_plot = st.sidebar.selectbox("Choose Chart", [
            "Movies vs TV Shows",
            "Top 10 Actors",
            "Top 10 Genres",
            "Content Added Over Time",
            "Top 10 Countries by Content",
            "Duration Distribution",
            "Rating Distribution",
            "Monthly Heatmap"
        ])
        
        # Visualizations
        st.markdown("## 📈 Visualization")
        fig = create_visualization(selected_plot, filtered_df)
        if fig is not None:
            st.plotly_chart(fig, use_container_width=True)
        
        # Content Analysis Section
        st.markdown("## 📝 Content Analysis")
        tab1, tab2, tab3 = st.tabs(["Description Analysis", "Duration Analysis", "Rating Analysis"])
        
        with tab1:
            st.markdown("### Word Cloud and Common Words")
            wordcloud_fig, word_freq_df = analyze_descriptions(filtered_df)
            st.pyplot(wordcloud_fig)
            st.dataframe(word_freq_df)
        
        with tab2:
            st.markdown("### Duration Analysis")
            duration_fig = create_duration_distribution(filtered_df)
            st.plotly_chart(duration_fig, use_container_width=True)
        
        with tab3:
            st.markdown("### Rating Analysis")
            rating_fig = create_rating_distribution(filtered_df)
            st.plotly_chart(rating_fig, use_container_width=True)
        
        # Download button for filtered data
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Filtered Data",
            data=csv,
            file_name="filtered_netflix_data.csv",
            mime="text/csv"
        )
    else:
        st.warning("Please upload the cleaned Netflix dataset (CSV format) to get started.")

if __name__ == "__main__":
    main()
